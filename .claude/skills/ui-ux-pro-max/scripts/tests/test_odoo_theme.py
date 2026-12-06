#!/usr/bin/env python3
"""Odoo theme generator: the builder profile (Odoo 19.0 and 20.0)."""

import ast
import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import odoo_theme  # noqa: E402
from odoo_rules import PROFILE_BUNDLES, check_module  # noqa: E402
from odoo_theme import CORE_MODULE_NAMES, generate_theme, main  # noqa: E402

BUILDER_VERSIONS = (19, 20)
MODULE = "website_example"
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")


def expected_files(module, odoo):
    files = {
        "__init__.py", "__manifest__.py", "hooks.py", "README.md", "tools/audit.md",
        "views/layout.xml", f"views/snippets/s_{module}_hero.xml", "views/snippets/snippets.xml",
        "static/src/scss/primary_variables.scss", "static/src/scss/tokens.scss",
        "static/src/scss/typography.scss", "static/src/scss/components.scss",
        "static/src/scss/layout.scss",
        f"static/src/snippets/s_{module}_hero/hero.scss",
        f"static/src/snippets/s_{module}_hero/hero.js",
        "static/src/website_builder/hero_option.xml",
        f"static/tests/tours/{module}_editor.js",
        "i18n/ar.po", "i18n/en.po",
        "tests/__init__.py", "tests/test_install.py", "tests/test_guards.py", "tests/test_tour.py",
    }
    if odoo == 19:  # 19.0 declares options as a JS plugin class; 20.0 in XML only
        files.add("static/src/website_builder/hero_option.js")
    return files


def run_cli(argv):
    out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    out.flush()
    return code, out.buffer.getvalue().decode("utf-8"), err.getvalue()


def all_files(root):
    return sorted(p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file())


def read(path):
    return Path(path).read_text(encoding="utf-8")


def po_entries(text):
    """Return [(msgid, msgstr, comments)] of a .po file, header excluded."""
    entries = []
    for block in text.strip().split("\n\n"):
        comments = [ln for ln in block.splitlines() if ln.startswith("#")]
        msgid = re.search(r'^msgid "(.*)"$', block, re.M)
        msgstr = re.search(r'^msgstr "(.*)"$', block, re.M)
        if msgid and msgid.group(1):
            entries.append((msgid.group(1), msgstr.group(1), comments))
    return entries


class Generated:
    """Generate one module into a temporary folder."""

    def __init__(self, odoo, **kwargs):
        self.tmp = tempfile.TemporaryDirectory()
        self.module = generate_theme(MODULE, odoo, kwargs.pop("display_name", "Website Example"),
                                     Path(self.tmp.name), **kwargs)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.tmp.cleanup()


class BuilderProfileTests(unittest.TestCase):
    def test_generates_expected_file_set(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                self.assertEqual(gen.module, Path(gen.tmp.name) / MODULE)
                self.assertEqual(set(all_files(gen.module)), expected_files(MODULE, odoo))
                self.assertEqual(all_files(gen.tmp.name),
                                 sorted(f"{MODULE}/{f}" for f in expected_files(MODULE, odoo)),
                                 "nothing may be left next to the module (temp folders)")

    def test_manifest_is_literal_and_versioned(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["version"], f"{odoo}.0.1.0.0")
                self.assertEqual(manifest["depends"], ["website"])
                self.assertEqual(manifest["license"], "LGPL-3")
                self.assertEqual(manifest["pre_init_hook"], "pre_init_hook")
                self.assertEqual(manifest["post_init_hook"], "post_init_hook")
                self.assertLessEqual(set(manifest["assets"]), set(PROFILE_BUNDLES["builder"].values()))
                self.assertNotIn("website.assets_theme_colors_preview", manifest["assets"])
                self.assertEqual(manifest["assets"]["web._assets_primary_variables"],
                                 [f"{MODULE}/static/src/scss/primary_variables.scss"])
                for rel in manifest["data"]:
                    self.assertTrue((gen.module / rel).is_file(), rel)
                # views load before the template that calls them (snippets.xml calls each snippet)
                self.assertEqual(manifest["data"][-1], "views/snippets/snippets.xml")
                frontend = manifest["assets"]["web.assets_frontend"]
                order = [f"{MODULE}/static/src/scss/{n}.scss"
                         for n in ("tokens", "typography", "components", "layout")]
                self.assertEqual(frontend[:4], order)
                hooks = read(gen.module / "hooks.py")
                self.assertIn("def pre_init_hook(env)", hooks)
                self.assertIn("def post_init_hook(env)", hooks)
                self.assertIn("from . import hooks", read(gen.module / "__init__.py"))
                self.assertIn("from .hooks import", read(gen.module / "__init__.py"))

    def test_xml_files_parse(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                xml_files = [p for p in gen.module.rglob("*.xml")]
                self.assertGreaterEqual(len(xml_files), 4)
                for path in xml_files:
                    ET.parse(path)  # raises on malformed XML

    def test_no_pot_and_identity_ar_po(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                i18n = gen.module / "i18n"
                self.assertEqual(sorted(p.name for p in i18n.iterdir()), ["ar.po", "en.po"])
                ar = po_entries(read(i18n / "ar.po"))
                en = po_entries(read(i18n / "en.po"))
                self.assertTrue(ar)
                for msgid, msgstr, comments in ar:
                    self.assertEqual(msgid, msgstr, "ar.po must be an identity file")
                    self.assertIn(f"#. module: {MODULE}", comments)
                self.assertEqual([e[0] for e in ar], [e[0] for e in en])
                sources = "".join(read(p) for p in gen.module.rglob("*.xml"))
                for msgid, msgstr, _ in en:
                    self.assertRegex(msgid, r"[؀-ۿ]", "msgids are the Arabic source text")
                    self.assertTrue(msgstr and msgstr != msgid, f"en.po lacks a translation of {msgid}")
                    self.assertIn(msgid, sources, "every msgid is a text of the generated templates")

    def test_colors_and_fonts_land_in_primary_variables(self):
        colors = ("#123456", "#abcdef", "#F5F0E6", "#FFFFFF", "#1A1A1A")
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo, colors=colors, heading_font="Noto Kufi Arabic",
                                                    body_font="Cairo") as gen:
                primary = read(gen.module / "static/src/scss/primary_variables.scss")
                for color in colors:
                    self.assertIn(color, primary)
                for name in ("$o-color-palettes", "$o-selected-color-palettes-names",
                             "$o-theme-font-configs", "$o-website-values-palettes"):
                    self.assertIn(name, primary)
                self.assertIn("'Noto Kufi Arabic'", primary)
                self.assertIn("Noto+Kufi+Arabic", primary)
                self.assertIn("'headings-font': 'Noto Kufi Arabic'", primary)
                self.assertIn("'font': 'Cairo'", primary)
                for scss in gen.module.rglob("*.scss"):
                    if scss.name != "primary_variables.scss":
                        self.assertIsNone(HEX_RE.search(read(scss)), f"hex colour in {scss.name}")

    def test_defaults_use_odoo_palette_and_no_font_override(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                primary = read(gen.module / "static/src/scss/primary_variables.scss")
                for color in ("#714B67", "#F0CDA8", "#F6F5F4", "#FFFFFF", "#1B1319"):
                    self.assertIn(color, primary)
                self.assertIn(f"/blob/{odoo}.0/addons/html_editor/static/src/scss/html_editor.variables.scss",
                              primary, "the default palette cites its source")
                self.assertNotIn("$o-theme-font-configs", primary)
                self.assertNotIn("'font':", primary)
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["name"], "Website Example")

    def test_options_differ_per_version_and_toggle_one_class(self):
        cls = f"o_{MODULE}_hero_tinted"
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                option_xml = read(gen.module / "static/src/website_builder/hero_option.xml")
                self.assertEqual(re.findall(r"classAction=\"'([^']+)'\"", option_xml), [cls])
                self.assertNotRegex(option_xml, r"styleAction|attributeAction")
                if odoo == 19:
                    js = read(gen.module / "static/src/website_builder/hero_option.js")
                    self.assertIn("extends BaseOptionComponent", js)
                    self.assertIn("builder_options:", js)
                    self.assertIn('registry.category("website-plugins")', js)
                    self.assertNotIn("website.BuilderOptions", option_xml)
                else:
                    self.assertIn('t-inherit="website.BuilderOptions"', option_xml)
                    self.assertIn("//t[@id='snippet_specific_options']", option_xml)
                    self.assertIn(f'selector=".s_{MODULE}_hero"', option_xml)
                # the effect of the class lives in SCSS
                self.assertIn(f".{cls}", read(gen.module / f"static/src/snippets/s_{MODULE}_hero/hero.scss"))

    def test_interaction_and_tour(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                js = read(gen.module / f"static/src/snippets/s_{MODULE}_hero/hero.js")
                self.assertIn('from "@web/public/interaction"', js)
                self.assertIn('registry.category("public.interactions")', js)
                tour = read(gen.module / f"static/tests/tours/{MODULE}_editor.js")
                self.assertIn(f'"{MODULE}_editor"', tour)
                self.assertIn("registerWebsitePreviewTour", tour)
                launcher = read(gen.module / "tests/test_tour.py")
                self.assertIn(f"'{MODULE}_editor'", launcher)
                self.assertIn("websocket", launcher)

    def test_generated_module_passes_checker(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo, colors=("#111", "#222", "#333", "#444", "#555"),
                                                    heading_font="Tajawal", body_font="Cairo") as gen:
                findings, skipped = check_module(gen.module, odoo)
                self.assertEqual(findings, [])
                self.assertEqual(skipped, [])

    def test_generated_guards_pass_and_catch_violations(self):
        for odoo in BUILDER_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                guards = load_generated_guards(gen.module / "tests/test_guards.py")
                self.assertEqual(guards.find_violations(gen.module), [])
                scss = gen.module / "static/src/scss/layout.scss"
                scss.write_text(read(scss) + "\n.x { margin-left: 1rem; letter-spacing: .1em; outline: none; }\n",
                                encoding="utf-8", newline="\n")
                view = gen.module / f"views/snippets/s_{MODULE}_hero.xml"
                view.write_text(read(view).replace("<img ", '<img width="10" '), encoding="utf-8", newline="\n")
                (gen.module / f"i18n/{MODULE}.pot").write_text("", encoding="utf-8")
                rules = sorted({rule for rule, _ in guards.find_violations(gen.module)})
                self.assertEqual(rules, [1, 2, 3, 4, 7])

    def test_refuses_non_empty_output_dir_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / MODULE
            target.mkdir()
            (target / "keep.txt").write_text("x", encoding="utf-8")
            code, _, err = run_cli([MODULE, "--odoo", "19", "--output-dir", tmp])
            self.assertEqual(code, 2)
            self.assertIn("not empty", err)
            self.assertEqual(all_files(tmp), [f"{MODULE}/keep.txt"])
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), [MODULE])

    def test_existing_empty_folder_is_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / MODULE).mkdir()
            code, _, err = run_cli([MODULE, "--odoo", "20", "--output-dir", tmp])
            self.assertEqual(code, 0, err)
            self.assertIn(f"{MODULE}/__manifest__.py", all_files(tmp))

    def test_rejects_invalid_or_core_module_name(self):
        self.assertIn("website", CORE_MODULE_NAMES)
        for name in ("Bad-Name", "1theme", "website", "ab", "theme_example"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                code, _, err = run_cli([name, "--odoo", "19", "--output-dir", tmp])
                self.assertEqual(code, 2)
                self.assertEqual(all_files(tmp), [])
                self.assertEqual(list(Path(tmp).iterdir()), [])
                if name == "theme_example":
                    self.assertIn("website_example", err)

    def test_rejects_bad_colors_fonts_and_versions(self):
        cases = (
            ["--colors", "#123,#456"],
            ["--colors", "red,#111,#222,#333,#444"],
            ["--heading-font", "Cairo; } body { color: red"],
            ["--body-font", "'Cairo'"],
        )
        for extra in cases:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as tmp:
                code, _, _ = run_cli([MODULE, "--odoo", "19", "--output-dir", tmp, *extra])
                self.assertEqual(code, 2)
                self.assertEqual(list(Path(tmp).iterdir()), [])
        with tempfile.TemporaryDirectory() as tmp:
            code, _, _ = run_cli([MODULE, "--odoo", "16", "--output-dir", tmp])
            self.assertEqual(code, 2)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_failure_while_writing_leaves_nothing(self):
        real_write = odoo_theme._write_file
        calls = []

        def flaky(path, text):
            calls.append(path)
            if len(calls) == 3:
                raise OSError("disk full")
            real_write(path, text)

        for nested in ("", "new/deeper"):  # existing output dir, and folders this run creates
            calls.clear()
            with self.subTest(nested=nested), tempfile.TemporaryDirectory() as tmp, \
                    mock.patch.object(odoo_theme, "_write_file", flaky):
                code, _, err = run_cli([MODULE, "--odoo", "19", "--output-dir", str(Path(tmp, nested))])
                self.assertEqual(code, 2)
                self.assertIn("disk full", err)
                self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_files_are_utf8_with_lf(self):
        with Generated(19) as gen:
            for path in gen.module.rglob("*"):
                if path.is_file():
                    data = path.read_bytes()
                    data.decode("utf-8")
                    self.assertNotIn(b"\r\n", data, path.name)

    def test_generate_arabic_display_name(self):
        name = "ثيم تجريبي"
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "مجلد عميل تجريبي"
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "odoo_theme.py"), MODULE, "--odoo", "19",
                 "--name", name, "--output-dir", str(out_dir)],
                capture_output=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
            self.assertIn(MODULE, proc.stdout.decode("utf-8"))
            module = out_dir / MODULE
            manifest = ast.literal_eval(read(module / "__manifest__.py"))
            self.assertEqual(manifest["name"], name)
            self.assertIn(name, read(module / "README.md"))
            findings, _ = check_module(module, 19)
            self.assertEqual(findings, [])


def load_generated_guards(path):
    """Import a generated tests/test_guards.py with a stand-in for the odoo package."""
    fake_odoo = types.ModuleType("odoo")
    fake_tests = types.ModuleType("odoo.tests")
    fake_common = types.ModuleType("odoo.tests.common")
    fake_common.BaseCase = unittest.TestCase
    fake_common.tagged = lambda *tags: (lambda cls: cls)
    fake_odoo.tests, fake_tests.common = fake_tests, fake_common
    stubs = {"odoo": fake_odoo, "odoo.tests": fake_tests, "odoo.tests.common": fake_common}
    with mock.patch.dict(sys.modules, stubs):
        spec = importlib.util.spec_from_file_location("generated_test_guards", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


if __name__ == "__main__":
    unittest.main()
