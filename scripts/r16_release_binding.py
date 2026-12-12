"""Verify the exact R16 portable patch and retained runtime reports."""
from pathlib import Path

from evidence_json import load_json
from r15_release_binding import AFTER as BEFORE
from release_version_binding import content_digest, tree_digest, version_digest

ROOT = Path(__file__).resolve().parents[1]
AFTER = "85c0c8311c6c49d3a696598a18d2abb11e35dbf6e11177e467d6722147a2d50b"
BINDING = "evals/r16-release-version.json"
RECORDS = {
    "evals/r15-release-version.json": "dff86c4e7469f261c9874ea814705ff242d9d72a1f886853e2fb56f29fd568a7",
    "evals/r16/icons/runtime.json": "429a05ad5d53dd9c1a8f774c8a364115840fb6860a7c28f7a7f5282072b74391",
    "evals/wordpress-settings/r16-fixture-delta.json": "50c37c98459bb67b5cbccbd6022cbcfce562574c1617916df7a087c2d0b9ebb1",
    "evals/wordpress-settings/evidence/r16/discovery/r12-browser-results.json": "ac3a78c3f5c807a1e8f8ab559a4e371c387215bab95887833e11a59e996511ce",
    "evals/wordpress-settings/evidence/r16/regression/browser-results.json": "fbaf2ad5a535e6dd6f1903221b665ff1df5dcae08aafe9859899366cc1071d84",
    "evals/wordpress-settings/evidence/r16/regression/captures.json": "23b76fd87cabccffc0e910d4612283fe9200f0a345c9273f08d0db31924ad24e",
    "evals/wordpress-settings/evidence/r16/validation/r13-validation-results.json": "b4fe8df9fdb4b283bf25da916be859787a1b341356a81bc3aad51da2d547ccd7",
}


def r16_release_predecessor(actual, binding=None, *, root=ROOT):
    """Expose the exact 3.7.1 tree only after verifying the 3.7.2 successor."""
    if binding is None:
        binding = load_json(root / BINDING)
    expected = {
        "schema_version": 1, "scope": "r16-release-version-only", "normalization": "git-lf",
        "decision": "docs/releases/3.7.2.md#authority",
        "recorded_version": "3.7.1", "release_version": "3.7.2",
        "version_change": {"path": "VERSION", "previous_sha256": version_digest("3.7.1"),
                           "sha256": version_digest("3.7.2")},
        "candidate_before_sha256": BEFORE, "candidate_after_sha256": AFTER,
        "records": RECORDS,
    }
    if (not isinstance(binding, dict) or set(binding) != set(expected) | {"notes"}
            or type(binding.get("schema_version")) is not int
            or any(binding[k] != v for k, v in expected.items())
            or not isinstance(binding["notes"], str) or not binding["notes"].strip()):
        raise ValueError("Invalid R16 release identity or scope")
    if (not isinstance(actual, dict) or actual.get("VERSION") != version_digest("3.7.2")
            or tree_digest(actual) != AFTER):
        raise ValueError("R16 release source identity changed")
    previous = {**actual, "VERSION": version_digest("3.7.1")}
    if tree_digest(previous) != BEFORE:
        raise ValueError("R16 portable changes exceed VERSION")
    for name, expected_digest in RECORDS.items():
        if content_digest(load_json(root / name)) != expected_digest:
            raise ValueError("Accepted R16 release record changed: " + name)
    return previous
