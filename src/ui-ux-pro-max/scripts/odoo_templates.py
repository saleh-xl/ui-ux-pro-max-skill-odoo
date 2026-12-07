#!/usr/bin/env python3
"""File templates of the Odoo theme generator (odoo_theme.py). Python stdlib only.

render(profile, ctx, shop) returns {relative POSIX path: file text}. Every version-specific line
of a template links to the Odoo file that proves it (branches 17.0, 18.0, 19.0 and 20.0 of
odoo/odoo, as read on 2026-12-06; see references/odoo-website.md for the full version matrix).

Profiles: "legacy" (17.0, 18.0: web_editor editor, publicWidget, XML options) and "builder"
(19.0, 20.0: html_builder editor, Interaction, OWL options). Files that agree across versions
are rendered once (_render_common); _render_legacy and _render_builder add the rest. The shop
extras are a separate branch of render() (_render_shop).
"""

from string import Template
from xml.sax.saxutils import escape, quoteattr

GH = "https://github.com/odoo/odoo/blob"
THEMING_STYLES = "https://www.odoo.com/documentation/{v}.0/developer/howtos/website_themes/theming.html#styles"

# Odoo's default colour palette ('base-1') on each branch. The editor's variables define it with
# $o-enterprise-color as colour 1 (web_editor on 17.0/18.0, html_editor on 19.0/20.0), and web
# sets that variable to #714B67. Proof links: _LINE[v]["base_palette"], _LINE[v]["enterprise_color"].
DEFAULT_COLORS = {
    17: ("#714B67", "#8595A2", "#F3F2F2", "#FFFFFF", "#111827"),
    18: ("#714B67", "#2D3142", "#F3F2F2", "#FFFFFF", "#111827"),
    19: ("#714B67", "#F0CDA8", "#F6F5F4", "#FFFFFF", "#1B1319"),
    20: ("#714B67", "#F0CDA8", "#F6F5F4", "#FFFFFF", "#1B1319"),
}

# Proof links, one set per version. Line anchors as read on 2026-12-06.
_LINE = {
    17: {
        "manifest_frontend": "addons/website/__manifest__.py#L132",
        "manifest_primary": "addons/website/__manifest__.py#L179",
        "manifest_tests": "addons/website/__manifest__.py#L189",
        "manifest_editor": "addons/website/__manifest__.py#L242",
        "manifest_author": "odoo/modules/module.py#L61",
        "scaffold_author": "odoo/cli/templates/theme/__manifest__.py.template#L22",
        "palettes": "addons/website/static/src/scss/primary_variables.scss#L55",
        "palette_names": "addons/website/static/src/scss/primary_variables.scss#L1930",
        "values_palettes": "addons/website/static/src/scss/primary_variables.scss#L2076",
        "values_keys": "addons/website/static/src/scss/primary_variables.scss#L2033",
        "font_configs": "addons/website/static/src/scss/primary_variables.scss#L2135",
        "base_palette": "addons/web_editor/static/src/scss/web_editor.variables.scss#L287",
        "enterprise_color": "addons/web/static/src/scss/primary_variables.scss#L70",
        "odoo_module": "odoo/tools/js_transpiler.py#L664",
        "public_widget": "addons/web/static/src/legacy/js/public/public_widget.js#L76",
        "widget_registry": "addons/web/static/src/legacy/js/public/public_widget.js#L594",
        "widget_example": "addons/website/static/src/snippets/s_table_of_content/000.js#L109",
        "edit_mode_default": "addons/website/static/src/js/content/snippets.animation.js#L59",
        "edit_mode_flag": "addons/website/static/src/js/content/snippets.animation.js#L87",
        "edit_mode_filter": "addons/website/static/src/js/content/website_root.js#L89",
        "widgets_stop": "addons/website/static/src/components/wysiwyg_adapter/wysiwyg_adapter.js#L122",
        "snippet_options": "addons/website/views/snippets/snippets.xml#L395",
        "option_example": "addons/website/views/snippets/s_chart.xml#L22",
        "checkbox_widget": "addons/web_editor/static/src/js/editor/snippets.options.js#L864",
        "select_class": "addons/web_editor/static/src/js/editor/snippets.options.js#L3490",
        "option_js_exports": "addons/web_editor/static/src/js/editor/snippets.options.js#L9812",
        "option_lookup": "addons/web_editor/static/src/js/editor/snippets.editor.js#L804",
        "snippet_structure": "addons/website/views/snippets/snippets.xml#L22",
        "snippet_xpath": "addons/website/views/snippets/snippets.xml#L197",
        "snippet_compiler": "addons/web_editor/models/ir_qweb_fields.py#L71",
        "snippet_thumbnail": "addons/web_editor/models/ir_qweb_fields.py#L81",
        "snippet_key": "addons/web_editor/models/ir_qweb_fields.py#L65",
        "snippet_panel": "addons/web_editor/static/src/js/editor/snippets.editor.js#L3159",
        "default_image": "addons/website/data/image_library.xml#L340",
        "layout": "addons/website/views/website_templates.xml#L49",
        "footer_custom": "addons/website/views/website_templates.xml#L1637",
        "header_top": "addons/web/views/webclient_templates.xml#L62",
        "footer_div": "addons/web/views/webclient_templates.xml#L71",
        "language_selector": "addons/portal/views/portal_templates.xml#L74",
        "pre_init": "odoo/modules/loading.py#L194",
        "post_init": "odoo/modules/loading.py#L247",
        "activate_lang": "odoo/addons/base/models/res_lang.py#L275",
        "website_langs": "addons/website/models/website.py#L76",
        "po_paths": "odoo/tools/translate.py#L1694",
        "source_key": "odoo/tools/translate.py#L1498",
        "load_terms": "odoo/addons/base/models/ir_module.py#L944",
        "tour_schema": "addons/web_tour/static/src/tour_service/tour_service.js#L67",
        "preview_tour": "addons/website/static/src/js/tours/tour_utils.js#L359",
        "insert_snippet": "addons/website/static/src/js/tours/tour_utils.js#L260",
        "change_option": "addons/website/static/src/js/tours/tour_utils.js#L104",
        "tour_example": "addons/website/static/tests/tours/snippet_image_gallery.js#L5",
        "tour_launcher_example": "addons/website/tests/test_snippets.py#L54",
        "start_tour": "odoo/tests/common.py#L2230",
        "tour_skip": "odoo/tests/common.py#L1027",
        "shop_frontend": "addons/website_sale/__manifest__.py#L56",
        "shop_page": "addons/website_sale/views/templates.xml#L289",
        "shop_page_wrap": "addons/website_sale/views/templates.xml#L317",
        "shop_card": "addons/website_sale/views/templates.xml#L183",
        "shop_card_root": "addons/website_sale/views/templates.xml#L184",
        "shop_class_hook": "addons/website_sale/views/templates.xml#L443",
        "bs_radius": "addons/web/static/lib/bootstrap/scss/_variables.scss#L533",
        "bs_shadow": "addons/web/static/lib/bootstrap/scss/_variables.scss#L539",
    },
    18: {
        "manifest_frontend": "addons/website/__manifest__.py#L193",
        "manifest_primary": "addons/website/__manifest__.py#L238",
        "manifest_tests": "addons/website/__manifest__.py#L248",
        "manifest_editor": "addons/website/__manifest__.py#L311",
        "manifest_author": "odoo/modules/module.py#L47",
        "scaffold_author": "odoo/cli/templates/theme/__manifest__.py.template#L22",
        "palettes": "addons/website/static/src/scss/primary_variables.scss#L55",
        "palette_names": "addons/website/static/src/scss/primary_variables.scss#L2036",
        "values_palettes": "addons/website/static/src/scss/primary_variables.scss#L2204",
        "values_keys": "addons/website/static/src/scss/primary_variables.scss#L2161",
        "font_configs": "addons/website/static/src/scss/primary_variables.scss#L2264",
        "base_palette": "addons/web_editor/static/src/scss/web_editor.variables.scss#L287",
        "enterprise_color": "addons/web/static/src/scss/primary_variables.scss#L74",
        "odoo_module": "odoo/tools/js_transpiler.py#L688",
        "public_widget": "addons/web/static/src/legacy/js/public/public_widget.js#L438",
        "widget_registry": "addons/web/static/src/legacy/js/public/public_widget.js#L902",
        "widget_example": "addons/website/static/src/snippets/s_table_of_content/000.js#L252",
        "edit_mode_default": "addons/website/static/src/js/content/snippets.animation.js#L59",
        "edit_mode_flag": "addons/website/static/src/js/content/snippets.animation.js#L87",
        "edit_mode_filter": "addons/website/static/src/js/content/website_root.js#L90",
        "widgets_stop": "addons/website/static/src/components/wysiwyg_adapter/wysiwyg_adapter.js#L128",
        "snippet_options": "addons/website/views/snippets/snippets.xml#L684",
        "option_example": "addons/website/views/snippets/s_chart.xml#L22",
        "checkbox_widget": "addons/web_editor/static/src/js/editor/snippets.options.js#L895",
        "select_class": "addons/web_editor/static/src/js/editor/snippets.options.js#L3540",
        "option_js_exports": "addons/web_editor/static/src/js/editor/snippets.options.js#L10083",
        "option_lookup": "addons/web_editor/static/src/js/editor/snippets.editor.js#L829",
        "snippet_structure": "addons/website/views/snippets/snippets.xml#L42",
        "snippet_xpath": "addons/website/views/snippets/snippets.xml#L423",
        "snippet_group_intro": "addons/website/views/snippets/snippets.xml#L15",
        "snippet_compiler": "addons/web_editor/models/ir_qweb_fields.py#L79",
        "default_image": "addons/website/data/image_library.xml#L382",
        "layout": "addons/website/views/website_templates.xml#L39",
        "footer_custom": "addons/website/views/website_templates.xml#L1661",
        "header_top": "addons/web/views/webclient_templates.xml#L62",
        "footer_div": "addons/web/views/webclient_templates.xml#L71",
        "language_selector": "addons/portal/views/portal_templates.xml#L77",
        "pre_init": "odoo/modules/loading.py#L195",
        "post_init": "odoo/modules/loading.py#L248",
        "activate_lang": "odoo/addons/base/models/res_lang.py#L170",
        "website_langs": "addons/website/models/website.py#L124",
        "po_paths": "odoo/tools/translate.py#L1780",
        "source_key": "odoo/tools/translate.py#L1588",
        "load_terms": "odoo/addons/base/models/ir_module.py#L972",
        "tour_schema": "addons/web_tour/static/src/tour_service/tour_service.js#L46",
        "preview_tour": "addons/website/static/src/js/tours/tour_utils.js#L445",
        "insert_snippet": "addons/website/static/src/js/tours/tour_utils.js#L312",
        "change_option": "addons/website/static/src/js/tours/tour_utils.js#L114",
        "tour_launcher_example": "addons/website/tests/test_snippets.py#L59",
        "start_tour": "odoo/tests/common.py#L2514",
        "tour_skip": "odoo/tests/common.py#L1268",
        "shop_frontend": "addons/website_sale/__manifest__.py#L81",
        "shop_page": "addons/website_sale/views/templates.xml#L313",
        "shop_page_wrap": "addons/website_sale/views/templates.xml#L341",
        "shop_card": "addons/website_sale/views/templates.xml#L183",
        "shop_card_root": "addons/website_sale/views/templates.xml#L184",
        "shop_class_hook": "addons/website_sale/views/templates.xml#L245",
        "bs_radius": "addons/web/static/lib/bootstrap/scss/_variables.scss#L549",
        "bs_shadow": "addons/web/static/lib/bootstrap/scss/_variables.scss#L560",
    },
    19: {
        "manifest_frontend": "addons/website/__manifest__.py#L230",
        "manifest_primary": "addons/website/__manifest__.py#L291",
        "manifest_tests": "addons/website/__manifest__.py#L301",
        "manifest_editor": "addons/website/__manifest__.py#L447",
        "manifest_author": "odoo/modules/module.py#L430",
        "scaffold_author": "odoo/cli/templates/theme/__manifest__.py.template#L22",
        "palettes": "addons/website/static/src/scss/primary_variables.scss#L61",
        "palette_names": "addons/website/static/src/scss/primary_variables.scss#L2043",
        "values_palettes": "addons/website/static/src/scss/primary_variables.scss#L2212",
        "font_configs": "addons/website/static/src/scss/primary_variables.scss#L2273",
        "base_palette": "addons/html_editor/static/src/scss/html_editor.variables.scss#L119",
        "enterprise_color": "addons/web/static/src/scss/primary_variables.scss#L74",
        "interaction": "addons/web/static/src/public/interaction.js#L19",
        "interaction_registry": "addons/website/static/src/interactions/footer_slideout.js#L49",
        "option_component": "addons/html_builder/static/src/core/utils.js#L1111",
        "option_plugin": "addons/website/static/src/builder/plugins/options/faq_horizontal_option_plugin.js#L7",
        "option_reader": "addons/html_builder/static/src/core/builder_options_plugin.js#L148",
        "option_registry": "addons/website/static/src/builder/website_builder.js#L247",
        "class_action": "addons/html_builder/static/src/core/core_builder_action_plugin.js#L128",
        "checkbox_example": "addons/website/static/src/builder/plugins/options/accordion_option.xml#L23",
        "snippet_structure": "addons/website/views/snippets/snippets.xml#L41",
        "snippet_xpath": "addons/website/views/snippets/snippets.xml#L522",
        "snippet_group_intro": "addons/website/views/snippets/snippets.xml#L14",
        "snippet_compiler": "addons/html_editor/models/ir_qweb_fields.py#L84",
        "default_image": "addons/website/data/image_library.xml#L382",
        "layout": "addons/website/views/website_templates.xml#L81",
        "footer_custom": "addons/website/views/website_templates.xml#L1639",
        "header_top": "addons/web/views/webclient_templates.xml#L60",
        "footer_div": "addons/web/views/webclient_templates.xml#L69",
        "language_selector": "addons/portal/views/portal_templates.xml#L75",
        "pre_init": "odoo/modules/loading.py#L187",
        "post_init": "odoo/modules/loading.py#L245",
        "activate_lang": "odoo/addons/base/models/res_lang.py#L179",
        "website_langs": "addons/website/models/website.py#L125",
        "po_paths": "odoo/tools/translate.py#L1840",
        "source_key": "odoo/tools/translate.py#L1650",
        "load_terms": "odoo/addons/base/models/ir_module.py#L984",
        "tour_schema": "addons/web_tour/static/src/js/tour_service.js#L51",
        "preview_tour": "addons/website/static/src/js/tours/tour_utils.js#L541",
        "insert_snippet": "addons/website/static/src/js/tours/tour_utils.js#L392",
        "tour_launcher_example": "addons/website/tests/test_snippets.py#L61",
        "start_tour": "odoo/tests/common.py#L2590",
        "tour_skip": "odoo/tests/common.py#L1274",
        "shop_frontend": "addons/website_sale/__manifest__.py#L88",
        "shop_page": "addons/website_sale/views/templates.xml#L513",
        "shop_page_wrap": "addons/website_sale/views/templates.xml#L560",
        "shop_card": "addons/website_sale/views/product_tile_templates.xml#L7",
        "shop_card_root": "addons/website_sale/views/product_tile_templates.xml#L41",
        "shop_class_hook": "addons/website_sale/views/templates.xml#L2455",
        "bs_radius": "addons/web/static/lib/bootstrap/scss/_variables.scss#L549",
        "bs_shadow": "addons/web/static/lib/bootstrap/scss/_variables.scss#L560",
    },
    20: {
        "manifest_frontend": "addons/website/__manifest__.py#L286",
        "manifest_primary": "addons/website/__manifest__.py#L373",
        "manifest_tests": "addons/website/__manifest__.py#L383",
        "manifest_editor": "addons/website/__manifest__.py#L521",
        "manifest_author": "odoo/modules/module.py#L465",
        "scaffold_author": "odoo/cli/templates/theme/__manifest__.py.template#L22",
        "palettes": "addons/website/static/src/scss/primary_variables.scss#L72",
        "palette_names": "addons/website/static/src/scss/primary_variables.scss#L2064",
        "values_palettes": "addons/website/static/src/scss/primary_variables.scss#L2289",
        "font_configs": "addons/website/static/src/scss/primary_variables.scss#L2350",
        "base_palette": "addons/html_editor/static/src/scss/html_editor.variables.scss#L119",
        "enterprise_color": "addons/web/static/src/scss/primary_variables.scss#L105",
        "interaction": "addons/web/static/src/public/interaction.js#L19",
        "interaction_registry": "addons/website/static/src/interactions/footer_slideout.js#L49",
        "options_template": "addons/website/static/src/builder/website_options.xml#L4",
        "options_hook": "addons/website/static/src/builder/website_options.xml#L101",
        "option_xml_example": "addons/website/static/src/builder/plugins/options/faq_horizontal_option.xml#L17",
        "option_parser": "addons/html_builder/static/src/core/builder_options_plugin.js#L682",
        "option_checks": "addons/html_builder/static/src/core/builder_options_plugin.js#L742",
        "class_action": "addons/html_builder/static/src/core/core_builder_action_plugin.js#L134",
        "checkbox_example": "addons/website/static/src/builder/plugins/options/accordion_option.xml#L23",
        "snippet_structure": "addons/website/views/snippets/snippets.xml#L42",
        "snippet_xpath": "addons/website/views/snippets/snippets.xml#L663",
        "snippet_group_intro": "addons/website/views/snippets/snippets.xml#L15",
        "snippet_compiler": "addons/html_builder/models/ir_qweb.py#L21",
        "default_image": "addons/website/data/image_library.xml#L382",
        "layout": "addons/website/views/website_templates.xml#L81",
        "footer_custom": "addons/website/views/website_templates.xml#L1781",
        "header_top": "addons/web/views/webclient_templates.xml#L61",
        "footer_div": "addons/web/views/webclient_templates.xml#L70",
        "language_selector": "addons/portal/views/portal_templates.xml#L92",
        "pre_init": "odoo/modules/loading.py#L180",
        "post_init": "odoo/modules/loading.py#L241",
        "activate_lang": "odoo/addons/base/models/res_lang.py#L212",
        "website_langs": "addons/website/models/website.py#L129",
        "po_paths": "odoo/tools/translate.py#L2445",
        "source_key": "odoo/tools/translate.py#L2264",
        "load_terms": "odoo/addons/base/models/ir_module.py#L999",
        "tour_schema": "addons/web_tour/static/src/tour_plugin.js#L54",
        "preview_tour": "addons/website/static/src/js/tours/tour_utils.js#L474",
        "insert_snippet": "addons/website/static/src/js/tours/tour_utils.js#L334",
        "tour_launcher_example": "addons/website/tests/test_snippets.py#L63",
        "start_tour": "odoo/tests/common.py#L3004",
        "tour_skip": "odoo/tests/common.py#L1593",
        "shop_frontend": "addons/website_sale/__manifest__.py#L98",
        "shop_page": "addons/website_sale/templates/shop_page_templates.xml#L117",
        "shop_page_wrap": "addons/website_sale/templates/shop_page_templates.xml#L172",
        "shop_card": "addons/website_sale/templates/product_tile_templates.xml#L7",
        "shop_card_root": "addons/website_sale/templates/product_tile_templates.xml#L42",
        "shop_class_hook": "addons/website_sale/templates/shop_page_templates.xml#L1327",
        "bs_radius": "addons/web/static/lib/bootstrap/scss/_variables.scss#L549",
        "bs_shadow": "addons/web/static/lib/bootstrap/scss/_variables.scss#L560",
    },
}


def link(version, key):
    return f"{GH}/{version}.0/{_LINE[version][key]}"


# Arabic source text of the generated templates and its English translation (i18n/en.po).
# key: (Arabic, English)
TEXTS = {
    "hero_title": ("عنوان يعرّف بموقعك", "A headline that introduces your site"),
    "hero_lead": ("اكتب هنا جملة أو جملتين عمّا تقدّمه لزوّارك.",
                  "Write one or two sentences here about what you offer your visitors."),
    "contact_link": ("تواصل معنا", "Contact us"),
    "hero_image_alt": ("صورة توضيحية", "Illustration"),
    "snippet_name": ("قسم افتتاحي", "Intro section"),
    "footer_about_title": ("من نحن", "About us"),
    "footer_about_text": ("نص قصير عن الجهة يحرّره فريق الموقع من المحرّر.",
                          "A short text about the organisation, edited by the site team in the editor."),
    "footer_contact_title": ("تواصل", "Contact"),
    "option_label": ("خلفية ملوّنة", "Tinted background"),
}


def ar(key):
    return TEXTS[key][0]


# ------------------------------------------------------------------ entry point

def render(profile, ctx, shop=False):
    """Return {relative POSIX path: text} for a theme module.

    ctx keys: module, display_name, odoo ("19"), colors (5 hex values joined by ","),
    heading_font, body_font ("" when unset).
    """
    if profile not in PROFILE_ASSETS:
        raise ValueError(f"unknown profile: {profile!r}")
    names = _names(ctx)
    names["profile"] = profile
    names["shop"] = bool(shop)
    names["js_word"] = README_PARTS[profile]["js_word"]
    files = _render_common(names)
    files.update(_render_legacy(names) if profile == "legacy" else _render_builder(names))
    if shop:
        files.update(_render_shop(profile, names))
    return files


def _names(ctx):
    module = ctx["module"]
    parts = [p for p in module.split("_") if p]
    pascal = "".join(p[0].upper() + p[1:] for p in parts)
    colors = [c.strip() for c in ctx["colors"].split(",")]
    if len(colors) != 5:
        raise ValueError("colors must hold 5 hex values")
    return {
        "module": module,
        "display": ctx["display_name"],
        "v": int(ctx["odoo"]),
        "colors": colors,
        "heading_font": ctx.get("heading_font") or "",
        "body_font": ctx.get("body_font") or "",
        "pascal": pascal,
        "camel": pascal[0].lower() + pascal[1:],
        "option_tag": "_".join(parts) + "_hero_option",
        "snippet": f"s_{module}_hero",
        "prefix": f"o_{module}",
        "tour": f"{module}_editor",
    }


def _t(text, names, **extra):
    """string.Template substitution: $name placeholders, $$ for a literal $ (SCSS variables)."""
    v = names["v"]
    values = {k: val for k, val in names.items() if isinstance(val, str)}
    values.update({"odoo": str(v)}, **extra)
    values.update({f"L_{k}": link(v, k) for k in _LINE[v]})
    return Template(text).substitute(values)


# ------------------------------------------------------------------ manifest

def _frontend_assets(n):
    """Site styles and public JavaScript, SCSS in layer order (shop.scss with --shop)."""
    m = n["module"]
    layers = ["tokens", "typography", "components", "layout"] + (["shop"] if n["shop"] else [])
    return [
        *[f"{m}/static/src/scss/{layer}.scss" for layer in layers],
        f"{m}/static/src/snippets/**/*.scss",
        f"{m}/static/src/snippets/**/*.js",
    ]


def _builder_assets(n):
    m = n["module"]
    return {
        # site styles and public JavaScript, SCSS in layer order
        "web.assets_frontend": _frontend_assets(n),
        # palette and fonts, edited from the Theme tab
        "web._assets_primary_variables": [f"{m}/static/src/scss/primary_variables.scss"],
        # editor option code (19.0/20.0 builder)
        "website.website_builder_assets": [f"{m}/static/src/website_builder/**/*"],
        # tours
        "web.assets_tests": [f"{m}/static/tests/tours/**/*"],
    }


def _legacy_assets(n):
    m = n["module"]
    return {
        # site styles and public JavaScript, SCSS in layer order
        "web.assets_frontend": _frontend_assets(n),
        # palette and fonts, edited from the Theme tab
        "web._assets_primary_variables": [f"{m}/static/src/scss/primary_variables.scss"],
        # editor option code (17.0/18.0 web_editor), outside snippets/ so the site never loads it
        "website.assets_wysiwyg": [f"{m}/static/src/editor/**/*"],
        # tours
        "web.assets_tests": [f"{m}/static/tests/tours/**/*"],
    }


PROFILE_ASSETS = {"legacy": _legacy_assets, "builder": _builder_assets}


def _data_files(n):
    """Manifest 'data': layout (and the shop hooks), each snippet (and its 17.0/18.0 option view),
    then snippets.xml."""
    s = n["snippet"]
    data = ["views/layout.xml"] + (["views/shop.xml"] if n["shop"] else []) + [f"views/snippets/{s}.xml"]
    if n["profile"] == "legacy":
        data.append(f"views/snippets/{s}_options.xml")
    data.append("views/snippets/snippets.xml")
    return data


def _manifest(n, assets):
    data = _data_files(n)
    depends = ["website", "website_sale"] if n["shop"] else ["website"]
    lines = [
        "# Manifest of a website theme module (generated by UI UX Pro Max odoo_theme.py).",
        f"# Bundles: {link(n['v'], 'manifest_frontend')}",
        f"#          {link(n['v'], 'manifest_primary')}",
        f"#          {link(n['v'], 'manifest_editor')}",
        f"#          {link(n['v'], 'manifest_tests')}",
        "# Bump 'version' on every change you deploy: Odoo.sh updates a module only when it grows.",
        "{",
        f"    'name': {n['display']!r},",
        "    'summary': 'Website theme built inside Odoo and edited from the website editor',",
        f"    'version': '{n['v']}.0.1.0.0',",
        "    'category': 'Website/Website',",
        "    # Without an author Odoo logs a warning (19.0, 20.0) or credits the module to Odoo S.A.",
        f"    # (17.0, 18.0): {link(n['v'], 'manifest_author')}",
        f"    # Same placeholder as Odoo's own theme scaffold: {link(n['v'], 'scaffold_author')}",
        "    'author': 'My Company',  # set your company",
        "    'license': 'LGPL-3',",
        f"    'depends': {depends!r},",
        "    # views before the templates that call them: layout, each snippet, then snippets.xml",
        "    'data': [",
        *[f"        {rel!r}," for rel in data],
        "    ],",
        "    'assets': {",
    ]
    for bundle, files in assets.items():
        lines.append(f"        {bundle!r}: [")
        lines.extend(f"            {f!r}," for f in files)
        lines.append("        ],")
    lines += [
        "    },",
        "    'pre_init_hook': 'pre_init_hook',",
        "    'post_init_hook': 'post_init_hook',",
        "    'installable': True,",
        "}",
        "",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ files shared by every profile

INIT_PY = '''\
from . import hooks
from .hooks import post_init_hook, pre_init_hook
'''

HOOKS_PY = '''\
"""Install hooks of $module. Arabic is the source language of the templates.

The XML templates hold Arabic text. i18n/ar.po maps each text to itself and i18n/en.po holds the
English. Odoo loads the .po file of every active language after the data files
($L_load_terms), reading i18n/ar.po for ar_001 and i18n/en.po for en_US
($L_po_paths), and translates from the text stored in the view
($L_source_key). So Arabic must be active before the data loads: the
pre_init_hook activates it, and Odoo then keeps the Arabic text under ar_001 while en.po puts the
English under en_US. Hooks are called with env: $L_pre_init,
$L_post_init.
"""

SOURCE_LANG = "ar_001"
SITE_LANGS = ("ar_001", "en_US")


def pre_init_hook(env):
$activate_langs


def post_init_hook(env):
    # Offer both languages on every website: $L_website_langs
    langs = env["res.lang"].search([("code", "in", SITE_LANGS)])
    for website in env["website"].search([]):
        website.language_ids = website.language_ids | langs
'''

# Body of pre_init_hook. res.lang._activate_and_install_lang exists from 18.0; on 17.0 the same
# effect (unarchive, then load the translations of the installed modules) is toggle_active.
ACTIVATE_LANGS = {
    "install": '''\
    # _activate_and_install_lang also loads the translations of the installed modules:
    # $L_activate_lang
    for code in SITE_LANGS:
        env["res.lang"]._activate_and_install_lang(code)''',
    "toggle": '''\
    # Odoo 17.0 has no _activate_and_install_lang (added in 18.0). toggle_active unarchives the
    # languages and loads the translations of the installed modules: $L_activate_lang
    langs = env["res.lang"].with_context(active_test=False).search([("code", "in", SITE_LANGS)])
    langs.filtered(lambda lang: not lang.active).toggle_active()''',
}

TOKENS_SCSS = '''\
// Design tokens of $module. They read Odoo's palette (o-color) and Bootstrap variables, so a
// change in the Theme tab of the website editor reaches every snippet. Brand colours live in
// primary_variables.scss only. o-color(): $styles_link
:root {
    --$module-radius: #{$$border-radius-lg};
    --$module-tint: #{rgba(o-color('o-color-1'), .08)};
    --$module-rule: #{rgba(o-color('o-color-5'), .12)};
}
'''

TYPOGRAPHY_SCSS = '''\
// Type of $module. Fonts come from the Theme tab (primary_variables.scss seeds them).
// Never set letter-spacing on Arabic text: it breaks the joined letters. Scope any tracking to
// English with :lang(en).
html[lang^="ar"] {
    h1, h2, h3, h4 {
        // Arabic glyphs are taller than Latin ones at the same size.
        line-height: 1.4;
    }
}
'''

COMPONENTS_SCSS = '''\
// Shared components of $module. Keep a visible focus style: never remove the outline.
a:focus-visible,
.btn:focus-visible {
    outline: 2px solid o-color('o-color-1');
    outline-offset: 2px;
}
'''

LAYOUT_SCSS = '''\
// Header and footer of $module (views/layout.xml). Logical properties only, so one stylesheet
// serves right-to-left and left-to-right pages.
.${prefix}_header {
    border-block-end: 1px solid var(--$module-rule);
}

.${prefix}_footer_lang {
    padding-block: $$spacer;
    text-align: start;
}
'''

HERO_SCSS = '''\
// Example snippet $snippet. The editor option only toggles .${prefix}_hero_tinted;
// its look lives here.
.$snippet {
    &.${prefix}_hero_tinted {
        background-color: var(--$module-tint);
    }

    // No width/height attributes on the <img>: reserve the space here.
    .${snippet}_img {
        inline-size: 100%;
        aspect-ratio: unquote("4 / 3");
        object-fit: cover;
        border-radius: var(--$module-radius);
    }

    // Reveal on scroll, driven by hero.js. Without the $js_word (editor, no JavaScript)
    // the content stays visible.
    &.${prefix}_hero_ready .${snippet}_content {
        transition: opacity .6s ease, transform .6s ease;
    }

    &.${prefix}_hero_ready:not(.${prefix}_hero_visible) .${snippet}_content {
        opacity: 0;
        transform: translateY(1rem);
    }

    @media (prefers-reduced-motion: reduce) {
        &.${prefix}_hero_ready .${snippet}_content {
            opacity: 1;
            transform: none;
            transition: none;
        }
    }
}
'''


def _primary_variables(n):
    m, v = n["module"], n["v"]
    palette = f"{m}-1"
    out = [
        f"// Palette and fonts of {m}: the only file with brand colours. The theme depends on website,",
        "// so this file loads after website's own primary_variables.scss and its assignments win.",
        "// The client changes these values from the Theme tab of the website editor.",
        f"// Palettes: {link(v, 'palettes')}",
        f"// Names the Theme tab offers: {link(v, 'palette_names')}",
        f"// Default values of a new website: {link(v, 'values_palettes')}",
        "// Without --colors the generator seeds Odoo's own default palette 'base-1':",
        f"//     {link(v, 'base_palette')}",
        f"//     colour 1 = $o-enterprise-color: {link(v, 'enterprise_color')}",
        "",
        "$o-color-palettes: map-merge($o-color-palettes, (",
        f"    '{palette}': (",
        *[f"        'o-color-{i}': {color}," for i, color in enumerate(n["colors"], 1)],
        "    ),",
        "));",
        f"$o-selected-color-palettes-names: append($o-selected-color-palettes-names, '{palette}');",
        "",
    ]
    fonts = [f for f in (n["body_font"], n["heading_font"]) if f]
    if fonts:
        out += [f"// Google Fonts, same shape as website's own entries: {link(v, 'font_configs')}",
                "$o-theme-font-configs: map-merge($o-theme-font-configs, ("]
        for font in dict.fromkeys(fonts):
            out += [f"    '{font}': (",
                    f"        'family': ('{font}', sans-serif),",
                    f"        'url': '{font.replace(' ', '+')}:300,300i,400,400i,700,700i',",
                    "    ),"]
        out += ["));", ""]
    values = [f"        'color-palettes-name': '{palette}',"]
    if n["body_font"]:
        values.append(f"        'font': '{n['body_font']}',")
    if n["heading_font"]:
        values.append(f"        'headings-font': '{n['heading_font']}',")
        if v >= 19:  # a website value from 19.0 only
            values.append(f"        'default-headings-font': '{n['heading_font']}',")
    if v < 19:
        out.append(f"// Website value keys on {v}.0 ('font', 'headings-font'): {link(v, 'values_keys')}")
    out += [
        "// Keep website's defaults and start a new website on this palette (and fonts).",
        "$o-website-values-palettes: (",
        "    map-merge(nth($o-website-values-palettes, 1), (",
        *values,
        "    )),",
        ");",
        "",
    ]
    return "\n".join(out)


def _layout_xml(n):
    d = n["display"]
    return _t('''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Header, footer and language selector of $module. Odoo owns the shell: these views extend it,
    so the header and footer pickers of the editor keep working.
    website.layout: $L_layout
    <header id="top"> and <div id="footer">: $L_header_top
        $L_footer_div
    Default footer (website.footer_custom): $L_footer_custom
    Language selector (portal.language_selector): $L_language_selector
-->
<odoo>

<template id="header" inherit_id="website.layout" name=$header_name>
    <xpath expr="//header[@id='top']" position="attributes">
        <attribute name="t-attf-class" add="${prefix}_header" separator=" "/>
    </xpath>
</template>

<template id="footer" inherit_id="website.footer_custom" name=$footer_name>
    <xpath expr="//div[@id='footer']" position="replace">
        <div id="footer" class="oe_structure oe_structure_solo ${prefix}_footer" t-ignore="true" t-if="not no_footer">
            <section class="s_text_block pt40 pb40" data-snippet="s_text_block" data-name="Text">
                <div class="container">
                    <div class="row">
                        <div class="col-lg-6">
                            <h5>$footer_about_title</h5>
                            <p>$footer_about_text</p>
                        </div>
                        <div class="col-lg-6">
                            <h5>$footer_contact_title</h5>
                            <ul class="list-unstyled">
                                <li><a href="/contactus">$contact_link</a></li>
                            </ul>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    </xpath>
</template>

<template id="footer_language_selector" inherit_id="website.layout" name=$lang_name>
    <xpath expr="//div[@id='footer']" position="after">
        <div class="container ${prefix}_footer_lang">
            <t t-call="portal.language_selector">
                <t t-set="_div_classes" t-value="'dropup'"/>
            </t>
        </div>
    </xpath>
</template>

</odoo>
''', n, header_name=quoteattr(f"{d}: header"), footer_name=quoteattr(f"{d}: footer"),
        lang_name=quoteattr(f"{d}: footer language selector"), **_xml_texts())


def _xml_texts():
    return {key: escape(text[0]) for key, text in TEXTS.items()}


def _hero_xml(n):
    return _t('''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Example snippet $snippet: copy this file, its SCSS and its $js_word to make more.
    The text is the Arabic source; i18n/en.po holds the English.
    No width/height on <img>: hero.scss reserves the space with aspect-ratio.
    Image record website.s_text_image_default_image: $L_default_image
-->
<odoo>

<template id="$snippet" name="$snippet_name">
    <section class="$snippet pt80 pb80">
        <div class="container">
            <div class="row align-items-center">
                <div class="col-lg-6 ${snippet}_content">
                    <h1 class="${snippet}_title">$hero_title</h1>
                    <p class="lead">$hero_lead</p>
                    <a href="/contactus" class="btn btn-primary">$contact_link</a>
                </div>
                <div class="col-lg-6">
                    <img src="/web/image/website.s_text_image_default_image" class="img img-fluid ${snippet}_img" alt="$hero_image_alt"/>
                </div>
            </div>
        </div>
    </section>
</template>

</odoo>
''', n, **_xml_texts())


SNIPPETS_17_XML = '''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Registration of the snippets of $module in the Insert-block panel (Odoo 17.0).
    Inherit website.snippets and add into the body of the snippet_structure panel:
        $L_snippet_structure
        (website's own xpath into a panel body: $L_snippet_xpath)
    17.0 has no snippet groups: the panel shows each block with its t-thumbnail image.
    t-snippet compiler: $L_snippet_compiler
        t-thumbnail: $L_snippet_thumbnail
    Load this file after every snippet file it calls (manifest 'data' order).
-->
<odoo>

<template id="snippets" inherit_id="website.snippets" name=$snippets_name>
    <xpath expr="//div[@id='snippet_structure']/div[hasclass('o_panel_body')]" position="inside">
        <t t-snippet="$module.$snippet" string="$snippet_name" t-thumbnail="/$module/static/src/img/snippets_thumbs/$snippet.svg"/>
    </xpath>
</template>

</odoo>
'''


def _snippets_xml(n):
    if n["v"] == 17:
        return _t(SNIPPETS_17_XML, n, snippets_name=quoteattr(f"{n['display']}: snippets"), **_xml_texts())
    return _t('''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Registration of the snippets of $module in the Insert-block panel.
    Inherit website.snippets and add into snippet_structure: $L_snippet_structure
        (website's own xpath: $L_snippet_xpath)
    group must name a snippet-group ("intro": $L_snippet_group_intro)
    t-snippet compiler: $L_snippet_compiler
    Load this file after every snippet file it calls (manifest 'data' order).
-->
<odoo>

<template id="snippets" inherit_id="website.snippets" name=$snippets_name>
    <xpath expr="//snippets[@id='snippet_structure']" position="inside">
        <t t-snippet="$module.$snippet" string="$snippet_name" group="intro"/>
    </xpath>
</template>

</odoo>
''', n, snippets_name=quoteattr(f"{n['display']}: snippets"), **_xml_texts())


HERO_JS = '''\
/**
 * Interaction of $snippet: reveals the content when the snippet scrolls into view.
 * The effect lives in hero.scss; this file only sets two classes, and the framework removes them
 * when the interaction stops (edit mode), so saved pages stay clean.
 * Interaction class: $L_interaction
 * Registry: $L_interaction_registry
 */
import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

export class ${pascal}Hero extends Interaction {
    static selector = ".$snippet";
    dynamicContent = {
        _root: {
            "t-att-class": () => ({
                ${prefix}_hero_ready: true,
                ${prefix}_hero_visible: this.isVisible,
            }),
        },
    };

    setup() {
        this.isVisible = false;
        const observer = new IntersectionObserver((entries) => {
            if (entries.some((entry) => entry.isIntersecting)) {
                this.isVisible = true;
                observer.disconnect();
                this.updateContent();
            }
        });
        observer.observe(this.el);
        this.registerCleanup(() => observer.disconnect());
    }
}

registry.category("public.interactions").add("$module.hero", ${pascal}Hero);
'''


# ------------------------------------------------------------------ i18n

def _po_occurrences(n):
    """{msgid: [occurrence, ...]} in a stable order: view terms, then the editor option label.

    The option label is a view term of the option view on 17.0/18.0 (XML in website.snippet_options)
    and a code term of the OWL option template on 19.0/20.0.
    """
    m, s = n["module"], n["snippet"]
    view = "model_terms:ir.ui.view,arch_db:"
    if n["profile"] == "legacy":
        option = f"{view}{m}.{s}_options"
    else:
        option = f"code:addons/{m}/static/src/website_builder/hero_option.xml:0"
    terms = [
        ("hero_title", f"{view}{m}.{s}"),
        ("hero_lead", f"{view}{m}.{s}"),
        ("contact_link", f"{view}{m}.{s}"),
        ("hero_image_alt", f"{view}{m}.{s}"),
        ("snippet_name", f"{view}{m}.snippets"),
        ("footer_about_title", f"{view}{m}.footer"),
        ("footer_about_text", f"{view}{m}.footer"),
        ("footer_contact_title", f"{view}{m}.footer"),
        ("contact_link", f"{view}{m}.footer"),
        ("option_label", option),
    ]
    out = {}
    for key, occurrence in terms:
        out.setdefault(key, []).append(occurrence)
    return out


def _po_quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _po(n, lang):
    english = lang == "en"
    lines = [
        f"# Translation of the {n['module']} theme. Arabic is the source language:",
        "# ar.po maps each Arabic text to itself, en.po holds the English. Do not add a .pot file:",
        "# Odoo merges it into every .po and drops entries it lacks.",
        "# Change the XML text and both .po files together.",
        'msgid ""',
        'msgstr ""',
        f'"Project-Id-Version: Odoo Server {n["v"]}.0\\n"',
        '"MIME-Version: 1.0\\n"',
        '"Content-Type: text/plain; charset=UTF-8\\n"',
        '"Content-Transfer-Encoding: \\n"',
        f'"Language: {lang}\\n"',
        '"Plural-Forms: \\n"',
        "",
    ]
    for key, occurrences in _po_occurrences(n).items():
        arabic, translation = TEXTS[key]
        lines.append(f"#. module: {n['module']}")
        if occurrences[0].startswith("code:"):
            lines.append("#. odoo-javascript")
        lines.extend(f"#: {occ}" for occ in occurrences)
        lines.append(f"msgid {_po_quote(arabic)}")
        lines.append(f"msgstr {_po_quote(translation if english else arabic)}")
        lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------ module tests

TESTS_INIT_PY = '''\
from . import test_guards
from . import test_install
from . import test_tour
'''

TEST_INSTALL_PY = '''\
"""Checks that need a database. Run on a test database and port, never on the live service:
odoo-bin -d <test_db> --http-port <port> -i $module --test-enable --test-tags /$module --stop-after-init
"""
from odoo.tests.common import TransactionCase, tagged

ARABIC_TITLE = "$hero_title"
ENGLISH_TITLE = "$hero_title_en"


@tagged("post_install", "-at_install")
class TestInstall(TransactionCase):
    def test_languages_are_active_on_every_website(self):
        codes = {"ar_001", "en_US"}
        active = set(self.env["res.lang"].search([("code", "in", list(codes))]).mapped("code"))
        self.assertEqual(active, codes)
        for website in self.env["website"].search([]):
            self.assertLessEqual(codes, set(website.language_ids.mapped("code")), website.name)

    def test_snippet_renders_without_a_request(self):
        # The Insert-block panel renders every snippet outside a website request.
        html = str(self.env["ir.qweb"]._render("$module.$snippet"))
        self.assertIn("$snippet", html)

    def test_arabic_source_is_kept(self):
        # Arabic text stays under ar_001 and en.po fills en_US (see hooks.py).
        view = self.env.ref("$module.$snippet")
        self.assertIn(ARABIC_TITLE, view.with_context(lang="ar_001").arch_db)
        self.assertIn(ENGLISH_TITLE, view.with_context(lang="en_US").arch_db)
'''

TEST_TOUR_PY = '''\
"""Launches the editor tour static/tests/tours/$tour.js.
start_tour: $L_start_tour
Odoo drives Chrome through the websocket-client package. Without it this test is skipped with
the reason below, as Odoo's own start_tour does ($L_tour_skip):
check the skipped tests of a run, and install websocket-client on the test server to run the tour.
"""
import unittest

from odoo.tests.common import HttpCase, tagged

try:
    import websocket  # noqa: F401  (Odoo drives Chrome through it)
except ImportError:
    websocket = None


@tagged("post_install", "-at_install")
class TestEditorTour(HttpCase):
    def test_editor_tour(self):
        if websocket is None:
            raise unittest.SkipTest("websocket-client not installed; tour not run")
        # Same launch as website's own tests: $L_tour_launcher_example
        self.start_tour(self.env["website"].get_client_action_url($launcher_args), '$tour', login="admin")
'''

TEST_GUARDS_PY = r'''"""Static guards for the UI UX Pro Max Odoo rules a file scan can prove:
1 no letter-spacing on Arabic text, 2 no width/height on <img> in views, 3 logical CSS only,
4 keep a visible focus outline, 7 no .pot next to en.po (Arabic is the source language).

Self-contained on purpose: an installed module cannot import the skill's scripts. Keep these
checks in step with the rules (and the skill's odoo_check.py) when they change.
"""
import re
from pathlib import Path

from odoo.tests.common import BaseCase, tagged

MODULE_DIR = Path(__file__).resolve().parents[1]
# Vendored files under static/lib are checked too, as odoo_check.py does.
SKIPPED_DIRS = {"tests", "node_modules"}

XML_COMMENT = re.compile(r"<!--.*?-->", re.S)
# A declaration starts after "{", ";" or the "}" that closes a nested block.
DECLARATION = re.compile(r"(?:^|[{;}])\s*([a-z-]+)\s*:\s*([^;{}]*)")
IMPORTANT = re.compile(r"\s*!important\s*$", re.I)
ZERO = re.compile(r"^([+-]?0*\.?0+(px|em|rem|%)?|normal|inherit|initial|unset)$", re.I)
ENGLISH_SCOPE = re.compile(r""":lang\(\s*["']?en|\[lang\^?=\s*["']?en""")
NEGATED = re.compile(r":not\((?:[^()]|\([^()]*\))*\)")
PHYSICAL = re.compile(r"^(margin-(left|right)|padding-(left|right)|border-(left|right)(-[a-z]+)*|left|right)$")
IMG_TAG = re.compile(r"""<img\b(?:"[^"]*"|'[^']*'|[^>"'])*>""", re.S)
QUOTED = re.compile(r""""[^"]*"|'[^']*'""")
# width= or height= as an attribute name; quoted attribute values are blanked first.
SIZE_ATTR = re.compile(r"(?<![\w:.-])(width|height)\s*=")


def _blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def _strip_comments(text, line_comments):
    """Blank out /* */ comments (and // comments in SCSS), keeping every newline.

    Quoted strings and url(...) bodies are copied as they are, so a "//" or "/*" inside them
    never starts a comment (the same scan as odoo_check.py).
    """
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in "\"'`":
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
        elif ch == "u" and text[i:i + 4].lower() == "url(" and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] in "-_")):
            j = text.find(")", i)
            j = n - 1 if j < 0 else j
            out.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif line_comments and text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _line(text, pos):
    return text.count("\n", 0, pos) + 1


def _selectors(text, pos):
    """Selectors of the blocks that enclose pos, outermost first."""
    stack, start = [], 0
    for i, ch in enumerate(text[:pos]):
        if ch == "{":
            stack.append(text[start:i].strip())
            start = i + 1
        elif ch == "}":
            if stack:
                stack.pop()
            start = i + 1
        elif ch == ";":
            start = i + 1
    return stack


def _files(root, suffixes):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_file() and path.suffix in suffixes and not SKIPPED_DIRS & set(rel.parts[:-1]):
            yield rel.as_posix(), path.read_text(encoding="utf-8")


def find_violations(root=MODULE_DIR):
    """Return [(rule, "path:line: message")] for the module at root."""
    root = Path(root)
    found = []
    for rel, text in _files(root, {".scss", ".css"}):
        text = _strip_comments(text, rel.endswith(".scss"))
        for m in DECLARATION.finditer(text):
            prop = m.group(1).lower()
            value = IMPORTANT.sub("", m.group(2).strip()).lower()
            where = f"{rel}:{_line(text, m.start(1))}"
            if prop == "letter-spacing" and not ZERO.match(value):
                if not any(ENGLISH_SCOPE.search(NEGATED.sub("", s)) for s in _selectors(text, m.start(1))):
                    found.append((1, f"{where}: letter-spacing outside an English scope (:lang(en))"))
            if PHYSICAL.match(prop) or (prop in ("float", "text-align") and value in ("left", "right")):
                found.append((3, f"{where}: physical CSS ({prop}); use a logical property"))
            if prop == "outline" and re.fullmatch(r"none|0(px)?(\s+none)?", value):
                found.append((4, f"{where}: outline removed; keep a visible focus style"))
    for rel, text in _files(root, {".xml"}):
        if not rel.startswith("views/"):
            continue
        text = XML_COMMENT.sub(_blank, text)
        for m in IMG_TAG.finditer(text):
            if SIZE_ATTR.search(QUOTED.sub(_blank, m.group(0))):
                found.append((2, f"{rel}:{_line(text, m.start())}: <img> with width/height; size it in CSS"))
    i18n = root / "i18n"
    if (i18n / "en.po").is_file():
        for pot in sorted(i18n.glob("*.pot")):
            found.append((7, f"i18n/{pot.name}:1: .pot file next to en.po; ship ar.po and en.po only"))
    return found


@tagged("post_install", "-at_install")
class TestGuards(BaseCase):
    def test_module_follows_the_rules(self):
        violations = find_violations()
        self.assertFalse(violations, "\n".join(message for _, message in violations))
'''

README_MD = '''\
# $display

Odoo $odoo.0 website theme module `$module`, generated by UI UX Pro Max (`odoo_theme.py`).
The site is built inside Odoo: the client's team edits text, images, blocks, colours and fonts
from the website editor.

## What is inside

- `views/layout.xml`: header class, footer content and a footer language selector. They extend
  Odoo's layout, so the editor's header and footer pickers keep working.
- `views/snippets/$snippet.xml`: one complete example block. Copy it (template, SCSS,
  $js_word, option, `.po` entries) to make more, and register each in `views/snippets/snippets.xml`.
- `static/src/scss/primary_variables.scss`: the palette and fonts, plugged into Odoo's Theme tab.
  It is the only file with brand colours; every other style reads Odoo's variables.
- `static/src/scss/`: tokens, typography, components, layout, loaded in that order, then the
  snippet styles.
- `static/src/snippets/$snippet/hero.js`: the $js_word of the example block.
  $js_note
$option_item$shop_item
- `i18n/`: Arabic is the source language. `ar.po` maps each Arabic text to itself, `en.po` holds
  the English. Do not add a `.pot` file. `hooks.py` activates Arabic before the data loads.
- `tests/`: install checks, static rule guards and the editor tour launcher.
- `tools/audit.md`: decision log.

## Rules

- An editor option writes only a class or a `data-*` attribute; the effect lives in SCSS or the
  $js_word.
- No `width`/`height` attributes on snippet `<img>`; no `letter-spacing` on Arabic text; logical
  CSS properties only (`margin-inline-start`, `text-align: start`).
- Change the XML text and both `.po` files in the same commit.

## Develop and test

Use a separate database and HTTP port, never the live service:

```
odoo-bin -d <test_db> --http-port <port> -i $module --test-enable --test-tags /$module --stop-after-init
```

The editor tour needs Chrome and the Python package `websocket-client` on the test server.
Without the package `tests/test_tour.py` is skipped ("websocket-client not installed; tour not
run"), so check the skipped tests of a run. Restart Odoo after adding an asset file or changing
Python, and bump `version` in `__manifest__.py` for every deploy.
'''

# README parts that differ per profile.
README_PARTS = {
    "legacy": {
        "js_word": "public widget",
        "js_note": "A `publicWidget`: it sets two classes for the reveal effect, does not run in the\n"
                   "  editor and removes its classes when the editor stops it.",
        "option_item": "- `views/snippets/${snippet}_options.xml` and `static/src/editor/hero_option.js`: the editor\n"
                       "  option of the example block, an XML option in `website.snippet_options` and its option\n"
                       "  class in `website.assets_wysiwyg`. It toggles one class; the effect lives in `hero.scss`.\n"
                       "  Odoo $odoo.0 uses the `web_editor` editor: do not copy these files into a 19.0 or 20.0 module.",
    },
    "builder": {
        "js_word": "interaction",
        "js_note": "An `Interaction`: it sets two classes for the reveal effect and does not run in\n"
                   "  the editor.",
        "option_item": "- `static/src/website_builder/`: the editor option of the example block. It toggles one class;\n"
                       "  the effect lives in `hero.scss`.$option_note",
    },
}

README_SHOP_ITEM = """
- `views/shop.xml` and `static/src/scss/shop.scss` (`--shop`): the module depends on
  `website_sale`. Two inherits only add a class, to the shop page (`website_sale.products`) and to
  each product card (`website_sale.products_item`); `shop.scss` styles them."""

AUDIT_MD = '''\
# Decision log

One entry per fix: the report, the cause, the decision, how it was checked.
'''


# Arguments of website.get_client_action_url() in tests/test_tour.py, as website's own tests launch
# a preview tour on each version (_LINE[v]["tour_launcher_example"]).
TOUR_LAUNCHER_ARGS = {17: '"/"', 18: '"/"', 19: '"/"', 20: '"/", True'}


def _readme(n):
    part = README_PARTS[n["profile"]]
    option_note = BUILDER_OPTION_NOTE.get(n["v"], "")
    return _t(README_MD, n, js_note=part["js_note"],
              option_item=_t(part["option_item"], n, option_note=option_note),
              shop_item=README_SHOP_ITEM if n["shop"] else "")


def _render_common(n):
    """Files that every profile writes the same way (version-specific links aside)."""
    s = n["snippet"]
    styles_link = THEMING_STYLES.format(v=n["v"])
    activate = ACTIVATE_LANGS["toggle" if n["v"] == 17 else "install"]
    return {
        "__init__.py": INIT_PY,
        "__manifest__.py": _manifest(n, PROFILE_ASSETS[n["profile"]](n)),
        "hooks.py": _t(HOOKS_PY, n, activate_langs=_t(activate, n)),
        "views/layout.xml": _layout_xml(n),
        f"views/snippets/{s}.xml": _hero_xml(n),
        "views/snippets/snippets.xml": _snippets_xml(n),
        "static/src/scss/primary_variables.scss": _primary_variables(n),
        "static/src/scss/tokens.scss": _t(TOKENS_SCSS, n, styles_link=styles_link),
        "static/src/scss/typography.scss": _t(TYPOGRAPHY_SCSS, n),
        "static/src/scss/components.scss": _t(COMPONENTS_SCSS, n),
        "static/src/scss/layout.scss": _t(LAYOUT_SCSS, n),
        f"static/src/snippets/{s}/hero.scss": _t(HERO_SCSS, n),
        "i18n/ar.po": _po(n, "ar"),
        "i18n/en.po": _po(n, "en"),
        "tests/__init__.py": TESTS_INIT_PY,
        "tests/test_install.py": _t(TEST_INSTALL_PY, n, hero_title=ar("hero_title"),
                                    hero_title_en=TEXTS["hero_title"][1]),
        "tests/test_guards.py": TEST_GUARDS_PY,
        "tests/test_tour.py": _t(TEST_TOUR_PY, n, launcher_args=TOUR_LAUNCHER_ARGS[n["v"]]),
        "README.md": _readme(n),
        "tools/audit.md": AUDIT_MD,
    }


# ------------------------------------------------------------------ builder profile (19.0, 20.0)

OPTION_TEMPLATE_XML = '''\
<t t-name="$module.HeroOption">
    <BuilderRow label.translate="$option_label">
        <BuilderCheckbox classAction="'${prefix}_hero_tinted'"/>
    </BuilderRow>
</t>
'''

OPTION_19_XML = '''\
<?xml version="1.0" encoding="UTF-8"?>
<!--
    Editor option of $snippet (Odoo 19.0): an OWL template, listed by the plugin class in
    hero_option.js. It writes one class; hero.scss holds the effect.
    classAction: $L_class_action
    BuilderCheckbox with classAction: $L_checkbox_example
-->
<templates xml:space="preserve">

$option_template
</templates>
'''

OPTION_19_JS = '''\
/**
 * Editor option of $snippet (Odoo 19.0). On 19.0 an option is a BaseOptionComponent class
 * listed in the builder_options resource of a Plugin added to the "website-plugins" registry.
 * Do not copy this file into a 20.0 module: 20.0 declares options in XML.
 * BaseOptionComponent: $L_option_component
 * Example plugin: $L_option_plugin
 * Read by the builder: $L_option_reader
 * Plugin registry: $L_option_registry
 */
import { BaseOptionComponent } from "@html_builder/core/utils";
import { Plugin } from "@html_editor/plugin";
import { registry } from "@web/core/registry";

export class ${pascal}HeroOption extends BaseOptionComponent {
    static template = "$module.HeroOption";
    static selector = ".$snippet";
}

class ${pascal}HeroOptionPlugin extends Plugin {
    static id = "${camel}HeroOption";
    resources = {
        builder_options: [${pascal}HeroOption],
    };
}

registry.category("website-plugins").add(${pascal}HeroOptionPlugin.id, ${pascal}HeroOptionPlugin);
'''

OPTION_20_XML = '''\
<?xml version="1.0" encoding="UTF-8"?>
<!--
    Editor option of $snippet (Odoo 20.0). On 20.0 an option is an element inside the
    website.BuilderOptions template; with no JS class registered for the element, the template
    and selector attributes are required. It writes one class; hero.scss holds the effect.
    website.BuilderOptions: $L_options_template
    snippet_specific_options hook: $L_options_hook
    Example: $L_option_xml_example
    Parser and checks: $L_option_parser
        $L_option_checks
    classAction: $L_class_action
-->
<templates xml:space="preserve">

$option_template
<t t-inherit="website.BuilderOptions" t-inherit-mode="extension">
    <xpath expr="//t[@id='snippet_specific_options']" position="after">
        <$option_tag template="$module.HeroOption" selector=".$snippet"/>
    </xpath>
</t>

</templates>
'''

TOUR_JS = '''\
/**
 * Editor tour of $module: insert the example block, toggle its option, save.
 * Launched by tests/test_tour.py.
 * Tour registry schema: $L_tour_schema
 * registerWebsitePreviewTour: $L_preview_tour
 * insertSnippet: $L_insert_snippet
 */
import {
    clickOnSave,
    clickOnSnippet,
    insertSnippet,
    registerWebsitePreviewTour,
} from "@website/js/tours/tour_utils";

const snippet = { id: "$snippet", name: "$snippet_name", groupName: "Intro" };

registerWebsitePreviewTour(
    "$tour",
    $tour_options,
    () => [
        ...insertSnippet(snippet),
        ...clickOnSnippet(snippet),
        {
            content: "Toggle the option of the block",
            trigger: "[data-class-action='${prefix}_hero_tinted'] input",
            run: "click",
        },
        {
            content: "The option wrote its class on the block",
            trigger: ":iframe .$snippet.${prefix}_hero_tinted",
        },
        ...clickOnSave(),
        {
            content: "The class is saved with the page",
            trigger: ":iframe .$snippet.${prefix}_hero_tinted",
        },
    ]
);
'''

BUILDER_OPTION_NOTE = {
    19: " On 19.0 the option is a plugin class (`hero_option.js`) plus its template; do not copy it\n"
        "  into a 20.0 module.",
    20: " On 20.0 the option is declared in XML inside `website.BuilderOptions`; do not copy it into\n"
        "  a 19.0 module.",
}

# Tour URL, as website's own tests do it on each version.
BUILDER_TOUR = {
    19: {"tour_options": '{ url: "/", edition: true }'},
    20: {"tour_options": "{ edition: true }"},
}


def _render_builder(n):
    v, s = n["v"], n["snippet"]
    texts = _xml_texts()
    option_template = _t(OPTION_TEMPLATE_XML, n, **texts)
    files = {
        f"static/src/snippets/{s}/hero.js": _t(HERO_JS, n),
        f"static/tests/tours/{n['tour']}.js": _t(TOUR_JS, n, snippet_name=ar("snippet_name"),
                                                 tour_options=BUILDER_TOUR[v]["tour_options"]),
    }
    if v == 19:
        files["static/src/website_builder/hero_option.xml"] = _t(OPTION_19_XML, n,
                                                                  option_template=option_template)
        files["static/src/website_builder/hero_option.js"] = _t(OPTION_19_JS, n)
    else:
        files["static/src/website_builder/hero_option.xml"] = _t(OPTION_20_XML, n,
                                                                  option_template=option_template)
    return files


# ------------------------------------------------------------------ legacy profile (17.0, 18.0)

# Odoo 17.0 transpiles a JS file as a module only when it starts with this annotation
# (_LINE[17]["odoo_module"]); 18.0 also treats every static/src file as a module, and the
# annotation stays valid there (_LINE[18]["odoo_module"]).
ODOO_MODULE = "/** @odoo-module **/\n"

LEGACY_HERO_JS = ODOO_MODULE + '''\
/**
 * Public widget of $snippet: reveals the content when the snippet scrolls into view.
 * The effect lives in hero.scss; this file only sets two classes. The widget does not run in the
 * editor, and destroy() removes the classes when the editor stops the widgets, so saved pages
 * stay clean.
 * publicWidget: $L_public_widget
 * Registry: $L_widget_registry
 * Same pattern in website: $L_widget_example
 * Edit-mode guard: disabledInEditableMode ($L_edit_mode_default,
 *     filter $L_edit_mode_filter) and this.editableMode ($L_edit_mode_flag)
 * Widgets stopped when the editor opens: $L_widgets_stop
 */
import publicWidget from "@web/legacy/js/public/public_widget";

const ${pascal}Hero = publicWidget.Widget.extend({
    selector: ".$snippet",
    disabledInEditableMode: true,

    start() {
        if (!this.editableMode) {
            this.el.classList.add("${prefix}_hero_ready");
            this.observer = new IntersectionObserver((entries) => {
                if (entries.some((entry) => entry.isIntersecting)) {
                    this.el.classList.add("${prefix}_hero_visible");
                    this.observer.disconnect();
                }
            });
            this.observer.observe(this.el);
        }
        return this._super(...arguments);
    },

    destroy() {
        if (this.observer) {
            this.observer.disconnect();
        }
        if (this.el) {
            this.el.classList.remove("${prefix}_hero_ready", "${prefix}_hero_visible");
        }
        this._super(...arguments);
    },
});

publicWidget.registry.${pascal}Hero = ${pascal}Hero;

export default ${pascal}Hero;
'''

LEGACY_OPTION_XML = '''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Editor option of $snippet (Odoo $odoo.0): a view that extends website.snippet_options.
    data-js names the option class of static/src/editor/hero_option.js. The checkbox writes one
    class (data-select-class); hero.scss holds its effect.
    website.snippet_options: $L_snippet_options
    Same shape in website (xpath "." inside, data-js, data-selector): $L_option_example
    we-checkbox: $L_checkbox_widget
    selectClass: $L_select_class
-->
<odoo>

<template id="${snippet}_options" inherit_id="website.snippet_options" name=$options_name>
    <xpath expr="." position="inside">
        <div data-js="${pascal}HeroOption" data-selector=".$snippet">
            <we-checkbox string="$option_label" data-select-class="${prefix}_hero_tinted"/>
        </div>
    </xpath>
</template>

</odoo>
'''

LEGACY_OPTION_JS = ODOO_MODULE + '''\
/**
 * Editor option class of $snippet (Odoo $odoo.0), named by data-js in
 *     views/snippets/${snippet}_options.xml
 * The checkbox there writes its class through the standard selectClass method, so this class adds
 * no method yet. Put option code here when an option needs it, and keep it writing a class or a
 * data-* attribute: the effect belongs in SCSS or hero.js.
 * Do not copy this file into a 19.0 or 20.0 module: they use the html_builder editor.
 * options.Class and options.registry: $L_option_js_exports
 * data-js lookup: $L_option_lookup
 * Loaded from website.assets_wysiwyg: $L_manifest_editor
 */
import options from "@web_editor/js/editor/snippets.options";

options.registry.${pascal}HeroOption = options.Class.extend({});
'''

LEGACY_TOUR_17_JS = ODOO_MODULE + '''\
/**
 * Editor tour of $module (Odoo 17.0): insert the example block, toggle its option, save.
 * Launched by tests/test_tour.py.
 * Tour registry: $L_tour_schema
 * registerWebsitePreviewTour (test: true as in website's tours): $L_preview_tour
 *     $L_tour_example
 * The drag step follows dragNDrop ($L_insert_snippet) but finds the block by its
 * data-snippet key ($L_snippet_key, $L_snippet_panel): the panel shows the block name
 * in the user's language.
 * changeOption: $L_change_option
 */
import wTourUtils from "@website/js/tours/tour_utils";

const snippet = { id: "$snippet", name: "$snippet_name" };

wTourUtils.registerWebsitePreviewTour(
    "$tour",
    { test: true, url: "/", edition: true },
    () => [
        {
            content: "Drag the example block into the page",
            trigger: "#oe_snippets .oe_snippet:has(.oe_snippet_body[data-snippet='$snippet']) .oe_snippet_thumbnail:not(.o_we_already_dragging)",
            extra_trigger: ".o_website_preview.editor_enable.editor_has_snippets",
            run: "drag_and_drop_native iframe #wrapwrap > footer",
        },
        wTourUtils.clickOnSnippet(snippet),
        wTourUtils.changeOption("${pascal}HeroOption", 'we-button[data-select-class="${prefix}_hero_tinted"] we-checkbox'),
        {
            content: "The option wrote its class on the block",
            trigger: "iframe .$snippet.${prefix}_hero_tinted",
            isCheck: true,
        },
        ...wTourUtils.clickOnSave(),
        {
            content: "The class is saved with the page",
            trigger: "iframe .$snippet.${prefix}_hero_tinted",
            isCheck: true,
        },
    ]
);
'''

LEGACY_TOUR_18_JS = ODOO_MODULE + '''\
/**
 * Editor tour of $module (Odoo 18.0): insert the example block, toggle its option, save.
 * Launched by tests/test_tour.py.
 * Tour schema (no test key): $L_tour_schema
 * registerWebsitePreviewTour: $L_preview_tour
 * insertSnippet: $L_insert_snippet
 * changeOption: $L_change_option
 */
import {
    changeOption,
    clickOnSave,
    clickOnSnippet,
    insertSnippet,
    registerWebsitePreviewTour,
} from "@website/js/tours/tour_utils";

const snippet = { id: "$snippet", name: "$snippet_name", groupName: "Intro" };

registerWebsitePreviewTour(
    "$tour",
    { url: "/", edition: true },
    () => [
        ...insertSnippet(snippet),
        ...clickOnSnippet(snippet),
        changeOption("${pascal}HeroOption", 'we-button[data-select-class="${prefix}_hero_tinted"] we-checkbox'),
        {
            content: "The option wrote its class on the block",
            trigger: ":iframe .$snippet.${prefix}_hero_tinted",
        },
        ...clickOnSave(),
        {
            content: "The class is saved with the page",
            trigger: ":iframe .$snippet.${prefix}_hero_tinted",
        },
    ]
);
'''

# 17.0 shows every block of the Insert-block panel with its t-thumbnail image. Neutral greys only:
# brand colours live in primary_variables.scss.
THUMBNAIL_17_SVG = '''\
<svg xmlns="http://www.w3.org/2000/svg" width="82" height="60" viewBox="0 0 82 60">
    <!-- Thumbnail of $snippet in the Odoo 17.0 Insert-block panel: $L_snippet_thumbnail -->
    <rect width="82" height="60" fill="rgb(233, 236, 239)"/>
    <rect x="8" y="16" width="30" height="5" rx="1" fill="rgb(73, 80, 87)"/>
    <rect x="8" y="25" width="26" height="3" rx="1" fill="rgb(134, 142, 150)"/>
    <rect x="8" y="31" width="22" height="3" rx="1" fill="rgb(134, 142, 150)"/>
    <rect x="8" y="39" width="14" height="5" rx="2" fill="rgb(73, 80, 87)"/>
    <rect x="44" y="12" width="30" height="36" rx="2" fill="rgb(173, 181, 189)"/>
</svg>
'''

LEGACY_TOUR = {17: LEGACY_TOUR_17_JS, 18: LEGACY_TOUR_18_JS}


def _render_legacy(n):
    v, s = n["v"], n["snippet"]
    files = {
        f"static/src/snippets/{s}/hero.js": _t(LEGACY_HERO_JS, n),
        f"views/snippets/{s}_options.xml": _t(LEGACY_OPTION_XML, n,
                                              options_name=quoteattr(f"{n['display']}: {s} options"),
                                              **_xml_texts()),
        "static/src/editor/hero_option.js": _t(LEGACY_OPTION_JS, n),
        f"static/tests/tours/{n['tour']}.js": _t(LEGACY_TOUR[v], n, snippet_name=ar("snippet_name")),
    }
    if v == 17:
        files[f"static/src/img/snippets_thumbs/{s}.svg"] = _t(THUMBNAIL_17_SVG, n)
    return files


# ------------------------------------------------------------------ shop extras (--shop, website_sale)

SHOP_XML = '''\
<?xml version="1.0" encoding="utf-8"?>
<!--
    Shop hooks of $module (website_sale, Odoo $odoo.0). Each inherit only adds a class, so
    website_sale keeps its markup and its editor options; static/src/scss/shop.scss holds the look.
    Shop page website_sale.products: $L_shop_page
        <div id="wrap"> with a static class: $L_shop_page_wrap
    Product card website_sale.products_item: $L_shop_card
        $card_note: $L_shop_card_root
    Same kind of class hook in website_sale: $L_shop_class_hook
-->
<odoo>

<template id="shop_page" inherit_id="website_sale.products" name=$page_name>
    <xpath expr="//div[@id='wrap']" position="attributes">
        <attribute name="class" add="${prefix}_shop" separator=" "/>
    </xpath>
</template>

<template id="shop_product_card" inherit_id="website_sale.products_item" name=$card_name>
    <xpath expr="$card_xpath" position="attributes">
        <attribute name="$card_attr" add="${prefix}_product_card" separator=" "/>
    </xpath>
</template>

</odoo>
'''

# Root element of the product card (website_sale.products_item) on each branch, as the source
# writes it (_LINE[v]["shop_card_root"]): xpath, attribute that holds its classes, comment.
SHOP_CARD = {
    17: ("//form[hasclass('oe_product_cart')]", "class",
         "Card root, a <form> with a static class"),
    18: ("//form[hasclass('oe_product_cart')]", "class",
         "Card root, a <form> with a static class"),
    19: ("//form[contains(@t-attf-class, 'oe_product_cart')]", "t-attf-class",
         "Card root, a <form> whose classes are in t-attf-class"),
    20: ("//article[contains(@t-attf-class, 'oe_product_cart')]", "t-attf-class",
         "Card root, an <article> whose classes are in t-attf-class"),
}

SHOP_SCSS = '''\
// Shop of $module. views/shop.xml adds .${prefix}_shop to the shop page and
// .${prefix}_product_card to each product card; their look lives here. Bootstrap and Odoo
// variables only: brand colours stay in primary_variables.scss. Logical properties only.
// Loaded in web.assets_frontend after website_sale's own styles (the module depends on it):
//     $L_shop_frontend
// $$border-radius-lg: $L_bs_radius
// $$box-shadow-sm: $L_bs_shadow
.${prefix}_shop {
    padding-block-end: $$spacer * 2;
}

.${prefix}_product_card {
    border-radius: $$border-radius-lg;
    transition: box-shadow .2s ease;

    &:hover,
    &:focus-within {
        box-shadow: $$box-shadow-sm;
    }

    @media (prefers-reduced-motion: reduce) {
        transition: none;
    }
}
'''


def _render_shop(profile, n):
    """Shop extras (website_sale): class hooks on the shop page and product card, and their SCSS.

    The manifest part (depends, data, frontend bundle) is rendered with the other files from
    n["shop"]. The inherits hold no text, so the .po files gain no entry.
    """
    d = n["display"]
    card_xpath, card_attr, card_note = SHOP_CARD[n["v"]]
    return {
        "views/shop.xml": _t(SHOP_XML, n, page_name=quoteattr(f"{d}: shop page"),
                             card_name=quoteattr(f"{d}: product card"), card_xpath=card_xpath,
                             card_attr=card_attr, card_note=card_note),
        "static/src/scss/shop.scss": _t(SHOP_SCSS, n),
    }
