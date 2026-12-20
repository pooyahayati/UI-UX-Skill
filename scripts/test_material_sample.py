"""Meaningful phase/asset regressions; hypothetical records are not owner approval."""
from copy import deepcopy
from html.parser import HTMLParser
import tempfile
from evidence_json import load_json
from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit

from validate_material_sample import ROOT, SAMPLE, validate_metadata


class References(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.ids = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.ids += [values["id"]] if "id" in values else []
        self.links += [values[k] for k in ("src", "href") if k in values]


class MaterialSampleTests(unittest.TestCase):
    def setUp(self):
        self.data = load_json(SAMPLE / "sample.json")
        self.sample = SAMPLE
        self.identity = {k: self.data[k] for k in
                         ("sample_revision", "handbook_revision", "default_language", "direction", "theme")}

    def validate(self):
        return validate_metadata(self.data, self.sample)

    def stage_hypothetical(self):
        # Scoped to this test. Never add mock future artifacts to the authored example.
        if self.sample != SAMPLE:
            return
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.sample = Path(temporary.name)
        for key in ("handbook", "brief", "foundations"):
            source = SAMPLE / self.data[key]
            self.data[key] = source.name
            (self.sample / source.name).write_bytes(source.read_bytes())
        self.data["secondary"]["source"] = self.data["brief"]
        self.write_page("index.html", self.identity)

    def write_page(self, name, identity):
        self.assertNotEqual(self.sample, SAMPLE)
        markup = ('<html lang="{default_language}" dir="{direction}" data-theme="{theme}" '
                  'data-sample-revision="{sample_revision}" data-handbook-revision="{handbook_revision}">'
                  '<body>Hypothetical test</body></html>').format(**identity)
        (self.sample / name).write_text(markup, encoding="utf-8")

    def add_secondary(self, parent):
        self.stage_hypothetical()
        identity = dict(self.identity, default_language="en", direction="ltr", sample_revision="locale-r1")
        self.write_page("secondary.html", identity)
        self.data["secondary"] = {"status": "proposed", "entry": "secondary.html", "parent": deepcopy(parent),
            "identity": identity, "authorization": {"actor": "Test", "source": "Test", "scope": "Test",
                "date": "unknown", "language": "en", "direction": "ltr", "need": "Synthetic bilingual product"}}

    def test_actual_primary_has_no_fabricated_approval_or_future_artifacts(self):
        self.assertEqual(self.validate(), [])
        self.assertIsNone(self.data["approval"])
        self.assertIsNone(self.data["last_approved_baseline"])
        self.assertEqual(self.data["secondary"]["status"], "not-applicable")
        self.assertEqual({p.name for p in SAMPLE.glob("*.html")}, {"index.html"})
        self.assertFalse(self.data["admin"] or self.data["backend"])

    def hypothetical_approval(self, identity):
        return {"actor": "Synthetic test actor", "source": "Test only", "date": "unknown",
                "scope": "Test fixture, not real consent", "identity": deepcopy(identity)}

    def proposed_dark(self):
        self.stage_hypothetical()
        self.data["approval"] = self.hypothetical_approval(self.identity)
        self.data["dark"] = {"status": "proposed", "parent": deepcopy(self.identity),
                             "entry": "dark.html", "approval": None,
                             "identity": dict(self.identity, theme="dark", sample_revision="dark-test-r1")}
        self.write_page("dark.html", self.data["dark"]["identity"])

    def test_dark_without_primary_or_with_stale_parent_is_rejected(self):
        self.data["dark"]["entry"] = "index.html"
        self.assertTrue(self.validate())
        self.proposed_dark()
        self.assertEqual(self.validate(), [])
        self.data["approval"] = None
        self.assertTrue(self.validate())
        self.proposed_dark()
        self.data["dark"]["parent"]["sample_revision"] = "older-r0"
        self.assertTrue(self.validate())

    def test_style_selection_boolean_and_incomplete_source_cannot_approve(self):
        self.stage_hypothetical()
        for value in (True, "selected", {"identity": self.identity},
                      dict(self.hypothetical_approval(self.identity), source="")):
            with self.subTest(value=value):
                self.data["approval"] = value
                self.assertTrue(self.validate())

    def test_secondary_requires_dark_and_named_need_authority(self):
        self.proposed_dark()
        self.add_secondary(self.data["dark"]["identity"])
        self.assertTrue(self.validate())
        self.data["dark"]["status"] = "approved"
        self.data["dark"]["approval"] = self.hypothetical_approval(self.data["dark"]["identity"])
        self.assertEqual(self.validate(), [])
        self.data["secondary"]["authorization"] = None
        self.assertTrue(self.validate())

    def test_revision_artifact_and_derived_identity_drift_is_rejected(self):
        self.data["handbook_revision"] = "h2"
        self.assertTrue(self.validate())
        self.setUp(); self.proposed_dark()
        self.data["dark"]["identity"]["default_language"] = "en"
        self.assertTrue(self.validate())
        self.setUp(); self.data["entry"] = "../../../../missing.html"
        self.assertTrue(self.validate())

    def light_only_secondary(self):
        self.stage_hypothetical()
        self.data["approval"] = self.hypothetical_approval(self.identity)
        self.data["dark"] = {"status": "not-applicable", "parent": deepcopy(self.identity),
            "applicability": {"requirement": "not-required", "product_source": self.data["brief"],
                "reason": "Synthetic light-only host scope for this test, not a product decision",
                "decision": self.hypothetical_approval(self.identity)}}
        self.add_secondary(self.identity)

    def test_evidenced_light_only_secondary_and_missing_decisions(self):
        self.light_only_secondary(); self.assertEqual(self.validate(), [])
        original = deepcopy(self.data)
        for key in ("requirement", "product_source", "reason", "decision"):
            self.data = deepcopy(original); self.data["dark"]["applicability"].pop(key)
            self.assertTrue(self.validate(), key)
        for value in ("required", "pending", "rejected", "unavailable", "untested", "unresolved"):
            self.data = deepcopy(original); self.data["dark"]["applicability"]["requirement"] = value
            self.assertTrue(self.validate(), value)
        self.data = deepcopy(original); self.data["approval"] = None
        self.assertTrue(self.validate())
        self.data = deepcopy(original); self.data["dark"]["parent"]["sample_revision"] = "stale"
        self.assertTrue(self.validate())
        self.data = deepcopy(original); self.data["secondary"]["authorization"] = None
        self.assertTrue(self.validate())
        self.data = deepcopy(original); self.data["dark"]["approval"] = self.hypothetical_approval(self.identity)
        self.assertTrue(self.validate(), "Exclusion must not fabricate dark approval")

    def test_primary_dark_is_reused_without_derived_duplicate(self):
        self.data["theme"] = "dark"; self.identity["theme"] = "dark"
        self.stage_hypothetical()
        self.data["approval"] = self.hypothetical_approval(self.identity)
        self.data["dark"] = {"status": "covered-by-primary", "parent": deepcopy(self.identity)}
        self.add_secondary(self.identity)
        self.assertEqual(self.validate(), [])
        self.data["approval"] = None; self.assertTrue(self.validate())

    def test_localization_needs_an_approved_theme_even_when_html_matches(self):
        self.light_only_secondary()
        self.assertEqual(self.validate(), [])
        localized = self.data["secondary"]["identity"]
        localized["theme"] = "dark"
        self.write_page("secondary.html", localized)
        self.assertIn("secondary theme is outside the approved scope", self.validate())
        self.proposed_dark()
        self.data["dark"]["status"] = "approved"
        self.data["dark"]["approval"] = self.hypothetical_approval(self.data["dark"]["identity"])
        self.data["secondary"]["parent"] = deepcopy(self.data["dark"]["identity"])
        self.assertEqual(self.validate(), [])

    def test_primary_dark_does_not_authorize_an_unseen_light_translation(self):
        self.identity["theme"] = self.data["theme"] = "dark"
        self.stage_hypothetical()
        self.data["approval"] = self.hypothetical_approval(self.identity)
        self.data["dark"] = {"status":"covered-by-primary", "parent":deepcopy(self.identity)}
        self.add_secondary(self.identity)
        self.data["secondary"]["identity"]["theme"] = "light"
        self.write_page("secondary.html", self.data["secondary"]["identity"])
        self.assertIn("secondary theme is outside the approved scope", self.validate())

    def test_excluded_or_proposed_secondary_cannot_claim_approval(self):
        for status in ("not-applicable", "proposed"):
            if status == "proposed":
                self.light_only_secondary()
            for value in (self.hypothetical_approval(self.identity), True, False, {}):
                with self.subTest(status=status, value=value):
                    self.data["secondary"]["approval"] = value
                    self.assertIn("secondary status cannot carry approval", self.validate())

    def test_native_assets_foundation_consumption_and_ids_resolve(self):
        parser = References(); parser.feed((SAMPLE / self.data["entry"]).read_text(encoding="utf-8"))
        self.assertEqual(len(parser.ids), len(set(parser.ids)))
        for raw in parser.links:
            parsed = urlsplit(raw)
            self.assertFalse(parsed.scheme or parsed.netloc)
            if not parsed.path:
                self.assertIn(parsed.fragment, parser.ids)
            else:
                self.assertTrue((SAMPLE / parsed.path).resolve().is_relative_to(ROOT / "evals"))
                self.assertTrue((SAMPLE / parsed.path).is_file())
        for raw in re.findall(r'url\("([^"]+)"\)', (SAMPLE / "styles.css").read_text(encoding="utf-8")):
            self.assertTrue((SAMPLE / raw).is_file())
        self.assertIn(self.data["foundations"], parser.links)
        css = (SAMPLE / "styles.css").read_text(encoding="utf-8")
        defined = set(re.findall(r'(--[\w-]+)\s*:', (SAMPLE / self.data["foundations"]).read_text(encoding="utf-8")))
        self.assertTrue(set(re.findall(r'var\((--[\w-]+)\)', css)).issubset(defined))

    def test_authored_identity_approval_and_revision_mutations(self):
        for key, value in (("entry", "styles.css"), ("entry", "../ham-amooz/index.html"),
                           ("entry", "https://invalid.test"), ("entry", "\x00"),
                           ("direction", "ltr"), ("default_language", "en"), ("theme", "dark"),
                           ("sample_revision", "primary"), ("handbook_revision", "h"),
                           ("rollout_authority", True), ("phase", "approved"),
                           ("approval", self.hypothetical_approval(self.identity))):
            with self.subTest(key=key):
                self.assertTrue(validate_metadata({**self.data, key: value}))

    def test_page_and_handbook_drift_even_with_matching_metadata(self):
        self.stage_hypothetical()
        self.assertEqual(self.validate(), [])
        html = self.sample / self.data["entry"]
        original = html.read_text(encoding="utf-8")
        for old, new in [('dir="rtl"', 'dir="ltr"'), ('lang="fa"', 'lang="en"'),
                         ('lang="fa"', 'lang="fa" lang="en"'), ('data-theme="light"', ''),
                         ('primary-r1', 'primary-r10'), ('<body>', '')]:
            html.write_text(original.replace(old, new), encoding="utf-8")
            self.assertTrue(self.validate(), old)
        html.write_text(original, encoding="utf-8")
        handbook = self.sample / self.data["handbook"]
        original = handbook.read_text(encoding="utf-8")
        for text in [original.replace("primary-r1", "primary-r10"), original.replace("revision: h1", "revision: h10"),
                     original + "\n- Handbook revision: h1\n"]:
            handbook.write_text(text, encoding="utf-8")
            self.assertTrue(self.validate())

    def test_authority_types_and_derived_artifacts(self):
        self.light_only_secondary()
        self.assertEqual(self.validate(), [])
        for key in self.data["secondary"]["authorization"]:
            for value in ("   ", True, 1, [], None):
                broken = deepcopy(self.data)
                broken["secondary"]["authorization"][key] = value
                self.assertTrue(validate_metadata(broken, self.sample), key)
        for key, value in (("entry", "index.html"), ("entry", "BRIEF.md"), ("identity", None)):
            broken = deepcopy(self.data)
            broken["secondary"][key] = value
            self.assertTrue(validate_metadata(broken, self.sample), key)

    def test_blank_dark_revision_rejected_even_with_matching_approval(self):
        self.proposed_dark()
        self.data["dark"]["status"] = "approved"
        self.data["dark"]["approval"] = self.hypothetical_approval(self.data["dark"]["identity"])
        self.assertEqual(self.validate(), [])
        self.data["dark"]["identity"]["sample_revision"] = "  "
        self.data["dark"]["approval"] = self.hypothetical_approval(self.data["dark"]["identity"])
        self.assertTrue(self.validate())


if __name__ == "__main__":
    unittest.main()
