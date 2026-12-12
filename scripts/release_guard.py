"""Verify the exact source/tag before a new GitHub release. Never move a tag."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE,
                          text=True, timeout=60).stdout.strip()


def verified_source(ref, sha, tag):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Invalid release version")
    if ref not in ("refs/heads/main", f"refs/tags/{tag}"):
        raise ValueError("Only main or a matching version tag may publish")
    head = git("rev-parse", "--verify", "HEAD^{commit}")
    if not re.fullmatch("[0-9a-f]{40}", sha) or git("rev-parse", "--verify", sha + "^{commit}") != head:
        raise ValueError("Checkout does not match the workflow commit")
    git("merge-base", "--is-ancestor", head, "refs/remotes/origin/main")
    git("diff", "--quiet", "HEAD", "--")
    return head


def release_exists(repo, tag, token):
    request = Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        with urlopen(request, timeout=30) as response:
            if response.status != 200 or json.load(response).get("tag_name") != tag:
                raise ValueError("Unexpected release lookup response")
            return True
    except HTTPError as error:
        if error.code == 404:
            return False
        raise


def remote_tag(tag):
    ref = f"refs/tags/{tag}"
    # A successful query with zero matches means absent. Transport errors propagate.
    lines = git("ls-remote", "--tags", "origin", ref, ref + "^{}").splitlines()
    if not lines:
        return None
    refs = {}
    for line in lines:
        oid, name = line.split()
        if name not in (ref, ref + "^{}") or name in refs or not re.fullmatch("[0-9a-f]{40}", oid):
            raise ValueError("Unexpected tag lookup result")
        refs[name] = oid
    if ref not in refs:
        raise ValueError("Missing tag object")
    return refs.get(ref + "^{}", refs[ref])


def ensure_tag(tag, commit, *, allow_create):
    target = remote_tag(tag)
    if target is None and allow_create:
        # Non-forcing creation. A competing divergent tag causes a rejected push.
        git("push", "origin", f"{commit}:refs/tags/{tag}")
        target = remote_tag(tag)
    if target != commit:
        raise ValueError(f"{tag} does not resolve to the validated source {commit}")


def main():
    env = os.environ
    tag = "v" + Path("VERSION").read_text(encoding="utf-8").strip()
    if tag != env["TAG"]:
        raise ValueError("Packaged version changed")
    ref = env["GITHUB_REF"]
    commit = verified_source(ref, env["GITHUB_SHA"], tag)
    # Documentation-only successors can carry an already published version.
    # No assets or tags are touched for such a release.
    exists = release_exists(env["GITHUB_REPOSITORY"], tag, env["GH_TOKEN"])
    if not exists:
        ensure_tag(tag, commit, allow_create=ref == "refs/heads/main")
    with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"exists={str(exists).lower()}", file=output)


if __name__ == "__main__":
    main()
