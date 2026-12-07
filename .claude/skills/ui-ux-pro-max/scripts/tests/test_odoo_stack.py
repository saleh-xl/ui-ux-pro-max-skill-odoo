#!/usr/bin/env python3
"""Registration and data contract for the odoo stack."""

import csv
import os
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from core import (DATA_DIR, STACK_CONFIG, STACK_CURRENT_APPLICABILITY,  # noqa: E402
                  STACK_CURRENT_VERSIONS, _STACK_QUERY_NAMES, search_stack)
from validate_data import (ODOO_APPLIES_TO_RE, STACK_OFFICIAL_HOSTS,  # noqa: E402
                           _check_stack_freshness_contract)

GITHUB_PATH_RE = r"^/odoo/odoo/blob/(1[7-9]|20)\.0/"

# Every category of the spec's component 1 table must hold at least one rule.
SPEC_CATEGORIES = {
    "Module Structure", "Assets", "Snippets", "Editor Options", "Interactions", "RTL & Arabic",
    "Pages & Homepage", "Deploy & Cache", "Forms", "Testing", "Performance & A11y",
}

# Rule numbers the checker (odoo_check.py) cites. Each must keep its topic: every listed
# phrase must appear in the row's Guideline (case-insensitive).
CHECKER_RULES = {
    "1": ("letter-spacing", "arabic"),
    "2": ("width", "height", "img"),
    "3": ("logical",),
    "4": ("outline: none",),
    "5": ("bundle", "version"),
    "6": ("manifest", "version"),
    "7": (".pot", "arabic"),
    "8": ("publicWidget", "Interaction", "version"),
    "9": ("class", "data-*"),
}

OBSERVED_PHRASE = "Observed on Odoo 19.0 projects, not traced to Odoo source."
VERSION_IN_URL_RE = re.compile(r"/(1[7-9]|20)\.0/")


def _newest_version(applies_to):
    """`odoo 18.0-20.0` -> 20, `odoo 19.0+` -> 20, `odoo 17.0` -> 17."""
    numbers = [int(n) for n in re.findall(r"(1[7-9]|20)\.0", applies_to)]
    return 20 if applies_to.endswith("+") else max(numbers)


def _reference_text_or_none():
    """The Claude-only reference, or None in an install that does not ship it."""
    for parent in Path(__file__).resolve().parents:
        path = parent / ".claude" / "skills" / "ui-ux-pro-max" / "references" / "odoo-website.md"
        if path.is_file():
            return path.read_text(encoding="utf-8")
        if (parent / ".claude").is_dir():
            return None
    return None


def _rows():
    path = DATA_DIR / STACK_CONFIG["odoo"]["file"]
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class TestOdooStack(unittest.TestCase):
    def test_odoo_registered(self):
        self.assertEqual(STACK_CONFIG["odoo"], {"file": "stacks/odoo.csv"})
        self.assertEqual(STACK_CURRENT_VERSIONS["odoo"], (20,))
        self.assertEqual(STACK_CURRENT_APPLICABILITY["odoo"], "odoo")
        self.assertEqual(_STACK_QUERY_NAMES["odoo"], r"odoo")
        self.assertEqual(STACK_OFFICIAL_HOSTS["odoo"], {"www.odoo.com", "github.com", "www.w3.org", "developer.mozilla.org"})

    def test_odoo_search_returns_rows(self):
        result = search_stack("snippet image width height editor", "odoo")
        self.assertGreaterEqual(len(result["results"]), 1)
        self.assertTrue(any("width" in r["Guideline"].lower() for r in result["results"]))

    def test_seed_rows_fixed_numbers(self):
        rows = {row["No"]: row for row in _rows()}
        self.assertEqual(rows["1"]["Category"], "RTL & Arabic")
        self.assertIn("letter-spacing", rows["1"]["Guideline"])
        self.assertEqual(rows["2"]["Category"], "Editor Options")
        self.assertIn("width", rows["2"]["Guideline"])
        self.assertEqual(rows["3"]["Category"], "RTL & Arabic")

    def test_odoo_applies_to_format(self):
        for row in _rows():
            self.assertRegex(row["Applies To"], ODOO_APPLIES_TO_RE.pattern)
        for good in ("odoo 17.0", "odoo 18.0-20.0", "odoo 19.0+"):
            self.assertTrue(ODOO_APPLIES_TO_RE.match(good), good)
        for bad in ("odoo 16.0", "odoo 19", "odoo 21.0", "odoo 19.0-", "react 19.2.x"):
            self.assertFalse(ODOO_APPLIES_TO_RE.match(bad), bad)
            rows = [dict(_rows()[0], **{"Applies To": bad})]
            problems = []
            _check_stack_freshness_contract("odoo", rows, problems)
            self.assertTrue(problems, bad)
        problems = []
        _check_stack_freshness_contract("odoo", _rows(), problems)
        self.assertEqual(problems, [])

    def test_odoo_high_rows_have_official_links(self):
        for row in _rows():
            if row["Severity"] not in {"Critical", "High"}:
                continue
            parsed = urlsplit(row["Docs URL"])
            self.assertEqual(parsed.scheme, "https")
            self.assertIn(parsed.hostname, {"www.odoo.com", "github.com", "www.w3.org", "developer.mozilla.org"})
            if parsed.hostname == "github.com":
                self.assertRegex(parsed.path, GITHUB_PATH_RE)

    def test_odoo_rule_set_size_and_numbering(self):
        numbers = [row["No"] for row in _rows()]
        self.assertEqual(numbers, [str(n) for n in range(1, len(numbers) + 1)])
        self.assertGreaterEqual(len(numbers), 35)
        self.assertLessEqual(len(numbers), 50)

    def test_odoo_rule_categories_covered(self):
        categories = {row["Category"] for row in _rows()}
        self.assertEqual(SPEC_CATEGORIES - categories, set(), "spec categories without a rule")
        self.assertEqual(categories - SPEC_CATEGORIES, set(), "categories outside the spec")

    def test_odoo_checker_rule_numbers_exist(self):
        rows = {row["No"]: row for row in _rows()}
        for number, phrases in CHECKER_RULES.items():
            with self.subTest(rule=number):
                self.assertIn(number, rows)
                guideline = rows[number]["Guideline"].casefold()
                for phrase in phrases:
                    self.assertIn(phrase.casefold(), guideline)

    def test_odoo_version_links_point_at_newest_version_in_range(self):
        for row in _rows():
            parsed = urlsplit(row["Docs URL"])
            if parsed.hostname not in {"github.com", "www.odoo.com"}:
                continue
            with self.subTest(rule=row["No"]):
                match = VERSION_IN_URL_RE.search(parsed.path)
                self.assertIsNotNone(match, row["Docs URL"])
                self.assertEqual(int(match.group(1)), _newest_version(row["Applies To"]))

    def test_odoo_version_links_are_proven_in_reference(self):
        text = _reference_text_or_none()
        if text is None:
            self.skipTest("no Odoo reference in this install")
        for row in _rows():
            if urlsplit(row["Docs URL"]).hostname in {"github.com", "www.odoo.com"}:
                with self.subTest(rule=row["No"]):
                    self.assertIn(row["Docs URL"], text)

    def test_odoo_observed_rows_are_marked_and_limited(self):
        for row in _rows():
            observed = "observed on odoo" in row["Description"].casefold()
            with self.subTest(rule=row["No"]):
                if observed:
                    self.assertIn(OBSERVED_PHRASE, row["Description"])
                    self.assertIn(row["Severity"], {"Medium", "Low"})
                    self.assertEqual(row["Applies To"], "odoo 19.0")

    def test_odoo_examples_use_fictional_names(self):
        # Example module is website_example: Odoo's theming guide prefixes custom theme modules
        # with website_, and website treats theme_* modules as theme templates.
        for row in _rows():
            code = row["Code Good"] + " " + row["Code Bad"]
            with self.subTest(rule=row["No"]):
                for module in re.findall(r"/(\w+)/static/", code):
                    self.assertEqual(module, "website_example")
                for module in re.findall(r"['\"/](\w+)\.s_example\b", code):
                    self.assertEqual(module, "website_example")
                self.assertNotRegex(" ".join(row.values()), r"\btheme_[a-z]\w*")

    def test_odoo_design_convention_rule_is_labelled(self):
        row = {r["No"]: r for r in _rows()}["9"]
        self.assertIn("design convention", row["Description"])
        self.assertIn("not something Odoo enforces", row["Description"])
        self.assertEqual(row["Severity"], "Medium")

    def test_odoo_img_size_rule_covers_every_version_the_checker_flags(self):
        # The checker and the generated guards flag <img width/height> on every version; the
        # editor's image Size option writes an inline width on 17.0-20.0 (final review).
        import tempfile
        from odoo_rules import SUPPORTED_VERSIONS, check_module
        row = {r["No"]: r for r in _rows()}["2"]
        numbers = [int(n) for n in re.findall(r"(1[7-9]|20)\.0", row["Applies To"])]
        low, high = numbers[0], _newest_version(row["Applies To"])
        self.assertNotIn("observed on odoo", row["Description"].casefold())
        view = '<odoo><template id="t"><img src="/a.png" width="4" alt=""/></template></odoo>'
        for version in SUPPORTED_VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as tmp:
                module = Path(tmp) / "website_example"
                (module / "views").mkdir(parents=True)
                (module / "__manifest__.py").write_text(repr({"version": f"{version}.0.1.0.0"}), encoding="utf-8")
                (module / "views" / "a.xml").write_text(view, encoding="utf-8")
                flagged = 2 in {f.rule for f in check_module(module, version)[0]}
                self.assertEqual(flagged, low <= version <= high)

    def test_odoo_tour_rule_matches_the_generated_skip(self):
        # Rule 42 and the reference describe what the generated tests/test_tour.py does: it skips
        # with a reason when websocket-client is missing (controller ruling, final review).
        row = {r["No"]: r for r in _rows()}["42"]
        text = " ".join(row.values())
        self.assertNotIn("fail", row["Guideline"].casefold())
        self.assertNotIn("assertIsNotNone", text)
        for needle in ("skips with a clear reason", "skipped count", "install websocket-client",
                       "test host"):
            self.assertIn(needle, text)
        reference = _reference_text_or_none()
        if reference is None:
            self.skipTest("no Odoo reference in this install")
        bullet = reference[reference.index("- **Tours need Chrome and `websocket-client`.**"):]
        bullet = bullet[:bullet.index("\n- ", 2)]
        self.assertNotIn("fail or warn", bullet)
        for needle in ("skips with a clear reason", "skipped count", "install `websocket-client`",
                       "test host"):
            self.assertIn(needle, bullet)

    def test_odoo_rows_have_no_denylisted_terms(self):
        denylist = os.environ.get("UIPRO_ODOO_DENYLIST")
        if not denylist or not Path(denylist).is_file():
            self.skipTest("UIPRO_ODOO_DENYLIST is not set to a file")
        terms = [t.strip() for t in Path(denylist).read_text(encoding="utf-8").splitlines() if t.strip()]
        text = "\n".join(" ".join(row.values()) for row in _rows())
        found = [
            term for term in terms
            if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE)
        ]
        self.assertEqual(found, [], "client terms found in the odoo stack rows")


if __name__ == "__main__":
    unittest.main()
