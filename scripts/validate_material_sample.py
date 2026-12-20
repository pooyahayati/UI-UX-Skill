"""Authored specimen gate/asset consistency, not consent or browser conformance."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit
from evidence_json import load_json

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "evals/material/ham-amooz"


def named(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.roots = []
        self.body_count = 0

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.roots.append(attrs)
        if tag == "body":
            self.body_count += 1


def matches_page(path, identity):
    if path.suffix.lower() != ".html" or not isinstance(identity, dict):
        return False
    parser = Document()
    try:
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    except (OSError, ValueError, AssertionError):
        return False
    if len(parser.roots) != 1 or parser.body_count != 1:
        return False
    attrs = dict(parser.roots[0])
    fields = {"lang": "default_language", "dir": "direction", "data-theme": "theme",
              "data-sample-revision": "sample_revision", "data-handbook-revision": "handbook_revision"}
    return (len(attrs) == len(parser.roots[0]) and identity.get("direction") in ("ltr", "rtl")
            and identity.get("theme") in ("light", "dark")
            and all(named(identity.get(k)) and attrs.get(a) == identity[k] for a, k in fields.items()))


def approval_matches(approval: object, identity: dict) -> bool:
    return (isinstance(approval, dict)
            and all(named(approval.get(k)) for k in ("actor", "source", "date", "scope"))
            and approval.get("identity") == identity)


def validate_metadata(data: dict, sample: Path = SAMPLE) -> list[str]:
    if not isinstance(data, dict):
        return ["invalid sample record"]
    errors = []
    # This file describes a primary proposal. Later decisions have their own
    # nested records and never imply authority to ship a product.
    if data.get("phase") != "primary" or data.get("rollout_authority") is not None:
        errors.append("invalid primary phase or rollout authority")
    if sample.resolve() == SAMPLE.resolve() and (
            data.get("kind") != "authored-primary-example" or data.get("approval") is not None
            or data.get("last_approved_baseline") is not None or data.get("backend") is not False
            or data.get("admin") is not False or data.get("entry") != "index.html"
            or data.get("handbook") != "DESIGN.md"):
        errors.append("authored primary has no product approval, backend, admin or alternate entry")
    for key in ("sample_revision", "handbook_revision", "default_language", "direction", "theme"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"missing identity: {key}")
    identity = {k: data.get(k) for k in
                ("sample_revision", "handbook_revision", "default_language", "direction", "theme")}

    def local_file(raw: object) -> bool:
        if not named(raw) or "\x00" in raw or "\\" in raw or Path(raw).is_absolute():
            return False
        try:
            url = urlsplit(raw)
            path = (sample / raw).resolve(strict=True)
        except (ValueError, RuntimeError, OSError):
            return False
        if url.scheme or url.netloc or url.query or url.fragment:
            return False
        boundary = ROOT / "evals" if sample.resolve() == SAMPLE.resolve() else sample.resolve()
        return path.is_relative_to(boundary) and path.is_file() and not (sample / raw).is_symlink()

    def page_matches(raw, expected):
        return (local_file(raw) and (sample / raw).resolve().is_relative_to(sample.resolve())
                and matches_page(sample / raw, expected))

    for field in ("entry", "handbook", "brief", "foundations"):
        if not local_file(data.get(field)):
            errors.append(f"missing/out-of-scope artifact: {field}")
    if not page_matches(data.get("entry"), identity):
        errors.append("primary HTML identity disagrees with metadata")
    primary = data.get("approval")
    if primary is not None and not approval_matches(primary, identity):
        errors.append("primary approval is not provenance/revision bound")
    dark = data.get("dark", {})
    if not isinstance(dark, dict):
        return errors + ["invalid dark record"]
    theme_parent = None
    if dark.get("status") == "not-started":
        if any(dark.get(k) is not None for k in ("entry", "parent", "approval", "identity", "applicability")):
            errors.append("unstarted dark has premature artifact/approval")
    elif dark.get("status") in ("proposed", "approved"):
        if not approval_matches(primary, identity) or dark.get("parent") != identity:
            errors.append("dark requires exact approved primary parent")
        if (identity["theme"] == "dark" or not page_matches(dark.get("entry"), dark.get("identity"))
                or dark.get("applicability") is not None):
            errors.append("derived dark artifact missing, duplicated or mismatched")
        dark_identity = dark.get("identity")
        if (not isinstance(dark_identity, dict) or dark_identity.get("theme") != "dark"
                or dark_identity.get("default_language") != identity["default_language"]
                or dark_identity.get("direction") != identity["direction"]
                or not named(dark_identity.get("sample_revision")) or not named(dark_identity.get("handbook_revision"))):
            errors.append("invalid derived dark identity")
        if dark.get("status") == "approved" and not approval_matches(dark.get("approval"), dark_identity):
            errors.append("dark approval is not provenance/revision bound")
        if dark.get("status") == "proposed" and dark.get("approval") is not None:
            errors.append("proposed dark cannot carry approval")
        if dark.get("status") == "approved" and approval_matches(dark.get("approval"), dark_identity):
            theme_parent = dark_identity
    elif dark.get("status") in ("not-applicable", "covered-by-primary"):
        valid_parent = approval_matches(primary, identity) and dark.get("parent") == identity
        if not valid_parent:
            errors.append("theme applicability requires exact approved primary parent")
        if any(dark.get(k) is not None for k in ("entry", "identity", "approval")):
            errors.append("theme applicability cannot fabricate a derived dark artifact/approval")
        if dark["status"] == "covered-by-primary":
            valid_applicability = identity["theme"] == "dark"
        else:
            applicability = dark.get("applicability")
            valid_applicability = (isinstance(applicability, dict) and identity["theme"] == "light"
                and applicability.get("requirement") == "not-required"
                and local_file(applicability.get("product_source"))
                and isinstance(applicability.get("reason"), str) and bool(applicability["reason"].strip())
                and approval_matches(applicability.get("decision"), identity))
        if not valid_applicability:
            errors.append("theme applicability lacks product scope, reason or bound owner decision")
        if valid_parent and valid_applicability:
            theme_parent = identity
    else:
        errors.append("unknown dark status")
    secondary = data.get("secondary", {})
    if not isinstance(secondary, dict):
        return errors + ["invalid secondary record"]
    if secondary.get("approval") is not None:
        errors.append("secondary status cannot carry approval")
    if secondary.get("status") == "not-applicable":
        if not local_file(secondary.get("source")):
            errors.append("secondary N/A needs product source")
        if any(secondary.get(k) is not None for k in ("entry", "authorization", "parent", "identity")):
            errors.append("secondary N/A cannot have an artifact/authorization")
    elif secondary.get("status") == "proposed":
        if theme_parent is None:
            errors.append("secondary requires satisfied applicable theme gate")
        if secondary.get("parent") != theme_parent:
            errors.append("secondary parent is stale")
        authority = secondary.get("authorization")
        if (not isinstance(authority, dict) or not all(named(authority.get(k))
                for k in ("actor", "source", "scope", "date", "language", "direction", "need"))):
            errors.append("secondary needs named scope/need/authority")
        else:
            localized = secondary.get("identity")
            if (not page_matches(secondary.get("entry"), localized)
                    or localized["default_language"] != authority["language"]
                    or localized["direction"] != authority["direction"]
                    or (authority["language"], authority["direction"]) == (identity["default_language"], identity["direction"])):
                errors.append("secondary artifact missing or inconsistent with authority")
            elif theme_parent is not None and localized["theme"] not in (identity["theme"], theme_parent["theme"]):
                errors.append("secondary theme is outside the approved scope")
    else:
        errors.append("unknown secondary status")
    if local_file(data.get("handbook")):
        try:
            handbook = (sample / data["handbook"]).read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return errors + ["unreadable handbook"]
        for label, key in (("Sample", "sample_revision"), ("Handbook", "handbook_revision")):
            if re.findall(rf"^- {label} revision: (.*)$", handbook, re.M) != [data.get(key)]:
                errors.append(f"{label} revision must match exactly once in the handbook")
    return errors


if __name__ == "__main__":
    findings = validate_metadata(load_json(SAMPLE / "sample.json"))
    if findings:
        raise SystemExit("\n".join(findings))
    print("Authored Material sample metadata valid; approval remains a human evidence decision.")
