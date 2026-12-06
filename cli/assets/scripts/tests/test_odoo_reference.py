"""Contract of the hand-written Odoo reference (references/odoo-website.md of the Claude Code skill).

Later work copies bundle names, template ids, JS module paths and SCSS variable names from the
reference's `## Version matrix` table, so every version cell must prove itself with a link to a
file on that version's branch of github.com/odoo/odoo, or say "not verified".

The reference is Claude-only and is not mirrored with the scripts, so this test locates it from
the repository root: the first ancestor that holds a `.claude` folder. It is required in the
source repository (the one holding `src/ui-ux-pro-max`) and skipped elsewhere (mirrored copies of
this file in an install that has no reference).

The leak check reads a denylist of client names kept outside the repository; its path comes from
the UIPRO_ODOO_DENYLIST environment variable, and the check is skipped when it is unset.
"""

import os
import re
import unittest
from pathlib import Path

VERSIONS = ("17.0", "18.0", "19.0", "20.0")
REFERENCE = Path(".claude") / "skills" / "ui-ux-pro-max" / "references" / "odoo-website.md"
BLOB_LINK = re.compile(r"https://github\.com/odoo/odoo/blob/([0-9]+\.0)/[^\s)]+")


def _repo_root():
    for parent in Path(__file__).resolve().parents:
        if (parent / ".claude").is_dir():
            return parent
    return None


def _reference_text(test):
    root = _repo_root()
    path = root / REFERENCE if root else None
    if path is None or not path.is_file():
        if root is not None and (root / "src" / "ui-ux-pro-max").is_dir():
            test.fail(f"missing Odoo reference: {path}")
        test.skipTest("no Odoo reference in this install")
    return path.read_text(encoding="utf-8")


def _split_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _matrix_rows(text):
    """Rows (lists of cells) of the first table under `## Version matrix`."""
    match = re.search(r"^## Version matrix[ \t]*$", text, re.MULTILINE)
    if not match:
        return []
    section = text[match.end():]
    end = re.search(r"^## ", section, re.MULTILINE)
    section = section[: end.start()] if end else section
    rows = []
    for line in section.splitlines():
        if line.lstrip().startswith("|"):
            rows.append(_split_row(line))
        elif rows:
            break
    return rows


class TestOdooReference(unittest.TestCase):
    def test_reference_matrix_has_links_for_every_version(self):
        rows = _matrix_rows(_reference_text(self))
        self.assertGreater(len(rows), 2, "no `## Version matrix` table with data rows")
        header, body = rows[0], [r for r in rows[1:] if not all(set(c) <= set(":- ") for c in r)]
        for version in VERSIONS:
            self.assertIn(version, header, f"{version} missing from the matrix header")
        table = "\n".join("|".join(r) for r in body)
        linked = {m.group(1) for m in BLOB_LINK.finditer(table)}
        for version in VERSIONS:
            self.assertIn(version, linked, f"no github.com/odoo/odoo/blob/{version}/ link in the matrix")

    def test_every_version_cell_is_proven_on_its_own_branch(self):
        rows = _matrix_rows(_reference_text(self))
        self.assertGreater(len(rows), 2, "no `## Version matrix` table with data rows")
        header = rows[0]
        columns = {version: header.index(version) for version in VERSIONS if version in header}
        self.assertEqual(set(columns), set(VERSIONS))
        for row in rows[1:]:
            if all(set(c) <= set(":- ") for c in row):
                continue
            self.assertEqual(len(row), len(header), f"row has {len(row)} cells, header {len(header)}: {row[0]}")
            for version, index in columns.items():
                cell = row[index]
                branches = {m.group(1) for m in BLOB_LINK.finditer(cell)}
                with self.subTest(row=row[0], version=version):
                    if "not verified" in cell.lower():
                        continue
                    self.assertIn(version, branches, f"cell has no link to the {version} branch: {cell!r}")
                    self.assertEqual(branches, {version}, f"cell links another branch: {cell!r}")

    def test_reference_has_no_denylisted_terms(self):
        denylist = os.environ.get("UIPRO_ODOO_DENYLIST")
        if not denylist or not Path(denylist).is_file():
            self.skipTest("UIPRO_ODOO_DENYLIST is not set to a file")
        text = _reference_text(self)
        terms = [t.strip() for t in Path(denylist).read_text(encoding="utf-8").splitlines() if t.strip()]
        found = [
            term for term in terms
            if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE)
        ]
        self.assertEqual(found, [], "client terms found in the Odoo reference")


if __name__ == "__main__":
    unittest.main()
