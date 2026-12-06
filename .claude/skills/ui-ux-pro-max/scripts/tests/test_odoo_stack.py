#!/usr/bin/env python3
"""Registration and data contract for the odoo stack."""

import csv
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
        self.assertEqual(STACK_OFFICIAL_HOSTS["odoo"], {"www.odoo.com", "github.com"})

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
        import re
        for row in _rows():
            if row["Severity"] not in {"Critical", "High"}:
                continue
            parsed = urlsplit(row["Docs URL"])
            self.assertEqual(parsed.scheme, "https")
            self.assertIn(parsed.hostname, {"www.odoo.com", "github.com"})
            if parsed.hostname == "github.com":
                self.assertRegex(parsed.path, GITHUB_PATH_RE)
                self.assertTrue(re.match(GITHUB_PATH_RE, parsed.path))


if __name__ == "__main__":
    unittest.main()
