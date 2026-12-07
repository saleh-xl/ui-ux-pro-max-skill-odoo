#!/usr/bin/env python3
"""Generate a minimal Odoo website theme module, correct for the chosen Odoo version.

Usage: python odoo_theme.py <module> --odoo 17|18|19|20 [--name "<display>"] [--shop]
       [--colors "#hex,#hex,#hex,#hex,#hex"] [--heading-font "<Google font>"]
       [--body-font "<Google font>"] [--output-dir <dir>]
Writes <output-dir>/<module> (default output dir: the current folder).
Exit codes: 0 written, 2 invalid input or refused (nothing is written).
"""

import argparse
import io
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from odoo_rules import SUPPORTED_VERSIONS, profile_for
from odoo_templates import DEFAULT_COLORS, render

# Force UTF-8 for stdout/stderr to handle Arabic names and paths on Windows (cp1252 default)
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

MODULE_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{2,}$")
# Odoo module names a generated module must not take (it would shadow the core addon): the base
# modules the theme builds on, plus every website* addon of odoo/odoo branches 17.0, 18.0, 19.0 and
# 20.0 (union of the addons/ folder listings, https://github.com/odoo/odoo/tree/<N>.0/addons,
# read on 2026-12-06). theme_* names are refused separately (validate_module_name).
CORE_MODULE_NAMES = {
    "base",
    "html_builder",
    "html_editor",
    "mail",
    "portal",
    "theme_default",
    "web",
    "web_editor",
    "website",
    "website_address_autocomplete",
    "website_blog",
    "website_cf_turnstile",
    "website_crm",
    "website_crm_iap_reveal",
    "website_crm_livechat",
    "website_crm_partner_assign",
    "website_crm_sms",
    "website_customer",
    "website_event",
    "website_event_booth",
    "website_event_booth_exhibitor",
    "website_event_booth_sale",
    "website_event_booth_sale_exhibitor",
    "website_event_crm",
    "website_event_exhibitor",
    "website_event_jitsi",
    "website_event_meet",
    "website_event_meet_quiz",
    "website_event_sale",
    "website_event_track",
    "website_event_track_live",
    "website_event_track_live_quiz",
    "website_event_track_quiz",
    "website_form_project",
    "website_forum",
    "website_google_map",
    "website_hr_recruitment",
    "website_hr_recruitment_livechat",
    "website_jitsi",
    "website_links",
    "website_livechat",
    "website_mail",
    "website_mail_group",
    "website_mass_mailing",
    "website_mass_mailing_event",
    "website_mass_mailing_sms",
    "website_membership",
    "website_partner",
    "website_partnership",
    "website_payment",
    "website_payment_authorize",
    "website_profile",
    "website_project",
    "website_sale",
    "website_sale_autocomplete",
    "website_sale_collect",
    "website_sale_collect_wishlist",
    "website_sale_comparison",
    "website_sale_comparison_wishlist",
    "website_sale_gelato",
    "website_sale_loyalty",
    "website_sale_mass_mailing",
    "website_sale_mondialrelay",
    "website_sale_mrp",
    "website_sale_picking",
    "website_sale_product_configurator",
    "website_sale_project",
    "website_sale_slides",
    "website_sale_stock",
    "website_sale_stock_wishlist",
    "website_sale_wishlist",
    "website_slides",
    "website_slides_forum",
    "website_slides_survey",
    "website_sms",
    "website_timesheet",
    "website_twitter",
}
HEX_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
# Google Fonts family names: letters, digits, spaces and hyphens (safe inside SCSS strings).
FONT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 -]{0,60}$")


class GenerateError(ValueError):
    """Invalid input or a refused target: nothing was written."""


def validate_module_name(module):
    if module.startswith("theme_"):
        rest = module[len("theme_"):] or "name"
        raise GenerateError(
            f"module name {module!r} starts with theme_: Odoo's website module loads theme_* modules "
            f"as per-website theme templates; name it website_{rest} instead")
    if not MODULE_NAME_RE.match(module):
        raise GenerateError(f"invalid module name {module!r}: use lowercase letters, digits and _, "
                            "starting with a letter, at least 3 characters")
    if module in CORE_MODULE_NAMES:
        raise GenerateError(f"{module!r} is an Odoo module name; choose your own, e.g. website_<name>")


def _check_colors(colors):
    if len(colors) != 5 or not all(HEX_COLOR_RE.match(c) for c in colors):
        raise GenerateError("--colors needs exactly 5 hex colours like #1a2b3c, separated by commas")
    return tuple(colors)


def _check_font(font, option):
    if font is None or font == "":
        return ""
    font = " ".join(font.split())
    if not FONT_RE.match(font):
        raise GenerateError(f"{option}: {font!r} is not a Google Fonts family name "
                            "(letters, digits, spaces and hyphens only)")
    return font


def _write_file(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def generate_theme(module, odoo, display_name, output_dir, shop=False, colors=None,
                   heading_font=None, body_font=None):
    """Write the module to output_dir/module and return that path.

    Raises GenerateError (nothing written) for invalid input or a non-empty target folder.
    """
    validate_module_name(module)
    if odoo not in SUPPORTED_VERSIONS:
        raise GenerateError(f"unsupported Odoo version {odoo!r} (supported: 17, 18, 19, 20)")
    colors = _check_colors(list(DEFAULT_COLORS[odoo] if colors is None else colors))
    ctx = {
        "module": module,
        "display_name": (display_name or "").strip() or module.replace("_", " ").title(),
        "odoo": str(odoo),
        "colors": ",".join(colors),
        "heading_font": _check_font(heading_font, "--heading-font"),
        "body_font": _check_font(body_font, "--body-font"),
    }
    try:
        files = render(profile_for(odoo), ctx, shop)
    except NotImplementedError as exc:
        raise GenerateError(f"Odoo {odoo}.0: {exc}") from exc

    output_dir = Path(output_dir)
    target = output_dir / module
    created_root = None  # outermost folder this call creates, removed again on failure
    tmp = None  # temporary sibling of target that receives the files
    emptied_target = False  # True once a pre-existing empty target folder was removed
    try:
        if output_dir.exists() and not output_dir.is_dir():
            raise GenerateError(f"--output-dir {output_dir} is a file, not a folder")
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            raise GenerateError(f"{target} already exists and is not empty; choose another --output-dir")
        if not output_dir.exists():
            root = output_dir
            while not root.parent.exists():
                if root.parent == root.parent.parent:  # the anchor (Q:/, \\server\share) is missing
                    raise GenerateError(f"--output-dir {output_dir}: the drive or share {root.parent} "
                                        "does not exist")
                root = root.parent
            created_root = root
        output_dir.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix=f".{module}-", dir=output_dir))
        for rel, text in files.items():
            _write_file(tmp.joinpath(*rel.split("/")), text)
        # The temp folder is complete. An empty target folder cannot be replaced on Windows, so
        # remove it now and put it back if the replace fails.
        if target.exists():
            target.rmdir()  # empty, checked above
            emptied_target = True
        os.replace(tmp, target)
    except BaseException as exc:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
        if emptied_target and not target.exists():
            try:
                target.mkdir()
            except OSError:
                pass
        if created_root is not None:
            shutil.rmtree(created_root, ignore_errors=True)
        if isinstance(exc, OSError):
            raise GenerateError(f"could not write {target}: {exc}") from exc
        raise
    return target


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate an Odoo website theme module")
    parser.add_argument("module", help="technical name, e.g. website_example")
    parser.add_argument("--odoo", type=int, required=True, help="Odoo version: 17, 18, 19 or 20")
    parser.add_argument("--name", default="", help="display name (default: module name in title case)")
    parser.add_argument("--shop", action="store_true", help="add the shop (website_sale) files")
    parser.add_argument("--colors", help="5 hex colours, comma-separated (default: Odoo's palette)")
    parser.add_argument("--heading-font", help="Google Fonts family for headings")
    parser.add_argument("--body-font", help="Google Fonts family for body text")
    parser.add_argument("--output-dir", default=".", help="folder that receives <module>/")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0

    # An empty --colors is refused (by _check_colors), not read as "use the default".
    colors = None if args.colors is None else [c.strip() for c in args.colors.split(",")]
    try:
        path = generate_theme(args.module, args.odoo, args.name, Path(args.output_dir), shop=args.shop,
                              colors=colors, heading_font=args.heading_font, body_font=args.body_font)
    except GenerateError as exc:
        print(f"odoo_theme: {exc}", file=sys.stderr)
        return 2
    # Absolute paths without resolve(): resolve() turns a mapped drive (Z:) into its UNC path.
    path = os.path.abspath(path)
    checker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "odoo_check.py")
    print(f"Wrote Odoo {args.odoo}.0 theme module {args.module} to {path}")
    print(f"Next: python \"{checker}\" \"{path}\" --odoo {args.odoo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
