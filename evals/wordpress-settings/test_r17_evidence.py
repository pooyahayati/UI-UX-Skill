"""Verify retained evidence. Run the separate producers to obtain fresh evidence."""
import copy
import hashlib
import json
from statistics import median
import unittest

from test_contracts import (ROOT, HERE, canonical_bytes, load_json, r12_runtime_errors,
                            R12_DISCOVERY_IDS, R12_REGRESSION_IDS, R13_VALIDATION_IDS)
from behavior_evaluation import snapshot
from evidence_json import unique_object
from r17_prompts import advise, classify, response_format
from release_version_binding import content_digest, tree_digest
from validate_eval_result import validate_result
from r17_source_binding import GUIDES, PARENT, r17_predecessor, source_record
from r17_release_binding import r17_release_predecessor
from r18_release_binding import r18_release_predecessor
from r18_source_binding import fixture_predecessor, r18_predecessor, runner_predecessor

DATA = HERE / "evidence/r17"
HOSTS = {"current": "7.2", "minimum": "6.8"}
CASES = {(host, page) for host in HOSTS for page in ("simple", "discovery", "workspace")}
INDEX = "d400a0b68df1c9c6c863faf39b2a74bfec222d7054a8628315766566f95ca5a7"
BRIEFS = {"short", "advanced", "operations", "hybrid", "audit", "older", "restricted", "dashboard"}
BEHAVIOR = "77620047553124f60cdb57e6b46c81c7d8ac70c88eb4b10ea59e6a00b2411a0c"
DIAGNOSTIC = "f8a399ad92acf62a1814c4177d76d9316150ba2306bc4e8316416d28d3dba38a"


def sha(path):
    return hashlib.sha256(path.read_bytes() if path.suffix in (".png", ".ttf")
                          else canonical_bytes(path)).hexdigest()


def validate_cases(before, after):
    """Check all paired measurements rather than trust a summary flag."""
    def rows(report, phase):
        if report["phase"] != phase or report["producer"] != sha(HERE / "r17_measure.cjs"):
            raise ValueError("Wrong producer or phase")
        cases = {(row["host"], row["variant"]): row for row in report["cases"]}
        if len(report["cases"]) != len(CASES) or set(cases) != CASES:
            raise ValueError("Incomplete host/pattern matrix")
        for (host, variant), row in cases.items():
            task = row["task"]
            complete = phase == "after" or variant != "workspace"
            if (task["complete"] is not complete or not task["actions"] or task["elapsedMs"] <= 0
                    or task["help"] != 0 or task["wrongDestinations"] != 0
                    or row["env"]["core"] != HOSTS[host]
                    or row["env"]["active_plugins"] != ["wps-specimen/wps-specimen.php"]):
                raise ValueError("Task result or environment")
            if variant == "discovery" and task["actions"].count("one result") != 1:
                raise ValueError("Indirect search")
            runs = row["runs"]
            if len(runs) < 5:
                raise ValueError("Missing trials")
            for run in runs:
                if (run["react"] != 1 or any(type(run[k]) is not int or run[k] <= 0
                        for k in ("requests", "ready", "bytes"))
                        or (variant == "discovery" and (type(run["search"]) is not int or run["search"] < 0))
                        or (variant == "simple" and set(run["owned"]) != {"app.js", "model.js", "style.css"})):
                    raise ValueError("Asset or timing regression")
            expected = {f"{host}-{variant}-{label}.png" for label in ("wide", "narrow", "zoom")}
            if len(row["captures"]) != 3 or {c["file"] for c in row["captures"]} != expected:
                raise ValueError("Capture inventory")
            for c in row["captures"]:
                if (c["root"] is not False or c["overflow"] is not False or c["dir"] != "rtl"
                        or c["zoom"] != ("2" if c["file"].endswith("-zoom.png") else "1")
                        or sha(DATA / phase / c["file"]) != c["sha256"]):
                    raise ValueError("Capture geometry or identity")
                for role, weight in (("regular", "Regular"), ("bold", "Bold")):
                    if not any(f["isCustomFont"] is True and f["familyName"] == "Vazirmatn"
                               and f["postScriptName"] == "Vazirmatn-" + weight
                               and type(f["glyphCount"]) is int and f["glyphCount"] > 0 for f in c[role]):
                        raise ValueError("Rendered typeface")
        return cases

    old, new = rows(before, "before"), rows(after, "after")
    for key in CASES:
        if before["browser"] != after["browser"] or old[key]["env"] != new[key]["env"]:
            raise ValueError("Unmatched test conditions")
        limits = {"requests": 2, "bytes": 16384, "ready": 250}
        if key[1] == "discovery":
            limits["search"] = 50
        for metric, maximum in limits.items():
            if (median(r[metric] for r in new[key]["runs"]) -
                    median(r[metric] for r in old[key]["runs"]) > maximum):
                raise ValueError("Exceeded budget for " + metric)


class R17Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = load_json(DATA / "before/report.json")
        cls.after = load_json(DATA / "after/report.json")
        candidate = r18_release_predecessor(snapshot(ROOT / "skills/ui-ux-skill"))
        cls.files = r17_release_predecessor(r18_predecessor(candidate))

    def test_exact_record_and_candidate(self):
        index = {p.relative_to(DATA).as_posix(): content_digest(load_json(p)) if p.suffix == ".json" else sha(p)
                 for p in DATA.rglob("*") if p.is_file() and (p.suffix == ".json" or p.parent.name == "browser")}
        self.assertEqual(content_digest(index), INDEX)
        parent = r17_predecessor(self.files)
        self.assertEqual(tree_digest(parent), PARENT)
        self.assertEqual({name for name in parent if parent[name] != self.files[name]}, GUIDES)
        for key in (*GUIDES, "VERSION", "SKILL.md", "unknown"):
            with self.assertRaises(ValueError):
                r17_predecessor({**self.files, key: "0" * 64})
        directory = ROOT / "evals/fixtures/wordpress-settings/plugin"
        fixture = {p.relative_to(directory).as_posix(): sha(p) for p in directory.rglob("*") if p.is_file()}
        fixture = fixture_predecessor(fixture)
        self.assertEqual(self.after["fixture"], fixture)
        self.assertEqual({phase: tree_digest(data["fixture"])
                          for phase, data in (("before", self.before), ("after", self.after))},
                         source_record()["fixture"])
        self.assertEqual({p for p in fixture if fixture[p] != self.before["fixture"][p]},
                         {"app.js", "discovery.js", "style.css", "workspace.js", "index.asset.php", "wps-specimen.php"})

    def test_paired_trials_and_mutations(self):
        validate_cases(self.before, self.after)
        for mutation in ("coverage", "runs", "bytes", "fonts", "task", "environment"):
            report = copy.deepcopy(self.after)
            row = report["cases"][0]
            if mutation == "coverage":
                report["cases"].append(row)
            elif mutation == "runs":
                row["runs"].pop()
            elif mutation == "bytes":
                for run in row["runs"]:
                    run["bytes"] += 50000
            elif mutation == "fonts":
                row["captures"][0]["regular"][0]["glyphCount"] = True
            elif mutation == "task":
                row["task"]["complete"] = False
            else:
                report["browser"] = "different"
            with self.assertRaises(ValueError, msg=mutation):
                validate_cases(self.before, report)

    def test_native_zoom_and_modes(self):
        zoom = load_json(DATA / "native/report.json")
        checks = load_json(DATA / "checks.json")
        for report, name in ((zoom, "r17_zoom.cjs"), (checks, "r17_checks.cjs")):
            self.assertEqual(report["fixture"], self.after["fixture"])
            self.assertEqual(report["producer"], runner_predecessor(name, sha(HERE / name)))
        self.assertEqual(len(zoom["cases"]), len(CASES))
        self.assertEqual({(r["host"], r["view"]) for r in zoom["cases"]}, CASES)
        for row in zoom["cases"]:
            self.assertEqual(row["zoom"], 2)
            self.assertIs(row["overflow"], False)
            self.assertIs(row["unobscured"], True)
            self.assertEqual(sha(DATA / "native" / row["file"]), row["sha256"])
        for host, version in HOSTS.items():
            row = checks["hosts"][host]
            self.assertEqual(row["env"]["core"], version)
            self.assertIn("native command" if host == "current" else "search fallback", row["advanced"])
            self.assertEqual({m["mode"] for m in row["feedback"]},
                             {"standard", "reduced", "ownerMotion", "userMotion"})
            for mode in row["feedback"]:
                self.assertEqual(mode["writes"], ["save", "save"])
                self.assertIs(mode["returnedFocus"], True)
                self.assertIs(mode["reconciled"], True)

    def test_persian_tasks(self):
        data = load_json(DATA / "persian-tasks.json")
        self.assertEqual(data["producer"], sha(HERE / "r17_tasks.cjs"))
        self.assertEqual(data["fixture"], self.after["fixture"])
        self.assertEqual(set(data["hosts"]), set(HOSTS))
        for host, version in HOSTS.items():
            row = data["hosts"][host]
            self.assertEqual(row["env"]["core"], version)
            self.assertEqual([task["view"] for task in row["traces"]], ["simple", "discovery", "workspace"])
            for trace, length in zip(row["traces"], (2, 6, 3), strict=True):
                self.assertEqual(trace["wrong"], [])
                self.assertEqual(trace["help"], [])
                self.assertEqual(len(trace["actions"]), length)
                self.assertGreater(trace["elapsedMs"], 0)
                self.assertIs(trace["persisted"], None if length == 3 else True)

    def test_isolated_design_responses(self):
        requests = load_json(HERE / "R17_CASES.json")
        report = load_json(HERE / "r17-behavior.json")
        self.assertEqual(content_digest(report), BEHAVIOR)
        self.assertEqual(set(requests), BRIEFS)
        self.assertEqual(report["candidate_sha256"], tree_digest(self.files))
        package = load_json(DATA / "packages.json")
        self.assertEqual(report["skillVersion"], package["version"])
        self.assertEqual(report["archive_sha256"], package["checks"][1]["sha256"])
        self.assertEqual({row["id"] for row in report["cases"]}, BRIEFS)
        self.assertEqual(len({row["evaluator"] for row in report["cases"]}), len(BRIEFS))
        # The immutable reviewed record supplies the invariant wording for this
        # project-specific suite. Do not mix it into the general eval inventory.
        manifest = {"version": package["version"], "cases": [
            {"id": row["id"], "invariants": [item["text"] for item in row["invariants"]]}
            for row in report["cases"]]}
        self.assertEqual(validate_result(report, manifest=manifest, require_all=True), [])
        for row in report["cases"]:
            name = row["id"]
            self.assertEqual(row["input_sha256"], hashlib.sha256(requests[name].encode()).hexdigest())
            self.assertEqual(row["output"], f"r17-outputs/{name}.md")
            self.assertEqual(row["output_sha256"], sha(HERE / row["output"]))
            self.assertEqual(row["triggerMode"], "explicit")
            self.assertEqual(row["result"], "pass")
            self.assertEqual(len(row["invariants"]), 2)
            for item in row["invariants"]:
                self.assertEqual(item["result"], "pass")
                self.assertTrue(item["evidence"].strip())
        changed = copy.deepcopy(report)
        changed["cases"][0]["invariants"][0]["result"] = "fail"
        self.assertTrue(validate_result(changed, manifest=manifest, require_all=True))
        changed["cases"].pop(0)
        self.assertTrue(validate_result(changed, manifest=manifest, require_all=True))

    def test_separate_local_diagnostic_inputs(self):
        # This checks reproducibility of the inputs, never a passing model verdict.
        data = load_json(HERE / "r17-local-diagnostic.json")
        self.assertEqual(content_digest(data), DIAGNOSTIC)
        self.assertEqual(data["candidate"], tree_digest(self.files))
        requests = load_json(HERE / "R17_CASES.json")
        self.assertEqual(set(data["responses"]), BRIEFS)
        for key, row in data["responses"].items():
            question = requests[key]
            route = json.loads(row["route"]["text"], object_pairs_hook=unique_object)["id"]
            self.assertEqual(route, "dashboard" if key == "dashboard" else "wordpress-plugin")
            for name, messages, schema in (
                ("route", classify(question), response_format()),
                ("answer", advise(key, question, route), response_format(key)),
            ):
                self.assertEqual(row[name]["finish"], "stop")
                self.assertEqual(row[name]["input_sha256"],
                                 content_digest({"messages": messages, "response_format": schema}))
                output = json.loads(row[name]["text"], object_pairs_hook=unique_object)
                self.assertEqual(set(output), set(schema["schema"]["required"]))
                self.assertEqual(messages[-1], {"role": "user", "content": question})

    def test_compatibility_reports(self):
        for folder, name, ids in (
                ("browser", "browser-results.json", R12_REGRESSION_IDS),
                ("discovery", "r12-browser-results.json", R12_DISCOVERY_IDS),
                ("validation", "r13-validation-results.json", R13_VALIDATION_IDS)):
            report = load_json(DATA / folder / name)
            guides = None if folder == "browser" else {k: self.files[k] for k in GUIDES}
            name = f"run_{folder}.cjs"
            runner = runner_predecessor(name, sha(HERE / name))
            self.assertEqual(r12_runtime_errors(report, guides, self.after["fixture"], runner, ids,
                                                historical=False), [])
            for image in report.get("captures", []):
                self.assertEqual(sha(DATA / folder / image["file"]), image["sha256"])
            if folder == "browser":
                self.assertEqual([v["core"] for v in report["versions"]], ["7.1.3", "6.8"])
                self.assertEqual(len(list((DATA / folder).glob("*.png"))), 11)


if __name__ == "__main__":
    unittest.main()
