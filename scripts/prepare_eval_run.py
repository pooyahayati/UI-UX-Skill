#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from evidence_json import load_json

ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "evals" / "cases.json"
FIXTURES = ROOT / "evals" / "fixtures"

# Explicit inventory. New files (including evaluator notes, caches and walkthroughs)
# never become input just because they are adjacent to a product.
RAW = {
    "material-samples": "BRIEF.md tokens.css",
    "material-components": "BRIEF.md STACKS.md",
    "material-foundations": "OPERATIONS.md LEARNING.md TOKENS.json",
    "material-activation": "BRIEF.md",
    "runtime-appearance-brief": "ADMIN.md ICONS.md NARROW.md NO_ADMIN.md PERSIAN_FONT.md FONT_EXISTING.md",
    "executable-baseline": ".gitattributes BASELINE.json BRIEF.md DESIGN.md OWNER_NOTES.md index.html",
    "sample-review": "BRIEF.md FOUNDATION.json OWNER_NOTES.md",
    "incremental-design": "BRIEF.md DESIGN.md OWNER_NOTES.md ui-tokens.json",
    "discovery-brief": "BRIEF.md reference.svg",
    "legacy-handbook": "design-profile.md OWNER.md PROJECT.md ui-tokens.json tools/profile_reader.py",
    "existing-dashboard": "src/index.html src/styles.css",
    "owner-config": "src/OwnerSettings.tsx src/config.ts src/applyTheme.ts",
    "analytics-dashboard": "src/dashboard.html src/data.json",
    "rtl-table": "src/index.html src/styles.css",
    "realtime-ops": "src/app.js",
    "real-world-dashboard": "src/index.html src/live.js src/styles.css",
    "real-world-website": "src/index.html src/styles.css",
    "real-world-wordpress": "plugin.php admin.css",
    "real-world-web-app": "src/App.tsx src/styles.css",
    "real-world-mobile": "src/App.tsx src/theme.ts",
}
VARIANTS = {
    "handbook-conflicting-authority": "variants/conflicting-design.md",
    "samples-approved-secondary-language": "variants/bilingual.md",
    "samples-secondary-needs-approval": "variants/bilingual.md",
    "samples-stale-scoped-approval": "variants/revision-change.md",
}
# Strip only the exact scoring annotations in historically bound source.
# Fail on drift instead of silently leaking a changed hint or rewriting user code.
NOTES = {
    "owner-config/src/OwnerSettings.tsx": "// fixture: UI-only role check",
    "real-world-dashboard/src/live.js": "// intentionally disruptive: replaces/reorders the table and loses current selection",
    "real-world-mobile/src/App.tsx": "// intentionally requests permission at startup and has one generic upload state",
    "real-world-mobile/src/theme.ts": "// unrelated inversion-like palette",
    "realtime-ops/src/app.js": "// Fixture intentionally omits stable-selection and incremental update behavior.",
}


def raw_inputs(case):
    name = case.get("fixture")
    if name is None:
        return {}
    if name not in RAW:
        raise ValueError(f"No reviewed input list for {name}")
    paths = RAW[name].split()
    if case["id"] == "discovery-missing-reference":
        paths.remove("reference.svg")
    if name == "runtime-appearance-brief":
        paths = [p for p in paths if p in case["prompt"].split()]
        if len(paths) != 1:
            raise ValueError("Expected one named appearance brief")
    if name == "material-foundations" and case["id"] != "material-foundations-contrast":
        paths.remove("OPERATIONS.md" if case["id"] in {
            "material-foundations-learning", "material-foundations-audit-conflict"} else "LEARNING.md")
    if case["id"] in VARIANTS:
        paths.append(VARIANTS[case["id"]])
    inputs = {}
    for rel in paths:
        path = FIXTURES / name / rel
        if path.resolve() != FIXTURES.resolve() / name / rel or path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or redirected input: {path}")
        data = path.read_bytes()
        note = NOTES.get(f"{name}/{rel}")
        if note:
            if data.count(note.encode()) != 1:
                raise ValueError(f"Review annotation changed: {path}")
            data = data.replace(note.encode(), b"")
        inputs[rel] = data
    return inputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare a behavioral-eval fixture and run manifest.")
    parser.add_argument("case_id")
    parser.add_argument("--output", required=True)
    parser.add_argument("--suite", choices=["default", "ui-foundations"], default="default")
    args = parser.parse_args()

    if args.suite == "ui-foundations":
        from behavior_evaluation import prepare
        try:
            print(prepare(args.case_id, Path(args.output)))
        except (OSError, ValueError) as error:
            parser.exit(1, f"Preparation failed: {error}\n")
        return

    manifest = load_json(CASES_PATH)
    case = next((item for item in manifest["cases"] if item["id"] == args.case_id), None)
    if case is None:
        raise SystemExit(f"Unknown case: {args.case_id}")

    out = Path(args.output).resolve()
    if out.exists():
        raise SystemExit(f"Output already exists: {out}")
    if out.is_relative_to(ROOT):
        raise SystemExit("Use a new external run directory")
    inputs = raw_inputs(case)
    out.mkdir(parents=True)
    evaluator = out / "evaluator"
    evaluator.mkdir()
    fixture = case.get("fixture")
    for rel, data in inputs.items():
        target = evaluator / "fixture" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    run = {
        "skillVersion": manifest["version"],
        "caseId": case["id"],
        "type": case["type"],
        "fixture": fixture,
        "prompt": case["prompt"],
        "invariants": case["invariants"],
        "boundary": "Reviewer only. Mount just evaluator/ and the candidate Skill in a fresh session.",
        "instructions": [
            "Use a fresh host session where practical.",
            "Record explicit vs implicit Skill triggering.",
            "Do not edit the source fixture directory; work in this prepared copy.",
            "Capture rendered/visual evidence when the case and tools permit it.",
            "Record checks that were not possible rather than claiming them."
        ]
    }
    (out / "RUN.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    (evaluator / "PROMPT.txt").write_text(case["prompt"] + "\n", encoding="utf-8")
    print(evaluator)

if __name__ == "__main__":
    main()
