#!/usr/bin/env python3
"""Odoo theme generator: the legacy profile (Odoo 17.0, 18.0) and the builder profile (19.0, 20.0)."""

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
from odoo_rules import PROFILE_BUNDLES, check_module, profile_for  # noqa: E402
from odoo_templates import DEFAULT_COLORS  # noqa: E402
from odoo_theme import CORE_MODULE_NAMES, generate_theme, main  # noqa: E402

VERSIONS = (17, 18, 19, 20)
LEGACY_VERSIONS = (17, 18)
BUILDER_VERSIONS = (19, 20)
MODULE = "website_example"
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
ODOO_MODULE_HEADER = "/** @odoo-module **/"

# Odoo's default palette 'base-1' on each branch, read from the source (colour 1 is
# $o-enterprise-color = #714B67 in web/static/src/scss/primary_variables.scss).
EXPECTED_DEFAULT_COLORS = {
    17: ("#714B67", "#8595A2", "#F3F2F2", "#FFFFFF", "#111827"),
    18: ("#714B67", "#2D3142", "#F3F2F2", "#FFFFFF", "#111827"),
    19: ("#714B67", "#F0CDA8", "#F6F5F4", "#FFFFFF", "#1B1319"),
    20: ("#714B67", "#F0CDA8", "#F6F5F4", "#FFFFFF", "#1B1319"),
}
PALETTE_SOURCE = {
    17: "addons/web_editor/static/src/scss/web_editor.variables.scss",
    18: "addons/web_editor/static/src/scss/web_editor.variables.scss",
    19: "addons/html_editor/static/src/scss/html_editor.variables.scss",
    20: "addons/html_editor/static/src/scss/html_editor.variables.scss",
}
BUILDER_ONLY_BUNDLES = ("website.website_builder_assets", "website.assets_inside_builder_iframe",
                        "website.assets_theme_colors_preview")

SHOP_FILES = {"views/shop.xml", "static/src/scss/shop.scss"}
# The product card root of website_sale.products_item on each branch, read from the source: a
# <form> with a static class on 17.0/18.0, a <form> (19.0) or <article> (20.0) with t-attf-class.
SHOP_CARD_XPATH = {
    17: ("//form[hasclass('oe_product_cart')]", "class"),
    18: ("//form[hasclass('oe_product_cart')]", "class"),
    19: ("//form[contains(@t-attf-class, 'oe_product_cart')]", "t-attf-class"),
    20: ("//article[contains(@t-attf-class, 'oe_product_cart')]", "t-attf-class"),
}
# Files that define website_sale.products_item and website_sale.products on each branch.
SHOP_SOURCES = {
    17: ("addons/website_sale/views/templates.xml",),
    18: ("addons/website_sale/views/templates.xml",),
    19: ("addons/website_sale/views/product_tile_templates.xml", "addons/website_sale/views/templates.xml"),
    20: ("addons/website_sale/templates/product_tile_templates.xml",
         "addons/website_sale/templates/shop_page_templates.xml"),
}
BLOB_LINK = re.compile(r"https://github\.com/odoo/odoo/blob/([0-9]+)\.0/")


def expected_files(module, odoo):
    s = f"s_{module}_hero"
    files = {
        "__init__.py", "__manifest__.py", "hooks.py", "README.md", "tools/audit.md",
        "views/layout.xml", f"views/snippets/{s}.xml", "views/snippets/snippets.xml",
        "static/src/scss/primary_variables.scss", "static/src/scss/tokens.scss",
        "static/src/scss/typography.scss", "static/src/scss/components.scss",
        "static/src/scss/layout.scss",
        f"static/src/snippets/{s}/hero.scss",
        f"static/src/snippets/{s}/hero.js",
        f"static/tests/tours/{module}_editor.js",
        "i18n/ar.po", "i18n/en.po",
        "tests/__init__.py", "tests/test_install.py", "tests/test_guards.py", "tests/test_tour.py",
    }
    if odoo in BUILDER_VERSIONS:
        files.add("static/src/website_builder/hero_option.xml")
        if odoo == 19:  # 19.0 declares options as a JS plugin class; 20.0 in XML only
            files.add("static/src/website_builder/hero_option.js")
    else:  # 17.0/18.0: XML option in website.snippet_options + option class in the editor bundle
        files.add(f"views/snippets/{s}_options.xml")
        files.add("static/src/editor/hero_option.js")
        if odoo == 17:  # 17.0 shows each block with its t-thumbnail image
            files.add(f"static/src/img/snippets_thumbs/{s}.svg")
    return files


def option_xml_path(odoo):
    if odoo in BUILDER_VERSIONS:
        return "static/src/website_builder/hero_option.xml"
    return f"views/snippets/s_{MODULE}_hero_options.xml"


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


def write(path, text):
    Path(path).write_text(text, encoding="utf-8", newline="\n")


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


class GeneratorTests(unittest.TestCase):
    def test_generates_expected_file_set(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                self.assertEqual(gen.module, Path(gen.tmp.name) / MODULE)
                self.assertEqual(set(all_files(gen.module)), expected_files(MODULE, odoo))
                self.assertEqual(all_files(gen.tmp.name),
                                 sorted(f"{MODULE}/{f}" for f in expected_files(MODULE, odoo)),
                                 "nothing may be left next to the module (temp folders)")

    def test_manifest_is_literal_and_versioned(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                profile = profile_for(odoo)
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["version"], f"{odoo}.0.1.0.0")
                self.assertEqual(manifest["depends"], ["website"])
                self.assertEqual(manifest["license"], "LGPL-3")
                # Odoo 19 trial: no author logs "Missing `author` key" on 19.0/20.0 and credits
                # Odoo S.A. on 17.0/18.0; each version's manifest links the proof.
                self.assertTrue(manifest["author"].strip())
                self.assertIn(f"/blob/{odoo}.0/odoo/modules/module.py#L", read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["pre_init_hook"], "pre_init_hook")
                self.assertEqual(manifest["post_init_hook"], "post_init_hook")
                self.assertLessEqual(set(manifest["assets"]), set(PROFILE_BUNDLES[profile].values()))
                self.assertIn(PROFILE_BUNDLES[profile]["editor"], manifest["assets"])
                self.assertNotIn("website.assets_theme_colors_preview", manifest["assets"])
                self.assertEqual(manifest["assets"]["web._assets_primary_variables"],
                                 [f"{MODULE}/static/src/scss/primary_variables.scss"])
                for rel in manifest["data"]:
                    self.assertTrue((gen.module / rel).is_file(), rel)
                # views load before the template that calls them (snippets.xml calls each snippet)
                self.assertEqual(manifest["data"][-1], "views/snippets/snippets.xml")
                self.assertEqual(sorted(manifest["data"]),
                                 sorted(f for f in expected_files(MODULE, odoo)
                                        if f.startswith("views/")))
                frontend = manifest["assets"]["web.assets_frontend"]
                order = [f"{MODULE}/static/src/scss/{n}.scss"
                         for n in ("tokens", "typography", "components", "layout")]
                self.assertEqual(frontend[:4], order)
                hooks = read(gen.module / "hooks.py")
                self.assertIn("def pre_init_hook(env)", hooks)
                self.assertIn("def post_init_hook(env)", hooks)
                # 17.0 has no res.lang._activate_and_install_lang (added in 18.0)
                self.assertEqual("._activate_and_install_lang(" in hooks, odoo >= 18)
                if odoo == 17:
                    self.assertIn("toggle_active()", hooks)
                self.assertIn("from . import hooks", read(gen.module / "__init__.py"))
                self.assertIn("from .hooks import", read(gen.module / "__init__.py"))

    def test_xml_files_parse(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                xml_files = [p for p in gen.module.rglob("*.xml")]
                self.assertGreaterEqual(len(xml_files), 4)
                for path in [*xml_files, *gen.module.rglob("*.svg")]:
                    ET.parse(path)  # raises on malformed XML

    def test_no_pot_and_identity_ar_po(self):
        for odoo in VERSIONS:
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

    def test_po_occurrences_point_at_generated_files(self):
        # Legacy options are view terms of the options view; builder options are code terms.
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                template_ids = set()
                for path in (gen.module / "views").rglob("*.xml"):
                    template_ids |= {f"{MODULE}.{t.get('id')}" for t in ET.parse(path).iter("template")}
                for lang in ("ar", "en"):
                    text = read(gen.module / f"i18n/{lang}.po")
                    occurrences = re.findall(r"^#: (\S+)$", text, re.M)
                    self.assertTrue(occurrences)
                    for occ in occurrences:
                        if occ.startswith("code:"):
                            rel = occ[len(f"code:addons/{MODULE}/"):-len(":0")]
                            self.assertTrue((gen.module / rel).is_file(), occ)
                        else:
                            xmlid = occ.split("arch_db:", 1)[1]
                            self.assertIn(xmlid, template_ids, occ)
                    has_code_terms = "#. odoo-javascript" in text
                    self.assertEqual(has_code_terms, odoo in BUILDER_VERSIONS)

    def test_colors_and_fonts_land_in_primary_variables(self):
        colors = ("#123456", "#abcdef", "#F5F0E6", "#FFFFFF", "#1A1A1A")
        for odoo in VERSIONS:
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
                # 'default-headings-font' is a website value from 19.0 only
                self.assertEqual("'default-headings-font'" in primary, odoo >= 19)
                for scss in gen.module.rglob("*.scss"):
                    if scss.name != "primary_variables.scss":
                        self.assertIsNone(HEX_RE.search(read(scss)), f"hex colour in {scss.name}")

    def test_defaults_use_odoo_palette_and_no_font_override(self):
        self.assertEqual(set(DEFAULT_COLORS), set(VERSIONS), "one explicit palette per version")
        self.assertNotIn("DEFAULT_COLORS.get(", read(SCRIPTS_DIR / "odoo_theme.py"))
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                self.assertEqual(tuple(DEFAULT_COLORS[odoo]), EXPECTED_DEFAULT_COLORS[odoo])
                primary = read(gen.module / "static/src/scss/primary_variables.scss")
                for color in EXPECTED_DEFAULT_COLORS[odoo]:
                    self.assertIn(color, primary)
                self.assertIn(f"/blob/{odoo}.0/{PALETTE_SOURCE[odoo]}", primary,
                              "the default palette cites its source")
                self.assertIn(f"/blob/{odoo}.0/addons/web/static/src/scss/primary_variables.scss", primary)
                self.assertNotIn("$o-theme-font-configs", primary)
                self.assertNotIn("'font':", primary)
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["name"], "Website Example")

    def test_options_differ_per_version_and_toggle_one_class(self):
        cls = f"o_{MODULE}_hero_tinted"
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                option_xml = read(gen.module / option_xml_path(odoo))
                if odoo in BUILDER_VERSIONS:
                    self.assertEqual(re.findall(r"classAction=\"'([^']+)'\"", option_xml), [cls])
                    self.assertNotRegex(option_xml, r"styleAction|attributeAction")
                else:
                    self.assertEqual(re.findall(r'data-select-class="([^"]*)"', option_xml), [cls])
                    self.assertNotRegex(option_xml, r"data-select-style|data-css-property|data-select-data-attribute")
                    self.assertIn('inherit_id="website.snippet_options"', option_xml)
                    self.assertIn(f'data-selector=".s_{MODULE}_hero"', option_xml)
                    data_js = re.search(r'data-js="([^"]+)"', option_xml).group(1)
                    js = read(gen.module / "static/src/editor/hero_option.js")
                    self.assertTrue(js.startswith(ODOO_MODULE_HEADER))
                    self.assertIn('from "@web_editor/js/editor/snippets.options"', js)
                    self.assertIn(f"options.registry.{data_js} = options.Class.extend(", js)
                    self.assertNotRegex(js, r"selectStyle|css\(|\.style\.")
                    manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                    self.assertEqual(manifest["assets"]["website.assets_wysiwyg"],
                                     [f"{MODULE}/static/src/editor/**/*"])
                if odoo == 19:
                    js = read(gen.module / "static/src/website_builder/hero_option.js")
                    self.assertIn("extends BaseOptionComponent", js)
                    self.assertIn("builder_options:", js)
                    self.assertIn('registry.category("website-plugins")', js)
                    self.assertNotIn("website.BuilderOptions", option_xml)
                elif odoo == 20:
                    self.assertIn('t-inherit="website.BuilderOptions"', option_xml)
                    self.assertIn("//t[@id='snippet_specific_options']", option_xml)
                    self.assertIn(f'selector=".s_{MODULE}_hero"', option_xml)
                # the effect of the class lives in SCSS
                self.assertIn(f".{cls}", read(gen.module / f"static/src/snippets/s_{MODULE}_hero/hero.scss"))

    def test_snippet_registration_per_version(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                snippets = read(gen.module / "views/snippets/snippets.xml")
                if odoo == 17:  # panels with thumbnails, no groups
                    self.assertIn("//div[@id='snippet_structure']/div[hasclass('o_panel_body')]", snippets)
                    thumb = f"/{MODULE}/static/src/img/snippets_thumbs/s_{MODULE}_hero.svg"
                    self.assertIn(f't-thumbnail="{thumb}"', snippets)
                    self.assertNotIn("group=", snippets)
                else:
                    self.assertIn("//snippets[@id='snippet_structure']", snippets)
                    self.assertIn('group="intro"', snippets)
                    self.assertNotIn("t-thumbnail", snippets)

    def test_interaction_and_tour(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                js = read(gen.module / f"static/src/snippets/s_{MODULE}_hero/hero.js")
                if odoo in BUILDER_VERSIONS:
                    self.assertIn('from "@web/public/interaction"', js)
                    self.assertIn('registry.category("public.interactions")', js)
                else:
                    self.assertIn('from "@web/legacy/js/public/public_widget"', js)
                    self.assertIn("publicWidget.registry.", js)
                    self.assertIn("disabledInEditableMode: true", js)
                    self.assertIn("this.editableMode", js)
                    self.assertIn("destroy()", js)
                tour = read(gen.module / f"static/tests/tours/{MODULE}_editor.js")
                self.assertIn(f'"{MODULE}_editor"', tour)
                self.assertIn("registerWebsitePreviewTour", tour)
                self.assertEqual("test: true" in tour, odoo == 17, "18.0's tour schema has no test key")
                if odoo == 17:  # 17.0 transpiles only files that carry the annotation
                    for path in gen.module.rglob("*.js"):
                        self.assertTrue(read(path).startswith(ODOO_MODULE_HEADER), path.name)
                    self.assertIn('import wTourUtils from "@website/js/tours/tour_utils"', tour)
                    # the panel shows the translated name, so the drag step keys on data-snippet
                    self.assertIn(f"#oe_snippets .oe_snippet:has(.oe_snippet_body[data-snippet='s_{MODULE}_hero'])"
                                  " .oe_snippet_thumbnail:not(.o_we_already_dragging)", tour)
                    self.assertNotIn("wTourUtils.dragNDrop(", tour)
                    self.assertIn("iframe .", tour)
                    self.assertNotIn(":iframe", tour)
                else:
                    self.assertIn(":iframe .", tour)
                launcher = read(gen.module / "tests/test_tour.py")
                self.assertIn(f"'{MODULE}_editor'", launcher)
                self.assertIn("websocket", launcher)

    def test_hero_comments_name_the_js_kind(self):
        # 17.0/18.0 ship a publicWidget, 19.0/20.0 an Interaction: shared comments say which.
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                scss = read(gen.module / f"static/src/snippets/s_{MODULE}_hero/hero.scss")
                view = read(gen.module / f"views/snippets/s_{MODULE}_hero.xml")
                for text in (scss, view):
                    if odoo in LEGACY_VERSIONS:
                        self.assertNotIn("interaction", text.lower())
                        self.assertIn("public widget", text)
                    else:
                        self.assertIn("interaction", text)
                        self.assertNotIn("public widget", text)

    def test_shop_adds_website_sale_and_files(self):
        page_cls, card_cls = f"o_{MODULE}_shop", f"o_{MODULE}_product_card"
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo, shop=True) as gen:
                expected = expected_files(MODULE, odoo) | SHOP_FILES
                self.assertEqual(set(all_files(gen.module)), expected)
                self.assertEqual(all_files(gen.tmp.name), sorted(f"{MODULE}/{f}" for f in expected))
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["depends"], ["website", "website_sale"])
                data = manifest["data"]
                self.assertIn("views/shop.xml", data)
                self.assertEqual(data[-1], "views/snippets/snippets.xml")
                self.assertEqual(data.index("views/shop.xml"), data.index("views/layout.xml") + 1)
                frontend = manifest["assets"]["web.assets_frontend"]
                shop_scss = f"{MODULE}/static/src/scss/shop.scss"
                self.assertEqual(frontend.index(shop_scss),
                                 frontend.index(f"{MODULE}/static/src/scss/layout.scss") + 1)
                self.assertEqual(sum(shop_scss in files for files in manifest["assets"].values()), 1)

                # two small inherits that only add a class (no text, no replaced block)
                tree = ET.parse(gen.module / "views/shop.xml")
                found = {}
                for template in tree.iter("template"):
                    xpaths = template.findall("xpath")
                    self.assertEqual(len(xpaths), 1)
                    self.assertEqual(xpaths[0].get("position"), "attributes")
                    attrs = list(xpaths[0])
                    self.assertEqual(len(attrs), 1)
                    self.assertEqual(attrs[0].tag, "attribute")
                    self.assertEqual(attrs[0].get("separator"), " ")
                    self.assertIsNone(attrs[0].get("remove"))
                    found[template.get("id")] = (template.get("inherit_id"), xpaths[0].get("expr"),
                                                 attrs[0].get("name"), attrs[0].get("add"))
                card_xpath, card_attr = SHOP_CARD_XPATH[odoo]
                self.assertEqual(found, {
                    "shop_page": ("website_sale.products", "//div[@id='wrap']", "class", page_cls),
                    "shop_product_card": ("website_sale.products_item", card_xpath, card_attr, card_cls),
                })
                self.assertEqual("".join(t.strip() for t in tree.getroot().itertext()), "",
                                 "shop.xml holds no translatable text")

                shop_xml = read(gen.module / "views/shop.xml")
                scss = read(gen.module / "static/src/scss/shop.scss")
                for text in (shop_xml, scss):
                    self.assertEqual({int(v) for v in BLOB_LINK.findall(text)}, {odoo},
                                     "every proof link is on this version's branch")
                for source in SHOP_SOURCES[odoo]:
                    self.assertIn(f"/blob/{odoo}.0/{source}#L", shop_xml)
                self.assertIn(f"/blob/{odoo}.0/addons/website_sale/__manifest__.py#L", scss)
                self.assertIn(f".{page_cls}", scss)
                self.assertIn(f".{card_cls}", scss)
                self.assertIsNone(HEX_RE.search(scss), "no brand colour outside primary_variables.scss")
                self.assertNotRegex(scss, r"\brgb|hsl\(|#[0-9a-fA-F]")
                for path in (gen.module / "views/shop.xml", gen.module / "static/src/scss/shop.scss"):
                    self.assertNotIn(b"\r\n", path.read_bytes())
                readme = read(gen.module / "README.md")
                self.assertIn("`views/shop.xml`", readme)
                self.assertIn("`website_sale`", readme)
            with self.subTest(odoo=odoo, cli=True), tempfile.TemporaryDirectory() as tmp:
                code, _, err = run_cli([MODULE, "--odoo", str(odoo), "--output-dir", tmp, "--shop"])
                self.assertEqual(code, 0, err)
                self.assertLessEqual({f"{MODULE}/{f}" for f in SHOP_FILES}, set(all_files(tmp)))

    def test_shop_module_passes_checker(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo, shop=True, colors=("#111", "#222", "#333", "#444", "#555"),
                                                    heading_font="Tajawal", body_font="Cairo") as gen:
                findings, skipped = check_module(gen.module, odoo)
                self.assertEqual(findings, [])
                self.assertEqual(skipped, [])
                guards = load_generated_guards(gen.module / "tests/test_guards.py")
                self.assertEqual(guards.find_violations(gen.module), [])
                # the .po files point at the generated templates and gain no shop entries
                with Generated(odoo) as plain:
                    for lang in ("ar", "en"):
                        self.assertEqual(read(gen.module / f"i18n/{lang}.po"),
                                         read(plain.module / f"i18n/{lang}.po"))
                # shop.scss is scanned like every other stylesheet
                scss = gen.module / "static/src/scss/shop.scss"
                write(scss, read(scss) + "\n.x { margin-left: 1rem; }\n")
                self.assertEqual(sorted({rule for rule, _ in guards.find_violations(gen.module)}), [3])
                self.assertEqual(sorted({f.rule for f in check_module(gen.module, odoo)[0]}), [3])

    def test_without_shop_no_sale_dependency(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                self.assertEqual(manifest["depends"], ["website"])
                self.assertFalse(SHOP_FILES & set(all_files(gen.module)))
                for path in gen.module.rglob("*"):
                    if path.is_file():
                        self.assertNotIn("website_sale", read(path), path.name)
                        self.assertNotIn(f"o_{MODULE}_shop", read(path), path.name)

    def test_legacy_has_no_builder_files(self):
        for odoo in LEGACY_VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                files = all_files(gen.module)
                self.assertFalse([f for f in files if f.startswith("static/src/website_builder/")])
                manifest = ast.literal_eval(read(gen.module / "__manifest__.py"))
                for key in manifest["assets"]:
                    self.assertNotIn(key, BUILDER_ONLY_BUNDLES)
                    self.assertFalse(key.startswith("html_builder."), key)
                for path in gen.module.rglob("*.js"):
                    text = read(path)
                    for needle in ("@web/public/interaction", "@html_builder/", "@html_editor/",
                                   "public.interactions", "website-plugins"):
                        self.assertNotIn(needle, text, f"{needle} in {path.name}")

    def test_generated_module_passes_checker(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo, colors=("#111", "#222", "#333", "#444", "#555"),
                                                    heading_font="Tajawal", body_font="Cairo") as gen:
                findings, skipped = check_module(gen.module, odoo)
                self.assertEqual(findings, [])
                self.assertEqual(skipped, [])

    def test_generated_guards_pass_and_catch_violations(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                guards = load_generated_guards(gen.module / "tests/test_guards.py")
                self.assertEqual(guards.find_violations(gen.module), [])
                scss = gen.module / "static/src/scss/layout.scss"
                write(scss, read(scss) + "\n.x { margin-left: 1rem; letter-spacing: .1em; outline: none; }\n")
                view = gen.module / f"views/snippets/s_{MODULE}_hero.xml"
                write(view, read(view).replace("<img ", '<img width="10" '))
                (gen.module / f"i18n/{MODULE}.pot").write_text("", encoding="utf-8")
                rules = sorted({rule for rule, _ in guards.find_violations(gen.module)})
                self.assertEqual(rules, [1, 2, 3, 4, 7])

    def test_generated_guards_agree_with_checker(self):
        # Cases where the guards used to differ from odoo_rules (Task 5 review).
        cases = {
            "quoted width": ("view", '<img title="width=3 height=4" '),
            "zero !important": ("scss", ".x { letter-spacing: 0 !important; }"),
            "after nested block": ("scss", ".x { .y { color: red; } letter-spacing: .1em; }"),
            "after nested block 2": ("scss", ".x { .y { color: red; } margin-left: 1rem; }"),
            "pot without en.po": ("pot", ""),
            # Final review: "//" inside url(...) or a string is not a comment, and vendored
            # files under static/lib are scanned like the rest of the module.
            "protocol-relative url": ("scss", ".b { background: url(//x.y/z.png); padding-right: 2px; }"),
            "slashes in a string": ("scss", '.b { content: "//"; float: left; }'),
            "vendored static/lib": ("lib", ".v { margin-left: 1px; }"),
        }
        expected = {"quoted width": [], "zero !important": [], "after nested block": [1],
                    "after nested block 2": [3], "pot without en.po": [],
                    "protocol-relative url": [3], "slashes in a string": [3],
                    "vendored static/lib": [3]}
        for name, (kind, text) in cases.items():
            with self.subTest(case=name), Generated(19) as gen:
                guards = load_generated_guards(gen.module / "tests/test_guards.py")
                if kind == "view":
                    view = gen.module / f"views/snippets/s_{MODULE}_hero.xml"
                    write(view, read(view).replace("<img ", text))
                elif kind == "scss":
                    scss = gen.module / "static/src/scss/layout.scss"
                    write(scss, read(scss) + "\n" + text + "\n")
                elif kind == "lib":
                    vendored = gen.module / "static/lib/vendor/v.css"
                    vendored.parent.mkdir(parents=True)
                    write(vendored, text + "\n")
                else:
                    (gen.module / "i18n/en.po").unlink()
                    (gen.module / f"i18n/{MODULE}.pot").write_text("", encoding="utf-8")
                guard_rules = sorted({rule for rule, _ in guards.find_violations(gen.module)})
                checker_rules = sorted({f.rule for f in check_module(gen.module, None)[0]})
                self.assertEqual(guard_rules, expected[name])
                self.assertEqual(guard_rules, checker_rules)

    def test_reference_module_layout_matches_generated_tree(self):
        # The "Module layout" block of the reference describes the generated tree: every entry
        # exists in a generated module (17-20, with --shop), and every generated file is listed
        # or sits under a listed folder.
        text = reference_text_or_none()
        if text is None:
            self.skipTest("no Odoo reference in this install")
        listed = reference_layout_paths(text)
        self.assertTrue(listed, "no tree block under ## Module layout")
        generated = set()
        for odoo in VERSIONS:
            with Generated(odoo, shop=True) as gen:
                generated |= set(all_files(gen.module))
        folders = {"/".join(f.split("/")[:i]) + "/" for f in generated for i in range(1, f.count("/") + 1)}
        for path in listed:
            with self.subTest(listed=path):
                self.assertIn(path, folders if path.endswith("/") else generated)
        # A folder covers its files only when the block lists nothing below it.
        leaf_folders = {p for p in listed if p.endswith("/") and not any(q != p and q.startswith(p) for q in listed)}
        for path in sorted(generated):
            with self.subTest(generated=path):
                self.assertTrue(path in listed or any(path.startswith(p) for p in leaf_folders),
                                f"{path} is not in the reference module layout")

    def test_generated_tour_skips_without_websocket(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
                launcher = read(gen.module / "tests/test_tour.py")
                self.assertNotIn("self.fail(", launcher)
                self.assertIn('unittest.SkipTest("websocket-client not installed; tour not run")', launcher)
                self.assertIn("websocket-client", read(gen.module / "README.md"))
                module = load_generated_module(gen.module / "tests/test_tour.py", {"websocket": None})
                result = unittest.TestResult()
                unittest.defaultTestLoader.loadTestsFromTestCase(module.TestEditorTour).run(result)
                self.assertEqual(result.errors + result.failures, [])
                self.assertEqual([reason for _, reason in result.skipped],
                                 ["websocket-client not installed; tour not run"])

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
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / MODULE).mkdir()
                code, _, err = run_cli([MODULE, "--odoo", str(odoo), "--output-dir", tmp])
                self.assertEqual(code, 0, err)
                self.assertIn(f"{MODULE}/__manifest__.py", all_files(tmp))

    def test_output_dir_that_is_a_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            blocker = Path(tmp) / "blocker.txt"
            blocker.write_text("x", encoding="utf-8")
            for out in (blocker, blocker / "below"):
                with self.subTest(out=out.name):
                    code, out_text, err = run_cli([MODULE, "--odoo", "18", "--output-dir", str(out)])
                    self.assertEqual(code, 2)
                    self.assertIn("odoo_theme:", err)
                    self.assertNotIn("Traceback", err + out_text)
                    self.assertEqual(all_files(tmp), ["blocker.txt"])
                    self.assertEqual(read(blocker), "x")

    def test_missing_drive_or_share_exits_2(self):
        # A mistyped drive letter (Q:/x) or an unreachable share: no parent exists, and the
        # anchor is its own parent (Path("Q:/").parent == Path("Q:/")). Simulated by making
        # every path missing; the search for the first existing parent must stop at the anchor.
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "no-drive" / "site"
            with mock.patch.object(Path, "exists", lambda self: False):
                with self.assertRaises(odoo_theme.GenerateError) as ctx:
                    generate_theme(MODULE, 19, "", missing)
                code, out, err = run_cli([MODULE, "--odoo", "19", "--output-dir", str(missing)])
            self.assertIn("does not exist", str(ctx.exception))
            self.assertIn(Path(missing.anchor).as_posix().rstrip("/"), str(ctx.exception).replace("\\", "/"))
            self.assertEqual(code, 2)
            self.assertIn("drive or share", err)
            self.assertNotIn("Traceback", err + out)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_temp_folder_failure_leaves_nothing(self):
        def fail(*args, **kwargs):
            raise OSError("no temp folder")

        for nested in ("", "new/deeper"):
            with self.subTest(nested=nested), tempfile.TemporaryDirectory() as tmp, \
                    mock.patch.object(odoo_theme.tempfile, "mkdtemp", fail):
                code, _, err = run_cli([MODULE, "--odoo", "17", "--output-dir", str(Path(tmp, nested))])
                self.assertEqual(code, 2)
                self.assertIn("no temp folder", err)
                self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_failed_replace_keeps_existing_empty_target(self):
        def fail(src, dst):
            raise OSError("replace refused")

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(odoo_theme.os, "replace", fail):
            (Path(tmp) / MODULE).mkdir()
            code, _, err = run_cli([MODULE, "--odoo", "18", "--output-dir", tmp])
            self.assertEqual(code, 2)
            self.assertIn("replace refused", err)
            self.assertEqual([p.name for p in Path(tmp).iterdir()], [MODULE])
            self.assertTrue((Path(tmp) / MODULE).is_dir())
            self.assertEqual(list((Path(tmp) / MODULE).iterdir()), [])

    def test_rejects_invalid_or_core_module_name(self):
        self.assertIn("website", CORE_MODULE_NAMES)
        names = ("Bad-Name", "1theme", "website", "ab", "theme_example", "website_event",
                 "website_slides", "website_payment", "website_livechat", "website_sale_stock")
        for name in names:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                code, _, err = run_cli([name, "--odoo", "19", "--output-dir", tmp])
                self.assertEqual(code, 2)
                self.assertEqual(all_files(tmp), [])
                self.assertEqual(list(Path(tmp).iterdir()), [])
                if name == "theme_example":
                    self.assertIn("website_example", err)

    def test_core_module_names_are_a_sorted_literal(self):
        tree = ast.parse(read(SCRIPTS_DIR / "odoo_theme.py"))
        literal = next(node.value for node in tree.body if isinstance(node, ast.Assign)
                       and any(getattr(t, "id", "") == "CORE_MODULE_NAMES" for t in node.targets))
        self.assertIsInstance(literal, ast.Set)
        names = [elt.value for elt in literal.elts]
        self.assertEqual(names, sorted(names))
        self.assertEqual(len(names), len(set(names)))
        brief = {"web", "website", "website_sale", "website_blog", "website_crm", "website_mass_mailing",
                 "base", "mail", "portal", "theme_default", "html_builder", "web_editor", "html_editor"}
        self.assertLessEqual(brief, CORE_MODULE_NAMES)
        self.assertLessEqual({"website_event", "website_forum", "website_slides", "website_payment",
                              "website_livechat", "website_hr_recruitment", "website_sale_loyalty"},
                             CORE_MODULE_NAMES)

    def test_rejects_bad_colors_fonts_and_versions(self):
        cases = (
            ["--colors", "#123,#456"],
            ["--colors", "red,#111,#222,#333,#444"],
            ["--colors", ""],
            ["--colors", "#111,#222,#333,#444,#555,"],
            ["--heading-font", "Cairo; } body { color: red"],
            ["--body-font", "'Cairo'"],
        )
        for extra in cases:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as tmp:
                code, _, err = run_cli([MODULE, "--odoo", "19", "--output-dir", tmp, *extra])
                self.assertEqual(code, 2)
                self.assertIn("odoo_theme:", err)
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

    def test_next_hint_keeps_the_path_as_given(self):
        # resolve() turns a mapped drive into a UNC path; the hint must not use it.
        unc = Path("//unc-host/share/elsewhere")
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(Path, "resolve", lambda self, strict=False: unc):
            code, out, err = run_cli([MODULE, "--odoo", "20", "--output-dir", tmp])
            self.assertEqual(code, 0, err)
            self.assertNotIn("unc-host", out)
            self.assertIn(os.path.abspath(os.path.join(tmp, MODULE)), out)
            self.assertIn(os.path.join(os.path.dirname(os.path.abspath(odoo_theme.__file__)), "odoo_check.py"), out)

    def test_files_are_utf8_with_lf(self):
        for odoo in VERSIONS:
            with self.subTest(odoo=odoo), Generated(odoo) as gen:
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


def reference_text_or_none():
    """The Claude-only reference, or None in an install that does not ship it."""
    for parent in Path(__file__).resolve().parents:
        path = parent / ".claude" / "skills" / "ui-ux-pro-max" / "references" / "odoo-website.md"
        if path.is_file():
            return path.read_text(encoding="utf-8")
        if (parent / ".claude").is_dir():
            return None
    return None


def reference_layout_paths(text):
    """Paths of the tree block under `## Module layout`, relative to the module folder.

    Two spaces of indent per level; an entry may hold several parts (`static/src/`); a folder
    ends with "/"; `<snippet>` stands for the example block s_website_example_hero.
    """
    section = text[text.index("## Module layout"):]
    block = section[section.index("```") + 3:]
    block = block[block.index("\n") + 1:block.index("```")]
    stack, paths = [], []
    for line in block.splitlines()[1:]:  # the first line is the module folder itself
        if not line.strip():
            continue
        depth = (len(line) - len(line.lstrip(" "))) // 2 - 1
        name = line.split()[0].replace("<snippet>", f"s_{MODULE}_hero")
        stack[depth:] = [name]
        paths.append("".join(stack))
    return paths


def load_generated_module(path, extra_modules=None):
    """Import a generated test file with a stand-in for the odoo package."""
    fake_odoo = types.ModuleType("odoo")
    fake_tests = types.ModuleType("odoo.tests")
    fake_common = types.ModuleType("odoo.tests.common")
    fake_common.BaseCase = unittest.TestCase
    fake_common.TransactionCase = unittest.TestCase
    fake_common.HttpCase = unittest.TestCase
    fake_common.tagged = lambda *tags: (lambda cls: cls)
    fake_odoo.tests, fake_tests.common = fake_tests, fake_common
    stubs = {"odoo": fake_odoo, "odoo.tests": fake_tests, "odoo.tests.common": fake_common}
    stubs.update(extra_modules or {})
    with mock.patch.dict(sys.modules, stubs):
        spec = importlib.util.spec_from_file_location(f"generated_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def load_generated_guards(path):
    return load_generated_module(path)


if __name__ == "__main__":
    unittest.main()
