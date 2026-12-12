"""Raw sample/continuation preparation regressions, not model or rendered UI checks."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import prepare_eval_run as prepare

# Include exact positive binding regressions in the existing CI test entrypoint.
from test_executable_baseline import ExecutableBaselineTests

ROOT = Path(__file__).resolve().parents[1]
PREPARE = ROOT / "scripts/prepare_eval_run.py"
RAW_ROOT = ROOT / "evals/fixtures"
RAW_FILES = {
    "material-samples": {"README.md", "BRIEF.md", "tokens.css"},
    "material-components": {"README.md", "BRIEF.md", "STACKS.md"},
    "material-foundations": {"README.md", "OPERATIONS.md", "LEARNING.md", "TOKENS.json"},
    "material-activation": {"README.md", "BRIEF.md"},
    "real-world-wordpress": {"README.md", "plugin.php", "admin.css"},
    "runtime-appearance-brief": {"README.md", "ADMIN.md", "ICONS.md", "NARROW.md",
                                 "NO_ADMIN.md", "PERSIAN_FONT.md", "FONT_EXISTING.md"},
    "sample-review": {"README.md", "BRIEF.md", "OWNER_NOTES.md", "FOUNDATION.json",
                      "variants/bilingual.md", "variants/revision-change.md"},
    "incremental-design": {"README.md", "BRIEF.md", "DESIGN.md", "OWNER_NOTES.md", "ui-tokens.json"},
    "executable-baseline": {".gitattributes", "README.md", "BRIEF.md", "DESIGN.md",
                            "OWNER_NOTES.md", "BASELINE.json", "index.html"},
}
MANIFEST = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))
CASES = [c for c in MANIFEST["cases"]
         if c["id"].startswith(("samples-", "incremental-", "runtime-appearance-", "material-"))]


def files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


class SampleInputPreparation(unittest.TestCase):
    def test_entire_manifest_isolated_including_prompt_only_and_annotated_code(self):
        cases = MANIFEST["cases"]
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertGreaterEqual(len(cases), 114)
        with tempfile.TemporaryDirectory() as temporary:
            for case in cases:
                with self.subTest(case=case["id"]):
                    out = Path(temporary) / case["id"]
                    with patch.object(sys, "argv", [str(PREPARE), case["id"], "--output", str(out)]), patch("builtins.print"):
                        prepare.main()
                    tree = files(out / "evaluator")
                    self.assertEqual(set(files(out)), {"RUN.json", *("evaluator/" + k for k in tree)})
                    self.assertEqual(json.loads((out / "RUN.json").read_bytes())["invariants"], case["invariants"])
                    self.assertEqual(tree.pop("PROMPT.txt").decode().splitlines(), case["prompt"].splitlines())
                    self.assertEqual(bool(tree), bool(case.get("fixture")))
                    for rel, data in tree.items():
                        self.assertTrue(rel.startswith("fixture/"))
                        self.assertNotIn(Path(rel).name, {"README.md", "RUN.json"})
                        self.assertNotRegex(data.lower(), rb"intentional issues:|expected evaluation:|evaluator expectations:|primary route:|intentionally |fixture: ui-only|unrelated inversion-like|__pycache__")
                        src = RAW_ROOT / case["fixture"] / rel.removeprefix("fixture/")
                        original = src.read_bytes()
                        note = prepare.NOTES.get(src.relative_to(RAW_ROOT).as_posix())
                        self.assertEqual(data, original.replace(note.encode(), b"") if note else original)
                    if case["id"] == "discovery-missing-reference":
                        self.assertEqual(set(tree), {"fixture/BRIEF.md"})
                    if case.get("fixture") == "existing-dashboard":
                        self.assertIn(b"USER-CHANGE", tree["fixture/src/styles.css"])

    def test_unreviewed_files_never_copy_and_unknown_fixture_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(prepare, "FIXTURES", Path(temp)):
            folder = Path(temp) / "material-activation"
            folder.mkdir()
            (folder / "answer.md").write_bytes(b"score")
            (folder / "BRIEF.md").write_bytes(b"input")
            case = {"id": "test", "fixture": "material-activation"}
            self.assertEqual(prepare.raw_inputs(case), {"BRIEF.md": b"input"})
            with self.assertRaises(ValueError):
                prepare.raw_inputs({**case, "fixture": "unknown"})
            (folder / "BRIEF.md").unlink()
            with self.assertRaises(ValueError):
                prepare.raw_inputs(case)

    def test_each_case_receives_only_exact_raw_inputs_and_prompt(self):
        raw_snapshots = {name: files(RAW_ROOT / name) for name in RAW_FILES}
        for name, expected_files in RAW_FILES.items():
            self.assertEqual(set(raw_snapshots[name]), expected_files)
        self.assertTrue(CASES)
        with tempfile.TemporaryDirectory() as temporary:
            for case in CASES:
                with self.subTest(case=case["id"]):
                    expected = raw_snapshots[case["fixture"]].copy()
                    del expected["README.md"]
                    if case["fixture"] == "runtime-appearance-brief":
                        expected = {p: v for p, v in expected.items() if p in case["prompt"].split()}
                        self.assertEqual(len(expected), 1)
                    if case["fixture"] == "sample-review":
                        if case["id"] not in {"samples-approved-secondary-language", "samples-secondary-needs-approval"}:
                            del expected["variants/bilingual.md"]
                        if "revision-change.md" not in case["prompt"]:
                            del expected["variants/revision-change.md"]
                    if case["fixture"] == "material-foundations" and "contrast" not in case["id"]:
                        del expected["OPERATIONS.md" if "Practice Steps" in case["prompt"] else "LEARNING.md"]
                    output = Path(temporary) / case["id"]
                    result = subprocess.run(
                        [sys.executable, "-B", str(PREPARE), case["id"], "--output", str(output)],
                        capture_output=True, text=True, encoding="utf-8", timeout=30,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(files(output / "evaluator/fixture"), expected)
                    self.assertEqual((output / "evaluator/PROMPT.txt").read_text(encoding="utf-8"),
                                     case["prompt"] + "\n")
                    run = json.loads((output / "RUN.json").read_text(encoding="utf-8"))
                    self.assertEqual(run["caseId"], case["id"])
                    self.assertEqual(run["prompt"], case["prompt"])
                    self.assertEqual(run["fixture"], case["fixture"])
                    self.assertEqual(run["skillVersion"], MANIFEST["version"])
                    self.assertEqual(set(files(output)),
                                     {"RUN.json", "evaluator/PROMPT.txt"} | {"evaluator/fixture/" + p for p in expected})
        for name, expected in raw_snapshots.items():
            self.assertEqual(files(RAW_ROOT / name), expected)

    def test_preparation_refuses_existing_run_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "existing-run"
            output.mkdir()
            sentinel = output / "review.txt"
            sentinel.write_text("Existing reviewer evidence must survive.", encoding="utf-8")
            before = files(output)
            result = subprocess.run(
                [sys.executable, "-B", str(PREPARE), CASES[0]["id"], "--output", str(output)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Output already exists", result.stderr)
            self.assertEqual(files(output), before)


if __name__ == "__main__":
    unittest.main()
