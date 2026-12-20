"""Exercise the tagged Skill, earlier evaluation lineage and raw runtime records."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from behavior_evaluation import ROOT, snapshot
from evidence_json import load_json
from r14_release_binding import r14_release_predecessor
from r16_release_binding import BEFORE, BINDING, RECORDS, r16_release_predecessor
from release_version_binding import tree_digest, version_digest
from test_r15_evidence import duplicate


class R16Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from r17_source_binding import r17_predecessor
        cls.files = r17_predecessor(snapshot(ROOT / "skills/ui-ux-skill"))
        cls.binding = load_json(ROOT / BINDING)

    def test_exact_predecessor_and_historical_lineage(self):
        previous = r16_release_predecessor(self.files)
        self.assertEqual(tree_digest(previous), BEFORE)
        self.assertEqual(previous, {**self.files, "VERSION": version_digest("3.7.1")})
        self.assertEqual(r14_release_predecessor(self.files), r14_release_predecessor(previous))
        for stage in ("r13", "r14"):
            result = subprocess.run([sys.executable, "-B", "scripts/validate_eval_result.py",
                f"evals/ui-foundations/{stage}-result.json", "--suite", "ui-foundations", "--accept",
                f"--{stage}-release-binding", f"evals/{stage}-release-version.json"],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("not a fresh 3.7.2 model evaluation", result.stdout)

    def test_reject_modified_candidate_and_rebinding(self):
        for files in ({**self.files, "SKILL.md": "0"*64}, {**self.files, "extra": "0"*64},
                      {k: v for k, v in self.files.items() if k != "LICENSE"},
                      {**self.files, "VERSION": version_digest("3.7.3")}):
            for binding in (self.binding, {**self.binding, "candidate_after_sha256": tree_digest(files)}):
                with self.assertRaises(ValueError):
                    r16_release_predecessor(files, binding)
        for key in self.binding:
            broken = self.binding.copy()
            del broken[key]
            with self.assertRaises(ValueError):
                r16_release_predecessor(self.files, broken)
        for field in ({"schema_version": True}, {"extra": "accepted"}, {"notes": " "}, {"records": {}}):
            with self.assertRaises(ValueError):
                r16_release_predecessor(self.files, {**self.binding, **field})

    def test_reject_duplicate_keys_and_changed_reports(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in (BINDING, *RECORDS):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            for name in (BINDING, *RECORDS):
                raw = (ROOT / name).read_text(encoding="utf-8")
                for equal in (True, False):
                    (root / name).write_text(duplicate(raw, equal=equal)[0], encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Duplicate JSON field"):
                        r16_release_predecessor(self.files, root=root)
                if name in RECORDS:
                    (root / name).write_text(json.dumps({"changed": True}), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "record changed"):
                        r16_release_predecessor(self.files, root=root)
                shutil.copyfile(ROOT / name, root / name)
            self.assertEqual(tree_digest(r16_release_predecessor(self.files, root=root)), BEFORE)


if __name__ == "__main__":
    unittest.main()
