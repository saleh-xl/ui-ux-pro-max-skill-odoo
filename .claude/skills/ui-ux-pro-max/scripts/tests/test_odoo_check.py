#!/usr/bin/env python3
"""Odoo module checker: one positive and one negative fixture per rule, plus CLI behaviour."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from odoo_check import main  # noqa: E402
from odoo_rules import (PROFILE_BUNDLES, SUPPORTED_VERSIONS, check_module,  # noqa: E402
                        detect_version, profile_for, read_manifest)


def manifest(version="19.0.1.0.0", assets=None):
    return repr({"name": "Example", "version": version, "depends": ["website"],
                 "assets": assets or {}})


class Fixture(tempfile.TemporaryDirectory):
    def __init__(self, files=None, version="19.0.1.0.0", assets=None, name="website_example"):
        super().__init__()
        self.module = Path(self.name) / name
        self.module.mkdir()
        self.write("__manifest__.py", manifest(version, assets))
        for rel, text in (files or {}).items():
            self.write(rel, text)

    def __enter__(self):
        super().__enter__()
        return self

    def write(self, rel, text):
        path = self.module / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def rules(files=None, version=19, manifest_version=None, assets=None):
    with Fixture(files, manifest_version or f"{version}.0.1.0.0", assets) as fx:
        findings, _ = check_module(fx.module, version)
        return [f.rule for f in findings]


def run_cli(argv):
    out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    out.flush()
    return code, out.buffer.getvalue().decode("utf-8"), err.getvalue()


class ProfileTests(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(SUPPORTED_VERSIONS, (17, 18, 19, 20))
        self.assertEqual([profile_for(v) for v in SUPPORTED_VERSIONS],
                         ["legacy", "legacy", "builder", "builder"])
        with self.assertRaises(ValueError):
            profile_for(16)
        self.assertEqual(PROFILE_BUNDLES["builder"]["editor"], "website.website_builder_assets")
        self.assertEqual(PROFILE_BUNDLES["legacy"]["editor"], "website.assets_wysiwyg")

    def test_detect_version(self):
        self.assertEqual(detect_version({"version": "18.0.1.0.0"}), 18)
        self.assertIsNone(detect_version({"version": "1.0"}))
        self.assertIsNone(detect_version({"version": "16.0.1.0.0"}))
        self.assertIsNone(detect_version({}))

    def test_read_manifest_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                read_manifest(Path(d))


class RuleTests(unittest.TestCase):
    def test_rule1_letter_spacing(self):
        self.assertEqual(rules({"static/a.scss": ".a { letter-spacing: 0.05em; }"}), [1])
        self.assertEqual(rules({"static/a.scss": ".a { letter-spacing: 0; }"}), [])
        self.assertEqual(rules({"static/a.scss": ".a { letter-spacing: normal; }"}), [])

    def test_letter_spacing_scoped_to_english_is_allowed(self):
        for sel in (":lang(en) .a", '[lang^="en"] .a', '[lang="en_US"] .a', ".a:lang(en)"):
            self.assertEqual(rules({"static/a.scss": sel + " { letter-spacing: 1px; }"}), [], sel)
        nested = '.a { &:lang(en) { letter-spacing: 1px; } }'
        self.assertEqual(rules({"static/a.scss": nested}), [])

    def test_rule2_img_size(self):
        bad = '<odoo><template id="t"><img src="x" width="10"/></template></odoo>'
        ok = '<odoo><template id="t"><img src="x" class="img-fluid"/></template></odoo>'
        self.assertEqual(rules({"views/s.xml": bad}), [2])
        self.assertEqual(rules({"views/s.xml": ok}), [])
        self.assertEqual(rules({"data/s.xml": bad}), [])  # only views/**
        self.assertEqual(rules({"views/s.xml": '<img src="x" height="5"/>'}), [2])

    def test_rule3_physical_css(self):
        for decl in ("margin-left: 1px", "margin-right: 1px", "padding-left: 1px",
                     "padding-right: 1px", "border-left: 1px solid", "border-right-width: 1px",
                     "left: 0", "right: 0", "float: left", "float: right",
                     "text-align: left", "text-align: right"):
            self.assertEqual(rules({"static/a.css": f".a {{ {decl}; }}"}), [3], decl)

    def test_rule3_reports_once_and_skips_logical(self):
        self.assertEqual(rules({"static/a.css": ".a { margin-left: 1px; }"}), [3])
        for decl in ("inset-inline-start: 0", "margin-inline-start: 1px", "text-align: start",
                     "float: inline-start", "padding-inline: 1px", "border-inline-end: 1px"):
            self.assertEqual(rules({"static/a.css": f".a {{ {decl}; }}"}), [], decl)

    def test_rule4_outline(self):
        self.assertEqual(rules({"static/a.scss": ".a:focus { outline: none; }"}), [4])
        self.assertEqual(rules({"static/a.scss": ".a:focus { outline: 0 !important; }"}), [4])
        self.assertEqual(rules({"static/a.scss": ".a:focus { outline: 2px solid red; }"}), [])

    def test_rule5_bundle_keys(self):
        self.assertEqual(rules(assets={"website.assets_wysiwyg": ["a.js"]}, version=19), [5])
        self.assertEqual(rules(assets={"web_editor.assets_x": ["a.js"]}, version=19), [5])
        self.assertEqual(rules(assets={"website.website_builder_assets": ["a.js"]}, version=18), [5])
        self.assertEqual(rules(assets={"website.website_builder_assets": ["a.js"]}, version=19), [])
        self.assertEqual(rules(assets={"website.assets_wysiwyg": ["a.js"]}, version=18), [])
        self.assertEqual(rules(assets={"website.assets_theme_colors_preview": ["a"]}, version=19), [5])
        self.assertEqual(rules(assets={"website.assets_theme_colors_preview": ["a"]}, version=20), [])
        self.assertEqual(rules(assets={"web.assets_frontend": ["a.scss"]}, version=17), [])

    def test_rule6_manifest_version(self):
        self.assertEqual(rules(version=19, manifest_version="18.0.1.0.0"), [6])
        self.assertEqual(rules(version=19), [])

    def test_rule7_pot_with_en_po(self):
        self.assertEqual(rules({"i18n/x.pot": "", "i18n/en.po": ""}), [7])
        self.assertEqual(rules({"i18n/ar.po": "", "i18n/en.po": ""}), [])
        self.assertEqual(rules({"i18n/x.pot": ""}), [])

    def test_rule8_public_js_import(self):
        legacy_js = 'import publicWidget from "@web/legacy/js/public/public_widget";'
        new_js = 'import { Interaction } from "@web/public/interaction";'
        self.assertEqual(rules({"static/src/a.js": legacy_js}, version=19), [8])
        self.assertEqual(rules({"static/src/a.js": new_js}, version=19), [])
        self.assertEqual(rules({"static/src/a.js": new_js}, version=18), [8])
        self.assertEqual(rules({"static/src/a.js": legacy_js}, version=18), [])

    def test_slashes_inside_url_and_strings_are_not_comments(self):
        for first in ('.a{background:url(//cdn/x.png);}', '.a{content:"// x";}',
                      ".a{content:'// x';}", ".a{background:url(\"//cdn/x.png\");}"):
            with Fixture({"static/a.scss": first + "\n.b{margin-left:1px}\n"}) as fx:
                findings, _ = check_module(fx.module, 19)
            self.assertEqual([(f.rule, f.line) for f in findings], [(3, 2)], first)

    def test_double_slash_is_not_a_comment_in_plain_css(self):
        css = ".a{background:url(//cdn/x.png)}\n.b{margin-left:1px}\n"
        with Fixture({"static/a.css": css}) as fx:
            findings, _ = check_module(fx.module, 19)
        self.assertEqual([(f.rule, f.line) for f in findings], [(3, 2)])

    def test_signed_zero_letter_spacing_is_allowed(self):
        for v in ("-0.0em", "+0", "-0", "0.0px", ".0em"):
            self.assertEqual(rules({"static/a.scss": f".a {{ letter-spacing: {v}; }}"}), [], v)
        self.assertEqual(rules({"static/a.scss": ".a { letter-spacing: -0.05em; }"}), [1])

    def test_negated_english_scope_does_not_count(self):
        self.assertEqual(rules({"static/a.scss": ".a:not(:lang(en)) { letter-spacing: 1px; }"}), [1])
        self.assertEqual(rules({"static/a.scss": ":lang(en) .a:not(.b) { letter-spacing: 1px; }"}), [])

    def test_img_with_gt_in_attribute_value(self):
        xml = '<odoo><template id="t"><img t-if="a > b" width="3"/></template></odoo>'
        self.assertEqual(rules({"views/s.xml": xml}), [2])
        ok = '<odoo><template id="t"><img t-if="a > b" alt="width=3"/></template></odoo>'
        self.assertEqual(rules({"views/s.xml": ok}), [])

    def test_messages_follow_the_reference_matrix(self):
        def msgs(files, version, assets=None):
            with Fixture(files, f"{version}.0.1.0.0", assets) as fx:
                return [f.message for f in check_module(fx.module, version)[0]]
        m = msgs({}, 19, {"website.assets_wysiwyg": ["a.js"]})[0]
        self.assertIn("still exists", m)
        self.assertIn("website.website_builder_assets", m)
        js = 'import publicWidget from "@web/legacy/js/public/public_widget";'
        m19 = msgs({"static/a.js": js}, 19)[0]
        self.assertIn("still ships", m19)
        self.assertIn("removed in 20.0", m19)
        m20 = msgs({"static/a.js": js}, 20)[0]
        self.assertIn("absent on 20.0", m20)
        m18 = msgs({"static/a.js": 'import { Interaction } from "@web/public/interaction";'}, 18)[0]
        self.assertIn("absent on 18.0", m18)

    def test_comments_are_ignored(self):
        scss = ("/* margin-left: 1px; letter-spacing: 2px */\n"
                "// float: left;\n"
                ".a { background: url(http://example.com/x.png); outline: 2px solid; }\n")
        self.assertEqual(rules({"static/a.scss": scss}), [])
        xml = '<odoo><!-- <img width="3"/> --></odoo>'
        self.assertEqual(rules({"views/s.xml": xml}), [])
        js = '// import x from "@web/legacy/js/public/public_widget";\n'
        self.assertEqual(rules({"static/a.js": js}), [])

    def test_line_numbers_survive_comment_stripping(self):
        scss = "/* a\nb\nc */\n.a {\n  margin-left: 1px;\n}\n"
        with Fixture({"static/a.scss": scss}) as fx:
            findings, _ = check_module(fx.module, 19)
        self.assertEqual([(f.rule, f.line) for f in findings], [(3, 5)])


class CliTests(unittest.TestCase):
    def test_check_not_a_module_exits_2(self):
        with tempfile.TemporaryDirectory() as d:
            code, _, err = run_cli([d])
        self.assertEqual(code, 2)
        self.assertIn("not an Odoo module", err)

    def test_bad_args_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_cli([d, "--odoo", "16"])[0], 2)

    def test_findings_exit_1_and_text_format(self):
        with Fixture({"static/a.scss": ".a { float: left; }"}) as fx:
            code, out, _ = run_cli([str(fx.module)])
        self.assertEqual(code, 1)
        self.assertRegex(out, r"static/a\.scss:1: \[odoo #3\] ")

    def test_unknown_version_skips_version_checks(self):
        with Fixture(version="1.0") as fx:
            code, out, err = run_cli([str(fx.module)])
            self.assertEqual(code, 0)
            _, skipped = check_module(fx.module, None)
            code_json, out_json, _ = run_cli([str(fx.module), "--json"])
        self.assertEqual(len(skipped), 3)
        for n in ("#5", "#6", "#8"):
            self.assertTrue(any(s.startswith(n) for s in skipped), n)
        self.assertEqual(err.strip(), "skipped (no Odoo version, pass --odoo): "
                         "#5 bundle keys, #6 manifest version, #8 public JS import")
        # Also on stdout, next to "no findings", for runs that discard stderr (final review).
        self.assertEqual(out.strip(), f"{fx.module}: no findings; skipped (no Odoo version, pass --odoo): "
                         "#5 bundle keys, #6 manifest version, #8 public JS import")
        data = json.loads(out_json)
        self.assertIsNone(data["version"])
        self.assertEqual(data["skipped"], skipped)

    def test_cli_flag_overrides_manifest_version(self):
        with Fixture(version="19.0.1.0.0") as fx:
            code, out, _ = run_cli([str(fx.module), "--odoo", "18"])
        self.assertEqual(code, 1)
        self.assertIn("[odoo #6]", out)

    def test_json_output_shape(self):
        with Fixture({"static/a.scss": ".a { float: left; }"}) as fx:
            code, out, _ = run_cli([str(fx.module), "--json"])
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(set(data), {"version", "findings", "skipped"})
        self.assertEqual(data["version"], 19)
        self.assertEqual(set(data["findings"][0]), {"rule", "path", "line", "message"})
        self.assertEqual(data["findings"][0]["rule"], 3)

    def test_check_cli_arabic_path_utf8(self):
        view = '<odoo><template id="t"><p>مرحبا بالعالم</p></template></odoo>'
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        with Fixture({"views/s.xml": view}, name="مجلد تجريبي") as fx:
            proc = subprocess.run([sys.executable, str(SCRIPTS_DIR / "odoo_check.py"), str(fx.module)],
                                  capture_output=True, env=env)
            out = proc.stdout.decode("utf-8")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("مجلد تجريبي", out)


if __name__ == "__main__":
    unittest.main()
