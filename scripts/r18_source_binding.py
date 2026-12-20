"""Validate R18 independently before reconstructing any historical R17 input."""
from pathlib import Path

from evidence_json import load_json
from r17_release_binding import AFTER as PARENT
from release_version_binding import content_digest, tree_digest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "references/products/wordpress/settings.md"
RECORD = "56e1b55e29d1d60a292b3a4c340906c2a04583fbcdfaa094f6552909e144fb0e"


def source_record(root=ROOT):
    record = load_json(root / "evals/r18-source.json")
    if (content_digest(record) != RECORD or record["parent_sha256"] != PARENT
            or set(record["changes"]) != {GUIDE}):
        raise ValueError("Invalid R18 source record")
    return record


def _previous(actual, changes, after, before):
    if not isinstance(actual, dict) or tree_digest(actual) != after:
        raise ValueError("R18 candidate inventory or content changed")
    previous = actual.copy()
    for name, binding in changes.items():
        if actual.get(name) != binding["sha256"] or binding["previous_sha256"] == actual[name]:
            raise ValueError("R18 change mismatch: " + name)
        previous[name] = binding["previous_sha256"]
    if tree_digest(previous) != before:
        raise ValueError("R18 predecessor mismatch")
    return previous


def r18_predecessor(actual, *, root=ROOT):
    record = source_record(root)
    return _previous(actual, record["changes"], record["candidate_sha256"], PARENT)


def released_view(actual, *, root=ROOT):
    """Only the exact release and its reviewed successor have 3.8.0 metadata."""
    if tree_digest(actual) == PARENT:
        return actual
    try:
        return r18_predecessor(actual, root=root)
    except ValueError as exc:
        raise ValueError("R17 release source identity mismatch: " + str(exc)) from exc


def fixture_predecessor(actual):
    fixture = source_record()["fixture"]
    return _previous(actual, fixture["changes"], fixture["after"], fixture["before"])


def runner_predecessor(name, actual_sha):
    change = source_record()["runner"].get(name)
    if change is None:
        return actual_sha
    if actual_sha != change["sha256"]:
        raise ValueError("R18 runner mismatch: " + name)
    return change["previous_sha256"]
