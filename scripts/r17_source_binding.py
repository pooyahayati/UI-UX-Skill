"""Reverse the three authorized WordPress guide changes for retained evidence."""
from pathlib import Path

from evidence_json import load_json
from r16_release_binding import AFTER as PARENT
from release_version_binding import content_digest, tree_digest, version_digest

ROOT = Path(__file__).resolve().parents[1]
BINDING = "evals/r17-source.json"
RECORD = "1a1929cf32aea622d2863268c33bca8d7139d7290b27c367ff590950e0ab80ea"
GUIDES = {"references/products/wordpress-plugin.md", "references/products/wordpress/settings.md",
          "references/products/wordpress/components.md"}


def source_record(root=ROOT):
    record = load_json(root / BINDING)
    if (content_digest(record) != RECORD or record["parent_sha256"] != PARENT
            or set(record["changes"]) != GUIDES):
        raise ValueError("Unexpected R17 source record or scope")
    return record


def r17_predecessor(actual, *, root=ROOT):
    """Match the full candidate before projecting any path back to R16."""
    if isinstance(actual, dict) and actual.get("VERSION") == version_digest("3.8.1"):
        from r18_release_binding import r18_release_predecessor
        actual = r18_release_predecessor(actual, root=root)
    if isinstance(actual, dict) and actual.get("VERSION") == version_digest("3.8.0"):
        from r17_release_binding import r17_release_predecessor
        from r18_source_binding import released_view
        actual = r17_release_predecessor(released_view(actual, root=root), root=root)
    record = source_record(root)
    if not isinstance(actual, dict) or tree_digest(actual) != record["candidate_sha256"]:
        raise ValueError("R17 candidate inventory or content changed")
    previous = actual.copy()
    for name, binding in record["changes"].items():
        if actual[name] != binding["sha256"] or binding["previous_sha256"] == actual[name]:
            raise ValueError("R17 guidance binding mismatch: " + name)
        previous[name] = binding["previous_sha256"]
    if tree_digest(previous) != PARENT:
        raise ValueError("R17 predecessor is not the released 3.7.2 tree")
    return previous
