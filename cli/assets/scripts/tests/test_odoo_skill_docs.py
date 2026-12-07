"""The skill docs teach Claude to detect Odoo projects and to use the Odoo tools.

SKILL.md (Claude Code only) may name the reference and the two scripts. The shared platform
template (templates/base/skill-content.md) gets the detection line and the stack name only.
Both files live in the source repository, so these tests skip in an install without them.
"""

import re
import unittest
from pathlib import Path

REFERENCE = Path(".claude") / "skills" / "ui-ux-pro-max" / "references" / "odoo-website.md"
SKILL = Path(".claude") / "skills" / "ui-ux-pro-max" / "SKILL.md"
TEMPLATE = Path("src") / "ui-ux-pro-max" / "templates" / "base" / "skill-content.md"


def _repo_root():
    for parent in Path(__file__).resolve().parents:
        if (parent / ".claude").is_dir() and (parent / "src" / "ui-ux-pro-max").is_dir():
            return parent
    return None


def _read(test, relative):
    root = _repo_root()
    if root is None:
        test.skipTest("not the source repository")
    path = root / relative
    test.assertTrue(path.is_file(), f"missing {path}")
    return path.read_text(encoding="utf-8")


class TestOdooSkillDocs(unittest.TestCase):
    def test_skill_md_mentions_odoo_detection_and_tools(self):
        text = _read(self, SKILL)
        for needle in ("__manifest__.py", "--stack odoo", "odoo_theme.py", "odoo_check.py",
                       "references/odoo-website.md"):
            self.assertIn(needle, text)

    def test_skill_md_maps_design_system_to_theme_flags(self):
        text = _read(self, SKILL)
        for needle in ("--colors", "--heading-font", "--body-font", "--shop", "website_example",
                       "theme_", "websocket-client", "rtlcss"):
            self.assertIn(needle, text)

    def test_shared_template_has_no_claude_only_tools(self):
        text = _read(self, TEMPLATE)
        stacks = re.search(r"### Available Stacks\s+(.+)", text).group(1)
        self.assertIn("`odoo`", stacks)
        self.assertIn("__manifest__.py", text)
        for banned in ("odoo_theme.py", "odoo_check.py", "odoo-website.md"):
            self.assertNotIn(banned, text)

    def test_reference_has_base_palette_row_for_every_version(self):
        text = _read(self, REFERENCE)
        rows = [l for l in text.splitlines() if l.startswith("|") and "`base-1`" in l]
        self.assertEqual(len(rows), 1, "one matrix row for the default palette base-1")
        cells = [c.strip() for c in rows[0].strip().strip("|").split("|")]
        self.assertEqual(len(cells), 5)
        expected = {
            "17.0": "#8595A2", "18.0": "#2D3142", "19.0": "#F0CDA8", "20.0": "#F0CDA8",
        }
        for cell, (version, second) in zip(cells[1:], expected.items()):
            self.assertIn("#714B67", cell)
            self.assertIn(second, cell)
            self.assertRegex(cell, rf"https://github\.com/odoo/odoo/blob/{re.escape(version)}/\S+#L\d+")

    def test_skill_md_lists_every_stack_it_counts(self):
        text = _read(self, SKILL)
        listed = re.findall(r"`([a-z0-9-]+)`", re.search(r"\*\*Available stacks:\*\* (.+)", text).group(1))
        template = _read(self, TEMPLATE)
        shared = re.findall(r"`([a-z0-9-]+)`", re.search(r"### Available Stacks\s+(.+)", template).group(1))
        self.assertEqual(sorted(listed), sorted(shared))
        self.assertEqual(len(set(listed)), len(listed))
        self.assertIn(f"{len(listed)} technology stacks", text)

    def test_cache_advice_is_limited_to_directly_linked_files(self):
        # Rule 34 covers a changed image or video; bundled SCSS/JS follow rule 35 instead.
        skill = _read(self, SKILL)
        notes = re.search(r"\*\*Server notes:\*\*(.+)", skill).group(1)
        reference = _read(self, REFERENCE)
        facts = reference[reference.index("### Other facts the generated module depends on"):]
        facts = facts[:facts.index("\n## ")]
        for text in (notes, facts):
            self.assertIn("a changed image or video", text)
            self.assertNotIn("rename a changed file", text)
            self.assertNotIn("give a changed file a new name", text)
            self.assertIn("bundle", text)

    def test_reference_layout_lists_shop_files(self):
        text = _read(self, REFERENCE)
        self.assertIn("views/shop.xml", text)
        self.assertIn("scss/shop.scss", text)

    def test_reference_tools_section_has_real_commands(self):
        text = _read(self, REFERENCE)
        section = text[text.index("## Using the tools together"):]
        self.assertNotIn("still being", section)
        for needle in ("python scripts/odoo_theme.py", "python scripts/odoo_check.py",
                       "--design-system", "--colors", "--heading-font", "--body-font"):
            self.assertIn(needle, section)


if __name__ == "__main__":
    unittest.main()
