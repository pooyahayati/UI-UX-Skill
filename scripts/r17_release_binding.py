"""Bind the 3.8.0 portable Skill to the exact R17 candidate and evidence."""
from pathlib import Path

from evidence_json import load_json
from release_version_binding import content_digest, tree_digest, version_digest

ROOT = Path(__file__).resolve().parents[1]
BINDING = "evals/r17-release-version.json"
BEFORE = "1a809b3bb165c50e624efc65a44fb3a00dcde8489defdb50a5899f26192b5adc"
AFTER = "3cb872aee6d321d9f5f5d1b448f5bdc1aac53452508d3218cae80e9f62015808"
RECORDS = {
    "evals/r17-source.json": "1a1929cf32aea622d2863268c33bca8d7139d7290b27c367ff590950e0ab80ea",
    "evals/wordpress-settings/R17_CASES.json": "8ed2a68f3847e494cfaf5498b09110642c95ab0cc4f61bd40647ac111e00da28",
    "evals/wordpress-settings/r17-behavior.json": "77620047553124f60cdb57e6b46c81c7d8ac70c88eb4b10ea59e6a00b2411a0c",
    "evals/wordpress-settings/r17-local-diagnostic.json": "f8a399ad92acf62a1814c4177d76d9316150ba2306bc4e8316416d28d3dba38a",
    "evals/wordpress-settings/evidence/r17/after/report.json": "cc3d3b253eb1f24119d804190e3935e458a51bbe16988e217894b62eb436af12",
    "evals/wordpress-settings/evidence/r17/before/report.json": "81a8ba82f56f80ed8ff67bf712271639e51ff9a70b0ede141edc3054a2c110cd",
    "evals/wordpress-settings/evidence/r17/browser/browser-results.json": "45b5e23578e77af30ecaaf7189317c60fada1a02bb2a47795a986644976604a5",
    "evals/wordpress-settings/evidence/r17/checks.json": "d3b84f1f5fe4b6d4a341831f3aab941621151f4012943781cb43c8dc0298895e",
    "evals/wordpress-settings/evidence/r17/discovery/r12-browser-results.json": "3af2353bedacd4d74071da058eb851fe9d14ff9076cefbf49edd89b77d1d82a8",
    "evals/wordpress-settings/evidence/r17/native/report.json": "3d556cd52418754bc4ea1bf1a66d6e4355d0302c899b67d99fdd6b5c4fb116e4",
    "evals/wordpress-settings/evidence/r17/packages.json": "1d1eb8437e517e26af15d7ff869c0c36e2d618de918b7b94f74d92c40c12cd9f",
    "evals/wordpress-settings/evidence/r17/persian-tasks.json": "a241b66723a140c87b0322780e7c95ce0c9d2227a92f55fb8c7ff942307928f3",
    "evals/wordpress-settings/evidence/r17/validation/r13-validation-results.json": "57cb3d081540cc4818022a03c683fb03fdea4deae6722756d84cfd4ca20563c5"
}


def r17_release_predecessor(actual, binding=None, *, root=ROOT):
    """Return a separate, verified pre-release view. Never rewrite recorded results."""
    if binding is None:
        binding = load_json(root / BINDING)
    expected = {
        "schema_version": 1, "scope": "r17-release-version-only", "normalization": "git-lf",
        "decision": "docs/releases/3.8.0.md#authority",
        "recorded_version": "3.7.2", "release_version": "3.8.0",
        "version_change": {"path": "VERSION", "previous_sha256": version_digest("3.7.2"),
                           "sha256": version_digest("3.8.0")},
        "candidate_before_sha256": BEFORE, "candidate_after_sha256": AFTER,
        "records": RECORDS,
    }
    if (not isinstance(binding, dict) or set(binding) != set(expected) | {"notes"}
            or type(binding.get("schema_version")) is not int
            or any(binding[k] != v for k, v in expected.items())
            or not isinstance(binding["notes"], str) or not binding["notes"].strip()):
        raise ValueError("Invalid R17 release identity or scope")
    if (not isinstance(actual, dict) or actual.get("VERSION") != version_digest("3.8.0")
            or tree_digest(actual) != AFTER):
        raise ValueError("R17 release source identity changed")
    previous = {**actual, "VERSION": version_digest("3.7.2")}
    if tree_digest(previous) != BEFORE:
        raise ValueError("R17 portable release changes exceed VERSION")
    for name, expected_digest in RECORDS.items():
        if content_digest(load_json(root / name)) != expected_digest:
            raise ValueError("Retained R17 record changed: " + name)
    return previous
