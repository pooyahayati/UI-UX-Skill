"""Cross-check the local R18 candidate, predeclared criteria and observed runs."""
import copy
import unittest

from test_contracts import (HERE, ROOT, load_json, R12_DISCOVERY_IDS,
                            R13_VALIDATION_IDS, R12_REGRESSION_IDS, r12_runtime_errors)
from test_r17_evidence import sha, HOSTS
from behavior_evaluation import digest, snapshot
from release_version_binding import content_digest, tree_digest
from r17_release_binding import r17_release_predecessor
from r18_release_binding import r18_release_predecessor
from r17_source_binding import GUIDES
from r18_source_binding import (GUIDE, fixture_predecessor, r18_predecessor,
                                runner_predecessor, source_record)
from validate_eval_result import validate_result

DATA = HERE / "evidence/r18"
CASES = "39baf275d9f2855959f0f514f2ec731d8992f0054ad4af9c0be88f1ab24fdfd0"
REVIEW = "2413f6b774fcd6186094cc29a26e036557dc2fa2d2785f41cf876e41f3d6ef33"
BROWSER = "8e470efcb20ae7193c66d738d897bd9341bb3b7ae5e9493a5c3081a56f7e3455"
CHECKS = "26c6e2917992f588441717bc4a79550ded19947f5160b69672a63f628e1bce57"


class R18Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_json(HERE / "R18_CASES.json")
        cls.review = load_json(HERE / "r18-behavior.json")
        cls.files = r18_release_predecessor(snapshot(ROOT / "skills/ui-ux-skill"))
        directory = ROOT / "evals/fixtures/wordpress-settings/plugin"
        cls.fixture = {p.relative_to(directory).as_posix(): sha(p)
                       for p in directory.rglob("*") if p.is_file()}

    def test_exact_inputs_and_separate_historical_identity(self):
        released = r18_predecessor(self.files)
        self.assertEqual(released[GUIDE], sha(HERE / "evidence/r17-settings.md.txt"))
        r17_release_predecessor(released)
        with self.assertRaises(ValueError):
            r17_release_predecessor(self.files)
        for invalid in (released, {**self.files, GUIDE: "0" * 64}, {**self.files, "extra": "0" * 64}):
            with self.assertRaises(ValueError):
                r18_predecessor(invalid)
        parent = load_json(HERE / "evidence/r17/after/report.json")["fixture"]
        self.assertEqual(fixture_predecessor(self.fixture), parent)
        for invalid in (parent, {**self.fixture, "model.js": parent["model.js"]}):
            with self.assertRaises(ValueError):
                fixture_predecessor(invalid)
        for name, binding in source_record()["runner"].items():
            self.assertEqual(runner_predecessor(name, sha(HERE / name)), binding["previous_sha256"])
            with self.assertRaises(ValueError):
                runner_predecessor(name, binding["previous_sha256"])

    def test_review_uses_independent_briefs_and_criteria(self):
        self.assertEqual(content_digest(self.manifest), CASES)
        self.assertEqual(content_digest(self.review), REVIEW)
        package = load_json(DATA / "packages.json")
        self.assertEqual(content_digest(package), "61e0e01143375b9430bcddd214c11b2bb67339734d981a8f08d0088fedc78fa0")
        self.assertEqual(self.review["skillVersion"], package["version"])
        self.assertEqual(self.review["archive_sha256"], package["checks"][1]["sha256"])
        self.assertEqual(self.review["candidate_sha256"], tree_digest(self.files))
        self.assertEqual(validate_result(self.review, manifest=self.manifest, require_all=True), [])
        briefs = {case["id"]: case for case in self.manifest["cases"]}
        self.assertEqual(set(briefs), {"short", "advanced", "hybrid", "older"})
        self.assertEqual(len({case["evaluator"] for case in self.review["cases"]}), len(briefs))
        for row in self.review["cases"]:
            brief = briefs[row["id"]]
            self.assertEqual(row["input_sha256"], digest(brief["input"].encode()))
            self.assertEqual(row["output"], f'r18-outputs/{row["id"]}.md')
            self.assertEqual(row["output_sha256"], sha(HERE / row["output"]))
            self.assertEqual(row["triggerMode"], "explicit")
            self.assertEqual(row["result"], "pass")
            self.assertEqual([x["text"] for x in row["invariants"]], brief["invariants"])
            for item in row["invariants"]:
                self.assertEqual(item["result"], "pass")
                self.assertTrue(item["evidence"].strip())

    def test_missing_or_substituted_approval_checks_fail(self):
        for index in range(len(self.review["cases"])):
            for change in ("missing", "foreign", "failed"):
                changed = copy.deepcopy(self.review)
                criteria = changed["cases"][index]["invariants"]
                if change == "missing":
                    criteria.pop(1)
                elif change == "foreign":
                    criteria[1] = changed["cases"][index - 1]["invariants"][1]
                else:
                    criteria[1]["result"] = "fail"
                self.assertTrue(validate_result(changed, manifest=self.manifest, require_all=True),
                                (index, change))

    def test_admin_reports_use_the_exact_overlay_and_current_guide(self):
        guides = {name: self.files[name] for name in GUIDES}
        for folder, filename, ids, expected in (
                ("discovery", "r12-browser-results.json", R12_DISCOVERY_IDS,
                 "16170199c782f2299113f2424fc424738a0fde97bb627903fb2e1e790c254aa5"),
                ("validation", "r13-validation-results.json", R13_VALIDATION_IDS,
                 "e8921b42cb7d1cdc12fb784368a40c54e6d7c210f35a38c9cb460a14953beca1")):
            report = load_json(DATA / folder / filename)
            self.assertEqual(content_digest(report), expected)
            args = (guides, self.fixture, sha(HERE / f"run_{folder}.cjs"), ids)
            self.assertEqual(r12_runtime_errors(report, *args, historical=False, admin_matrix=True), [])
            self.assertTrue(r12_runtime_errors(report, *args, historical=False))
            wrong_host = copy.deepcopy(report)
            for row in wrong_host["compatibility"]:
                if row["service"] == "current":
                    row["core"] = "7.1.3"
            self.assertTrue(r12_runtime_errors(wrong_host, *args, historical=False, admin_matrix=True))
            for image in report["captures"]:
                self.assertEqual(sha(DATA / folder / image["file"]), image["sha256"])

    def test_compatibility_and_collapsed_panel_on_the_original_hosts(self):
        directory = DATA / "regression"
        report = load_json(directory / "browser-results.json")
        self.assertEqual(content_digest(report), "8910f8810fb581790a07a4e916918b001b7c7debfbfb81de9e7b682fe1ea98b2")
        self.assertEqual([v["core"] for v in report["versions"]], ["7.1.3", "6.8"])
        self.assertEqual(r12_runtime_errors(report, None, self.fixture, sha(HERE / "run_browser.cjs"),
                                            R12_REGRESSION_IDS, historical=False), [])
        self.assertIn("preserves a collapsed panel",
                      next(row["detail"] for row in report["observations"] if row["id"] == "WP-05"))
        captures = load_json(directory / "captures.json")
        self.assertEqual(content_digest(captures), "fe4f401df8b0b2ac363523c299819531cc5640593be3af8139754adbda92cebf")
        self.assertEqual(len(captures), 11)
        self.assertEqual({p.name: sha(p) for p in directory.glob("*.png")}, captures)

    def test_zoom_covers_both_hosts_and_three_surfaces(self):
        zoom = load_json(DATA / "native/report.json")
        self.assertEqual(content_digest(zoom), "634361fea95c3ad3fbe98cb1631487c7ccae5e66807ba71ca3cc97f9273cb795")
        self.assertEqual(zoom["fixture"], self.fixture)
        self.assertEqual(zoom["producer"], sha(HERE / "r17_zoom.cjs"))
        expected = {(host, view) for host in HOSTS for view in ("simple", "discovery", "workspace")}
        self.assertEqual({(row["host"], row["view"]) for row in zoom["cases"]}, expected)
        self.assertEqual(len(zoom["cases"]), len(expected))
        for row in zoom["cases"]:
            self.assertEqual(row["zoom"], 2)
            self.assertIs(row["overflow"], False)
            self.assertIs(row["unobscured"], True)
            self.assertEqual(sha(DATA / "native" / row["file"]), row["sha256"])

    def test_host_matrix_and_fresh_producers(self):
        browser = load_json(DATA / "browser.json")
        checks = load_json(DATA / "checks.json")
        self.assertEqual(sha(HERE / "r17_measure.cjs"), browser["helper"])
        for report, name, expected in ((browser, "r18_browser.cjs", BROWSER),
                                       (checks, "r17_checks.cjs", CHECKS)):
            self.assertEqual(content_digest(report), expected)
            self.assertEqual(report["fixture"], self.fixture)
            self.assertEqual(report["producer"], sha(HERE / name))
            self.assertEqual(set(report["hosts"]), set(HOSTS))
            for host, version in HOSTS.items():
                self.assertEqual(report["hosts"][host]["env"]["core"], version)
        for host, row in browser["hosts"].items():
            for language in ("fa", "en"):
                self.assertEqual(len(set(row["fields"][language])), 5)
            self.assertEqual(row["recovery"], "recipient persisted after retry")
            self.assertEqual(row["rejected"], "preserved until own retry")
            self.assertEqual(row["revocation"], "denied, removed controls, safe focus, unchanged revision")
            self.assertIn("late validation", checks["hosts"][host]["advanced"])


if __name__ == "__main__":
    unittest.main()
