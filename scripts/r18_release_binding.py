"""Bind the 3.8.1 portable Skill to the exact R18 candidate and evidence."""
from pathlib import Path

from evidence_json import load_json
from release_version_binding import content_digest, tree_digest, version_digest

ROOT = Path(__file__).resolve().parents[1]
BINDING = "evals/r18-release-version.json"
BEFORE = "4cb023b1a2df2696d460fc9b01ab240d4b4c42047835e1d732f332ba12618bb9"
AFTER = "d99db4a6041d88e15d4348eeb6782727b9c84354bc5e219cfa0201ff8580bcc3"
RECORDS = {
    "evals/r18-source.json": "56e1b55e29d1d60a292b3a4c340906c2a04583fbcdfaa094f6552909e144fb0e",
    "evals/wordpress-settings/R18_CASES.json": "39baf275d9f2855959f0f514f2ec731d8992f0054ad4af9c0be88f1ab24fdfd0",
    "evals/wordpress-settings/r18-behavior.json": "2413f6b774fcd6186094cc29a26e036557dc2fa2d2785f41cf876e41f3d6ef33",
    "evals/wordpress-settings/evidence/r18/browser.json": "8e470efcb20ae7193c66d738d897bd9341bb3b7ae5e9493a5c3081a56f7e3455",
    "evals/wordpress-settings/evidence/r18/checks.json": "26c6e2917992f588441717bc4a79550ded19947f5160b69672a63f628e1bce57",
    "evals/wordpress-settings/evidence/r18/discovery/r12-browser-results.json": "16170199c782f2299113f2424fc424738a0fde97bb627903fb2e1e790c254aa5",
    "evals/wordpress-settings/evidence/r18/native/report.json": "634361fea95c3ad3fbe98cb1631487c7ccae5e66807ba71ca3cc97f9273cb795",
    "evals/wordpress-settings/evidence/r18/packages.json": "61e0e01143375b9430bcddd214c11b2bb67339734d981a8f08d0088fedc78fa0",
    "evals/wordpress-settings/evidence/r18/regression/browser-results.json": "8910f8810fb581790a07a4e916918b001b7c7debfbfb81de9e7b682fe1ea98b2",
    "evals/wordpress-settings/evidence/r18/regression/captures.json": "fe4f401df8b0b2ac363523c299819531cc5640593be3af8139754adbda92cebf",
    "evals/wordpress-settings/evidence/r18/validation/r13-validation-results.json": "e8921b42cb7d1cdc12fb784368a40c54e6d7c210f35a38c9cb460a14953beca1"
}


def r18_release_predecessor(actual, binding=None, *, root=ROOT):
    """Return a separate, verified pre-release view. Never rewrite recorded results."""
    if binding is None:
        binding = load_json(root / BINDING)
    expected = {
        "schema_version": 1, "scope": "r18-release-version-only", "normalization": "git-lf",
        "decision": "docs/releases/3.8.1.md#authority",
        "recorded_version": "3.8.0", "release_version": "3.8.1",
        "version_change": {"path": "VERSION", "previous_sha256": version_digest("3.8.0"),
                           "sha256": version_digest("3.8.1")},
        "candidate_before_sha256": BEFORE, "candidate_after_sha256": AFTER,
        "records": RECORDS,
    }
    if (not isinstance(binding, dict) or set(binding) != set(expected) | {"notes"}
            or type(binding.get("schema_version")) is not int
            or any(binding[k] != v for k, v in expected.items())
            or not isinstance(binding["notes"], str) or not binding["notes"].strip()):
        raise ValueError("Invalid R18 release identity or scope")
    if (not isinstance(actual, dict) or actual.get("VERSION") != version_digest("3.8.1")
            or tree_digest(actual) != AFTER):
        raise ValueError("R18 release source identity changed")
    previous = {**actual, "VERSION": version_digest("3.8.0")}
    if tree_digest(previous) != BEFORE:
        raise ValueError("R18 portable release changes exceed VERSION")
    for name, expected_digest in RECORDS.items():
        if content_digest(load_json(root / name)) != expected_digest:
            raise ValueError("Retained R18 record changed: " + name)
    return previous
