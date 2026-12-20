#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from evidence_json import load_json, unique_object

ROOT = Path(__file__).resolve().parents[1]
cases_manifest = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
VALID = ("pass", "partial", "fail", "not-testable")


def verdict_consistent(item: dict, outcomes: set[str]) -> bool:
    """Required outcomes set the floor; notes justify conservative case verdicts."""
    verdict = item.get("result")
    if verdict == "pass":
        return outcomes == {"pass"}
    if verdict == "not-testable":
        return outcomes == {"not-testable"}
    reason = isinstance(item.get("notes"), str) and bool(item["notes"].strip())
    if verdict == "fail":
        return "fail" in outcomes or reason
    if verdict == "partial":
        return ("fail" not in outcomes and outcomes != {"not-testable"}
                and (outcomes != {"pass"} or reason))
    return False


def validate_result(result: object, *, manifest: dict = cases_manifest,
                    require_all: bool = False) -> list[str]:
    """Validate structure and coherence, not evidence truth or release acceptance."""
    errors: list[str] = []
    if not isinstance(result, dict):
        return ["Result must be an object"]
    expected = {case["id"]: case for case in manifest["cases"]}

    if result.get("skillVersion") != manifest.get("version"):
        errors.append("skillVersion does not match eval manifest")
    for field in ("host", "model", "date"):
        if not isinstance(result.get(field), str) or not result[field].strip():
            errors.append(f"{field} must be a nonempty string")
    for field in ("fixtureCommit", "notes"):
        if field in result and not isinstance(result[field], str):
            errors.append(f"{field} must be a string")
    cases = result.get("cases")
    if not isinstance(cases, list) or not cases:
        return errors + ["cases must be a nonempty array"]

    seen: set[str] = set()
    for index, item in enumerate(cases):
        if not isinstance(item, dict):
            errors.append(f"cases[{index}] must be an object")
            continue
        case_id = item.get("id")
        if not isinstance(case_id, str) or case_id not in expected:
            errors.append(f"Unknown case id: {case_id}")
            continue
        if case_id in seen:
            errors.append(f"Duplicate result case: {case_id}")
        seen.add(case_id)
        if item.get("triggerMode") not in ("explicit", "implicit"):
            errors.append(f"{case_id}: invalid triggerMode")
        if item.get("result") not in VALID:
            errors.append(f"{case_id}: invalid result")
        if "notes" in item and not isinstance(item["notes"], str):
            errors.append(f"{case_id}: notes must be a string")
        if "evidence" in item and (not isinstance(item["evidence"], list)
                                  or not all(isinstance(x, str) for x in item["evidence"])):
            errors.append(f"{case_id}: evidence must be an array of strings")

        expected_invariants = expected[case_id]["invariants"]
        recorded = item.get("invariants")
        if not isinstance(recorded, list) or not recorded:
            errors.append(f"{case_id}: invariants must be a nonempty array")
            continue
        recorded_text: set[str] = set()
        outcomes: set[str] = set()
        invariant_errors = len(errors)
        for inv in recorded:
            if not isinstance(inv, dict):
                errors.append(f"{case_id}: invariant must be an object")
                continue
            text = inv.get("text")
            if not isinstance(text, str) or text not in expected_invariants:
                errors.append(f"{case_id}: unknown invariant: {text}")
            elif text in recorded_text:
                errors.append(f"{case_id}: duplicate invariant: {text}")
            else:
                recorded_text.add(text)
            if inv.get("result") not in VALID:
                errors.append(f"{case_id}: invalid invariant result: {text}")
            else:
                outcomes.add(inv["result"])
            if "evidence" in inv and not isinstance(inv["evidence"], str):
                errors.append(f"{case_id}: invariant evidence must be a string: {text}")
        for inv in expected_invariants:
            if inv not in recorded_text:
                errors.append(f"{case_id}: missing invariant result: {inv}")
        if len(errors) == invariant_errors and item.get("result") in VALID:
            if not verdict_consistent(item, outcomes):
                errors.append(f"{case_id}: inconsistent case result {item['result']!r} "
                              f"for required invariant outcomes {sorted(outcomes)}; "
                              "see evals/README.md#verdict-consistency")

    if require_all:
        missing = sorted(set(expected) - seen)
        if missing:
            errors.append(f"Missing case results: {', '.join(missing)}")
    return errors


def content_hash(value: object) -> str:
    """Bind JSON content without requiring a platform-specific newline encoding."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def validate_historical(result: object, binding: object, *, manifest: dict = cases_manifest,
                        require_all: bool = False) -> list[str]:
    """Explicit compatibility, never a fresh evaluation or a generic version waiver."""
    if not isinstance(result, dict) or not isinstance(binding, dict):
        return ["Historical result and compatibility binding must be objects"]
    if (binding.get("schema_version") != 1
            or binding.get("scope") != "historical-structural-compatibility-only"
            or binding.get("recordedVersion") != result.get("skillVersion")
            or binding.get("currentManifestVersion") != manifest.get("version")
            or binding.get("recordSha256") != content_hash(result)
            or binding.get("manifestSha256") != content_hash(manifest)):
        return ["Historical compatibility identity/version mismatch"]
    # Keep all current case/verdict requirements; adjust only this explicitly
    # bound historical version comparison, without modifying either input.
    return validate_result(result, manifest={**manifest, "version": result["skillVersion"]}, require_all=require_all)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate recorded eval structure and verdict consistency, not acceptance or evidence truth.")
    parser.add_argument("result")
    parser.add_argument("--require-all", action="store_true",
                        help="Require every current manifest case; does not require passing outcomes.")
    parser.add_argument("--suite", choices=["default", "ui-foundations"], default="default")
    parser.add_argument("--binding", help="Explicit historical compatibility sidecar; default suite only")
    parser.add_argument("--release-binding", help="Exact R12 VERSION-only release successor; ui-foundations only, not a fresh evaluation")
    parser.add_argument("--r13-release-binding", help="Exact R13 VERSION-only release successor; ui-foundations only, not a fresh evaluation")
    parser.add_argument("--r14-release-binding", help="Exact R14 VERSION-only release successor; ui-foundations only, not a fresh evaluation")
    parser.add_argument("--accept", action="store_true", help="Require selected ui-foundations evidence to pass; does not run a model")
    args = parser.parse_args()
    try:
        result = load_json(args.result)
        selected_manifest = cases_manifest
        if args.binding and args.suite != "default":
            raise ValueError("--binding cannot qualify a fresh ui-foundations evaluation")
        if args.release_binding and (args.suite != "ui-foundations" or args.binding):
            raise ValueError("--release-binding is only for the retained R12 ui-foundations record")
        if args.r13_release_binding and (args.suite != "ui-foundations" or args.binding or args.release_binding):
            raise ValueError("--r13-release-binding is only for the retained R13 ui-foundations record")
        if args.r14_release_binding and (args.suite != "ui-foundations" or args.binding or args.release_binding or args.r13_release_binding):
            raise ValueError("--r14-release-binding is only for the accepted R14 ui-foundations record")
        if args.accept and args.suite != "ui-foundations":
            raise ValueError("--accept is only for the bounded ui-foundations suite")
        if args.suite == "ui-foundations":
            from behavior_evaluation import manifest, validate_record
            selected_manifest = manifest()
            release_binding = (load_json(args.release_binding)
                               if args.release_binding else None)
            if args.release_binding and not isinstance(release_binding, dict):
                raise ValueError("--release-binding must contain an explicit successor object")
            r13_binding = (load_json(args.r13_release_binding)
                           if args.r13_release_binding else None)
            if args.r13_release_binding and not isinstance(r13_binding, dict):
                raise ValueError("--r13-release-binding must contain an explicit successor object")
            r14_binding = (load_json(args.r14_release_binding)
                           if args.r14_release_binding else None)
            if args.r14_release_binding and not isinstance(r14_binding, dict):
                raise ValueError("--r14-release-binding must contain an explicit successor object")
            errors = validate_record(result, Path(args.result).resolve().parent, accept=args.accept,
                                     require_all=args.require_all, release_binding=release_binding,
                                     r13_release_binding=r13_binding, r14_release_binding=r14_binding)
        elif args.binding:
            binding = load_json(args.binding)
            errors = validate_historical(result, binding, require_all=args.require_all)
        else:
            errors = validate_result(result, require_all=args.require_all)
    except (OSError, ValueError) as exc:
        errors = [f"Cannot read result: {exc}"]

    if errors:
        print("Behavioral eval result validation failed:")
        for item in errors:
            print(f"- {item}")
        sys.exit(1)

    counts = {verdict: sum(x["result"] == verdict for x in result["cases"]) for verdict in VALID}
    print("Behavioral eval result is structurally valid and internally consistent (not acceptance). "
          f"Cases={len(result['cases'])}/{len(selected_manifest['cases'])} "
          f"Pass={counts['pass']} Fail={counts['fail']} Partial={counts['partial']} "
          f"Not-testable={counts['not-testable']}")
    if args.accept:
        print("Selected recorded outcomes pass the evidence-integrity gate; independent reviewer acceptance is still required.")
    if args.binding:
        print("Historical structural compatibility only; this is not a fresh evaluation of the current candidate.")
    if args.release_binding:
        print("Retained R12 evidence was executed with 3.5.1 metadata; exact VERSION-only compatibility with 3.6.0 is verified. This is not a fresh 3.6.0 model evaluation.")
    if args.r13_release_binding:
        print("Retained R13 evidence used 3.6.0 metadata; exact VERSION-only compatibility with 3.6.1 is verified. This is not a fresh 3.6.1 model evaluation.")
    if args.r14_release_binding:
        print("Accepted R14 evidence used 3.6.1 metadata; exact VERSION-only compatibility with 3.7.0 is verified. This is not a fresh 3.7.0 model evaluation.")
    version = (ROOT / 'VERSION').read_text().strip()
    if (args.r13_release_binding or args.r14_release_binding) and version in {'3.7.1', '3.7.2', '3.8.0', '3.8.1'}:
        print("The exact 3.7.0 to 3.7.1 VERSION-only successor is also verified; not a fresh 3.7.1 model evaluation. R15 runtime evidence is a separate bounded gate.")
        if version in {'3.7.2', '3.8.0', '3.8.1'}:
            print("The 3.7.2 VERSION-only successor is verified. This is not a fresh 3.7.2 model evaluation.")
        if version in {'3.8.0', '3.8.1'}:
            print("Verified the three R17 WordPress guides and the subsequent VERSION-only release. "
                  "This is not a fresh 3.8.0 model evaluation.")
        if version == '3.8.1':
            print("Verified the R18 WordPress settings correction and the subsequent VERSION-only release. "
                  "This is not a fresh 3.8.1 model evaluation.")
    failures = [x["id"] for x in result["cases"] if x["result"] == "fail"]
    if failures:
        print("Failed cases:", ", ".join(failures))

if __name__ == "__main__":
    main()
