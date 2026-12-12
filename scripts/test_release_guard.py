"""Release checks use isolated local Git repositories and simulated HTTP responses."""
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import release_guard as guard


class GuardTests(unittest.TestCase):
    def setUp(self):
        # Neither an inherited worktree nor a user's URL rewrite may redirect
        # the disposable remote. Disallow every transport except local files.
        sandbox = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        sandbox.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file")
        environment = patch.dict(os.environ, sandbox, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        cwd = Path.cwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(folder.name)
        guard.git("init", "--bare", "-q", "remote.git")
        guard.git("init", "--initial-branch=main", "-q", "src")
        os.chdir("src")
        guard.git("config", "user.name", "Local release test")
        guard.git("config", "user.email", "test@example.invalid")
        guard.git("config", "commit.gpgsign", "false")
        guard.git("config", "tag.gpgsign", "false")
        guard.git("remote", "add", "origin", str(self.root / "remote.git"))
        Path("VERSION").write_text("1.2.3\n")
        guard.git("add", "VERSION")
        guard.git("commit", "-qm", "base")
        self.base = guard.git("rev-parse", "HEAD")
        guard.git("commit", "--allow-empty", "-qm", "reviewed")
        self.head = guard.git("rev-parse", "HEAD")
        guard.git("push", "-q", "origin", "main")
        self.env = {"TAG": "v1.2.3", "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": self.head,
                    "GITHUB_REPOSITORY": "example/test", "GH_TOKEN": "dummy",
                    "GITHUB_OUTPUT": str(self.root / "out")}
        self.tag = self.env["TAG"]

    def invoke(self, exists=False):
        with patch.dict(os.environ, self.env), patch.object(guard, "release_exists", return_value=exists):
            guard.main()
        return Path(self.env["GITHUB_OUTPUT"]).read_text()

    def tag_remote(self, commit, annotated=False):
        options = ["-a", "-m", "annotated"] if annotated else []
        guard.git("tag", *options, self.tag, commit)
        guard.git("push", "-q", "origin", "refs/tags/" + self.tag)

    def test_create_missing_only_from_main_then_reuse_matching(self):
        self.env["GITHUB_REF"] = "refs/tags/" + self.tag
        with self.assertRaises(ValueError):
            self.invoke()
        self.assertIsNone(guard.remote_tag(self.tag))
        self.env["GITHUB_REF"] = "refs/heads/main"
        self.assertEqual(self.invoke(), "exists=false\n")
        self.assertEqual(guard.remote_tag(self.tag), self.head)
        self.assertEqual(self.invoke(), "exists=false\n" * 2)

    def test_matching_annotated_tag_is_peeled(self):
        self.tag_remote(self.head, True)
        self.env["GITHUB_REF"] = "refs/tags/" + self.tag
        self.assertEqual(self.invoke(), "exists=false\n")

    def test_divergent_existing_tag_never_moves_even_when_no_release_exists(self):
        self.tag_remote(self.base, True)
        with self.assertRaisesRegex(ValueError, "does not resolve"):
            self.invoke()
        self.assertFalse(Path(self.env["GITHUB_OUTPUT"]).exists())
        self.assertEqual(self.invoke(exists=True), "exists=true\n")
        self.assertEqual(guard.remote_tag(self.tag), self.base)

    def test_wrong_ref_sha_dirty_source_and_unmerged_commit_stop(self):
        for ref, sha in (("refs/heads/topic", self.head), ("refs/tags/v1.0.0", self.head),
                         ("refs/heads/main", self.base)):
            with self.assertRaises(ValueError):
                guard.verified_source(ref, sha, self.tag)
        Path("VERSION").write_text("2.0.0\n")
        with self.assertRaises(subprocess.CalledProcessError):
            guard.verified_source("refs/heads/main", self.head, self.tag)
        guard.git("commit", "-qam", "only local")
        with self.assertRaises(subprocess.CalledProcessError):
            guard.verified_source("refs/tags/" + self.tag, guard.git("rev-parse","HEAD"), self.tag)
        self.assertIsNone(guard.remote_tag(self.tag))

    def test_remote_failure_is_not_absence(self):
        with patch.object(guard, "git", side_effect=subprocess.CalledProcessError(1, "ls-remote")) as cmd:
            with self.assertRaises(subprocess.CalledProcessError):
                guard.ensure_tag(self.tag, self.head, allow_create=True)
            self.assertEqual(cmd.call_count, 1)
        with patch.object(guard, "remote_tag", side_effect=[None, self.base]), patch.object(guard, "git"):
            with self.assertRaises(ValueError):
                guard.ensure_tag(self.tag, self.head, allow_create=True)


class LookupTests(unittest.TestCase):
    def test_only_404_is_absence(self):
        for status in (401, 403, 404, 429, 500):
            with patch.object(guard, "urlopen", side_effect=HTTPError("test", status, "", {}, None)):
                if status == 404:
                    self.assertFalse(guard.release_exists("example/test", "v1.2.3", "dummy"))
                else:
                    with self.assertRaises(HTTPError):
                        guard.release_exists("example/test", "v1.2.3", "dummy")
        with patch.object(guard, "urlopen", side_effect=URLError("timeout")):
            with self.assertRaises(URLError):
                guard.release_exists("example/test", "v1.2.3", "dummy")

    def test_exact_release_response_required(self):
        for tag in ("v1.2.3", "v1.0.0"):
            response = io.BytesIO(('{"tag_name":"' + tag + '"}').encode())
            response.status = 200
            with patch.object(guard, "urlopen", return_value=response):
                if tag == "v1.2.3":
                    self.assertTrue(guard.release_exists("example/test", "v1.2.3", "dummy"))
                else:
                    with self.assertRaises(ValueError):
                        guard.release_exists("example/test", "v1.2.3", "dummy")

    def test_workflow_binds_after_verification_and_before_publish(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/release.yml").read_text()
        self.assertLess(workflow.index("verify_packages.py"), workflow.index("scripts/release_guard.py"))
        self.assertLess(workflow.index("scripts/release_guard.py"), workflow.index("gh release create"))
        self.assertIn("steps.existing.outputs.exists == 'false'", workflow)
        self.assertIn("--verify-tag", workflow)
        self.assertNotIn("--target ", workflow)


if __name__ == "__main__":
    unittest.main()
