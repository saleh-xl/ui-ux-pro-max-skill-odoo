# Odoo Website Themes (Odoo 17.0 to 20.0)

Read this file when the project is an Odoo module that depends on `website` (a folder with a
`__manifest__.py` whose `depends` lists `website`). It explains how to build a site as an
Odoo theme module, and it holds a version matrix proven against the Odoo source code.

Supported versions are the branches `17.0`, `18.0`, `19.0` and `20.0` of
[github.com/odoo/odoo](https://github.com/odoo/odoo). Every version-specific fact below links to a
file on that branch. Line anchors point at the branch as read on 2026-12-06; Odoo keeps
committing to these branches, so a line can move by a few rows. Search the linked file for the
quoted name if the anchor is off.

Example names in this file are made up: the module is `website_example`, the snippet is
`s_example`.

Name the module `website_<name>`, not `theme_<name>`. Odoo's theming guide asks for the
`website_` prefix ("Technical naming": [17.0](https://www.odoo.com/documentation/17.0/developer/howtos/website_themes/theming.html#technical-naming), [18.0](https://www.odoo.com/documentation/18.0/developer/howtos/website_themes/theming.html#technical-naming), [19.0](https://www.odoo.com/documentation/19.0/developer/howtos/website_themes/theming.html#technical-naming), [20.0](https://www.odoo.com/documentation/20.0/developer/howtos/website_themes/theming.html#technical-naming)), and website handles every
module whose name starts with `theme_` as a theme template, loaded per website through the theme
machinery ([17.0](https://github.com/odoo/odoo/blob/17.0/addons/website/models/ir_module_module.py#L87), [18.0](https://github.com/odoo/odoo/blob/18.0/addons/website/models/ir_module_module.py#L86), [19.0](https://github.com/odoo/odoo/blob/19.0/addons/website/models/ir_module_module.py#L88), [20.0](https://github.com/odoo/odoo/blob/20.0/addons/website/models/ir_module_module.py#L91)). Keep a site module out of that path.

## Why build the site as a theme inside Odoo

Build the site as one Odoo module that the client's team then edits in the website editor.
Do not build a static site and convert its pages into Odoo views.

- **The client edits the site, not the developer.** Odoo's own guide packages a theme as a module
  ("Theme module" in the theming guide: [17.0](https://www.odoo.com/documentation/17.0/developer/howtos/website_themes/theming.html#theme-module), [18.0](https://www.odoo.com/documentation/18.0/developer/howtos/website_themes/theming.html#theme-module), [19.0](https://www.odoo.com/documentation/19.0/developer/howtos/website_themes/theming.html#theme-module), [20.0](https://www.odoo.com/documentation/20.0/developer/howtos/website_themes/theming.html#theme-module)).
  Text, images, snippet order and colours change in the editor. A page generated from a static site is either locked (`o_not_editable`)
  or drifts away from its source the first time someone edits it.
- **Odoo owns the shell.** Header, footer, language selector, menus, forms, shop and SEO already
  exist. A theme extends them, so Odoo upgrades and apps (`website_sale`, `website_blog`,
  `website_crm`) keep working.
- **Colours and fonts stay editable.** The theme plugs into Odoo's palette and font variables,
  so the Theme tab of the editor can change them (see "Colours and fonts" below).
- **One rule for options.** An editor option only writes a class or a `data-*` attribute on the
  snippet. The visual effect lives in SCSS or in the public JavaScript. This keeps saved pages
  clean and lets the effect change later without touching saved content.

## Module layout

This is the tree `odoo_theme.py` writes for `website_example`, with one example block
(`<snippet>` = `s_website_example_hero`). Some files exist on some versions only, as noted:

```
website_example/
  __manifest__.py        version "<series>.1.0.0", depends, data, assets, pre_init/post_init hooks
  __init__.py            imports the hooks
  hooks.py               pre_init_hook / post_init_hook: activate Arabic and English, offer both on every website
  views/
    layout.xml           header, footer, language selector (inherit website.layout)
    shop.xml             with --shop only: class hooks on the shop page and product card (website_sale)
    snippets/
      s_website_example_hero.xml           the example block (copy it to make more)
      s_website_example_hero_options.xml   17.0/18.0 only: XML editor option (website.snippet_options)
      snippets.xml                         registration in the Insert-block panel (website.snippets)
  static/
    src/
      scss/
        primary_variables.scss   palettes and fonts (web._assets_primary_variables)
        tokens.scss              tokens, typography, components, layout: web.assets_frontend, in that order
        typography.scss
        components.scss
        layout.scss
        shop.scss                with --shop only: styles for the shop page and product card
      snippets/<snippet>/        one folder per block: hero.scss and hero.js (publicWidget on 17.0/18.0, Interaction on 19.0/20.0)
      editor/                    17.0/18.0 only: editor option JS (website.assets_wysiwyg)
      website_builder/           19.0/20.0 only: editor option template, plus its plugin JS on 19.0 (website.website_builder_assets)
      img/snippets_thumbs/       17.0 only: the block's thumbnail in the Insert-block panel
    tests/tours/                 editor tour (web.assets_tests)
  i18n/                  ar.po, en.po (see "Translations"); no .pot
  tests/                 test_install.py, test_guards.py (static rule guards), test_tour.py (tour launcher)
  README.md
  tools/audit.md         decision log: problem, cause, decision, how it was checked
```

Order the `data` list so that views load before the templates that call them: layout, then each
snippet file, then `snippets.xml` (it calls every snippet), then pages.

## Version matrix

Columns are Odoo branches. "absent" means the capability does not exist on that branch; the link
then points at the place where it would be. "not verified" means the source alone does not
prove the claim.

| Capability | 17.0 | 18.0 | 19.0 | 20.0 |
|---|---|---|---|---|
| Public JavaScript class | `publicWidget.Widget` from `@web/legacy/js/public/public_widget`, registered as `publicWidget.registry.<Name> = publicWidget.Widget.extend({ selector: ".s_example", ... })`: [class](https://github.com/odoo/odoo/blob/17.0/addons/web/static/src/legacy/js/public/public_widget.js#L76), [registry](https://github.com/odoo/odoo/blob/17.0/addons/web/static/src/legacy/js/public/public_widget.js#L594), [import used by website](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/js/content/snippets.animation.js#L14). `Interaction` absent: [web/static/src/public](https://github.com/odoo/odoo/blob/17.0/addons/web/static/src/public) | Same as 17.0: [class](https://github.com/odoo/odoo/blob/18.0/addons/web/static/src/legacy/js/public/public_widget.js#L438), [registry](https://github.com/odoo/odoo/blob/18.0/addons/web/static/src/legacy/js/public/public_widget.js#L902), [import used by website](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/js/content/snippets.animation.js#L12). `Interaction` absent: [web/static/src/public](https://github.com/odoo/odoo/blob/18.0/addons/web/static/src/public) | `class X extends Interaction` from `@web/public/interaction` with `static selector`, `dynamicContent`, `setup()`, `start()`, `destroy()`: [interaction.js](https://github.com/odoo/odoo/blob/19.0/addons/web/static/src/public/interaction.js#L19). Register with `registry.category("public.interactions").add("website_example.example", X)` (`registry` from `@web/core/registry`): [example](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/interactions/footer_slideout.js#L49). The legacy `publicWidget` file still ships but website code no longer uses it: [public_widget.js](https://github.com/odoo/odoo/blob/19.0/addons/web/static/src/legacy/js/public/public_widget.js#L438) | Same as 19.0: [interaction.js](https://github.com/odoo/odoo/blob/20.0/addons/web/static/src/public/interaction.js#L19), [example](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/interactions/footer_slideout.js#L49). `publicWidget` absent: there is no `web/static/src/legacy/js/public/` folder and the web manifest lists no `public_widget.js`: [web/\_\_manifest\_\_.py](https://github.com/odoo/odoo/blob/20.0/addons/web/__manifest__.py) |
| Public JavaScript inside the editor | Widgets do not start in edit mode: `disabledInEditableMode: true` is the default, set it to `false` to opt in: [default](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/js/content/snippets.animation.js#L59), [filter](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/js/content/website_root.js#L89) | Same as 17.0: [default](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/js/content/snippets.animation.js#L59), [filter](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/js/content/website_root.js#L90) | In edit mode only interactions also added to `registry.category("public.interactions.edit")` as `{ Interaction: X }` run: [edit service](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/core/website_edit_service.js#L77), [example](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/interactions/footer_slideout.js#L51). Edit-only files are named `*.edit.js`; website removes them from the site bundle and loads them in `website.assets_inside_builder_iframe`: [removed](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L236), [loaded](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L288) | Same as 19.0: [edit service](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/core/website_edit_service.js#L76), [example](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/interactions/footer_slideout.js#L51), [removed](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L292), [loaded](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L342) |
| Site bundles | `web.assets_frontend` (SCSS, JS), `web._assets_primary_variables` (palettes, fonts), `web._assets_frontend_helpers` (Bootstrap overrides), `web.assets_tests` (tours): [frontend](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L132), [primary variables](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L179), [tests](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L189), [helpers](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L233) | Same names: [frontend](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L193), [primary variables](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L238), [tests](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L248), [helpers](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L298) | Same names: [frontend](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L230), [primary variables](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L291), [tests](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L301), [helpers](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L385) | Same names: [frontend](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L286), [primary variables](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L373), [tests](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L383), [helpers](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L452) |
| Editor bundle for option code | `website.assets_wysiwyg` (website puts its own `snippets.options.js` there): [bundle](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L242), [options file](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py#L252) | `website.assets_wysiwyg`: [bundle](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L311), [options file](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py#L323) | `website.website_builder_assets` (website globs `website/static/src/builder/**/*` into it): [bundle](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L447), [glob](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L450). `website.assets_wysiwyg` still exists but holds no option code: [bundle](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L395) | `website.website_builder_assets`: [bundle](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L521), [glob](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L524). New: `website.assets_theme_colors_preview`: [bundle](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L483) |
| Insert-block preview styles | absent (the panel shows `t-thumbnail` images): no `html_builder.iframe_add_dialog` in [website/\_\_manifest\_\_.py](https://github.com/odoo/odoo/blob/17.0/addons/website/__manifest__.py) | absent: no `html_builder.iframe_add_dialog` in [website/\_\_manifest\_\_.py](https://github.com/odoo/odoo/blob/18.0/addons/website/__manifest__.py) | `html_builder.iframe_add_dialog`, website adds `snippets/**/*.preview.scss`; the preview runs no interaction, so style the static state here: [bundle](https://github.com/odoo/odoo/blob/19.0/addons/website/__manifest__.py#L454) | Same as 19.0: [bundle](https://github.com/odoo/odoo/blob/20.0/addons/website/__manifest__.py#L530) |
| Insert-block panel template | Inherit `website.snippets`; add snippets with `<xpath expr="//div[@id='snippet_structure']/div[hasclass('o_panel_body')]" position="inside">`: [template](https://github.com/odoo/odoo/blob/17.0/addons/website/views/snippets/snippets.xml#L5), [panel body](https://github.com/odoo/odoo/blob/17.0/addons/website/views/snippets/snippets.xml#L20) | Inherit `website.snippets`; add snippets with `<xpath expr="//snippets[@id='snippet_structure']" position="inside">`: [template](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L5), [structure](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L42), [website's own xpath](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L423) | Same xpath as 18.0: [template](https://github.com/odoo/odoo/blob/19.0/addons/website/views/snippets/snippets.xml#L5), [structure](https://github.com/odoo/odoo/blob/19.0/addons/website/views/snippets/snippets.xml#L41), [website's own xpath](https://github.com/odoo/odoo/blob/19.0/addons/website/views/snippets/snippets.xml#L522) | Same xpath as 18.0: [template](https://github.com/odoo/odoo/blob/20.0/addons/website/views/snippets/snippets.xml#L5), [structure](https://github.com/odoo/odoo/blob/20.0/addons/website/views/snippets/snippets.xml#L42), [website's own xpath](https://github.com/odoo/odoo/blob/20.0/addons/website/views/snippets/snippets.xml#L663) |
| `t-snippet` syntax | `<t t-snippet="website_example.s_example" string="Example" t-thumbnail="/website_example/static/src/img/s_example.svg"/>`; no groups: [compiler](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/models/ir_qweb_fields.py#L71), [t-thumbnail](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/models/ir_qweb_fields.py#L81) | `<t t-snippet="website_example.s_example" string="Example" group="content"/>`; `group` must name a `snippet-group` from `snippet_groups` (or add one there); `t-thumbnail` and `t-image-preview` still read: [compiler](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/models/ir_qweb_fields.py#L79), [group](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/models/ir_qweb_fields.py#L96), [snippet_groups](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L12) | Same as 18.0, plus `label`; compiled by `html_editor`: [compiler](https://github.com/odoo/odoo/blob/19.0/addons/html_editor/models/ir_qweb_fields.py#L84), [group](https://github.com/odoo/odoo/blob/19.0/addons/html_editor/models/ir_qweb_fields.py#L102), [snippet_groups](https://github.com/odoo/odoo/blob/19.0/addons/website/views/snippets/snippets.xml#L11) | Same as 19.0; compiled by `html_builder`: [compiler](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/models/ir_qweb.py#L21), [group](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/models/ir_qweb.py#L42), [snippet_groups](https://github.com/odoo/odoo/blob/20.0/addons/website/views/snippets/snippets.xml#L12) |
| Snippet option declaration | XML: a view inheriting `website.snippet_options` adds `<div data-selector=".s_example" data-js="Example">` with `we-*` widgets; optional JS `options.registry.Example = options.Class.extend({...})` from `@web_editor/js/editor/snippets.options`: [template](https://github.com/odoo/odoo/blob/17.0/addons/website/views/snippets/snippets.xml#L395), [example](https://github.com/odoo/odoo/blob/17.0/addons/website/views/snippets/s_alert.xml#L13), [JS exports](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/static/src/js/editor/snippets.options.js#L9812) | Same as 17.0: [template](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L684), [example](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/s_alert.xml#L13), [JS exports](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/static/src/js/editor/snippets.options.js#L10083) | JS: `class ExampleOption extends BaseOptionComponent` (from `@html_builder/core/utils`) with `static template` and `static selector`, listed in `resources.builder_options` of a `Plugin` (from `@html_editor/plugin`) added to `registry.category("website-plugins")`; the template is an OWL `<t t-name>` file in `website.website_builder_assets`: [BaseOptionComponent](https://github.com/odoo/odoo/blob/19.0/addons/html_builder/static/src/core/utils.js#L1111), [example](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/builder/plugins/options/faq_horizontal_option_plugin.js#L7), [read by the builder](https://github.com/odoo/odoo/blob/19.0/addons/html_builder/static/src/core/builder_options_plugin.js#L148), [plugin registry](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/builder/website_builder.js#L247) | XML: extend the OWL template `website.BuilderOptions` (`t-inherit="website.BuilderOptions" t-inherit-mode="extension"`, xpath `//t[@id='snippet_specific_options']`) with an element such as `<example_option template="website_example.ExampleOption" selector=".s_example"/>`; `selector` is required, `template` too when no class is registered: [template](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/builder/website_options.xml#L4), [hook](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/builder/website_options.xml#L101), [example](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/builder/plugins/options/faq_horizontal_option.xml#L17), [parser](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/static/src/core/builder_options_plugin.js#L682), [checks](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/static/src/core/builder_options_plugin.js#L742) |
| Option that toggles a class or `data-*` | `<we-button data-select-class="is-wide">` in a `we-select` (or `we-checkbox`); `data-select-data-attribute` for `data-*`: [selectClass](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/static/src/js/editor/snippets.options.js#L3490), [selectDataAttribute](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/static/src/js/editor/snippets.options.js#L3510) | Same as 17.0: [selectClass](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/static/src/js/editor/snippets.options.js#L3540), [selectDataAttribute](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/static/src/js/editor/snippets.options.js#L3560) | `<BuilderSelectItem classAction="'is-wide'">` (or `BuilderCheckbox`); `dataAttributeAction` for `data-*`: [classAction](https://github.com/odoo/odoo/blob/19.0/addons/html_builder/static/src/core/core_builder_action_plugin.js#L128), [dataAttributeAction](https://github.com/odoo/odoo/blob/19.0/addons/html_builder/static/src/core/core_builder_action_plugin.js#L184), [example](https://github.com/odoo/odoo/blob/19.0/addons/html_builder/static/src/plugins/alert_option.xml#L7) | Same as 19.0: [classAction](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/static/src/core/core_builder_action_plugin.js#L134), [dataAttributeAction](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/static/src/core/core_builder_action_plugin.js#L190), [example](https://github.com/odoo/odoo/blob/20.0/addons/html_builder/static/src/plugins/alert_option.xml#L7) |
| Colour palettes | `$o-color-palettes` is a map: palette name to a map of `'o-color-1'` ... `'o-color-5'` plus `'menu'`, `'footer'`, `'copyright'`; `$o-selected-color-palettes-names` is the list the Theme tab proposes: [palettes](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L55), [entry shape](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L108), [names](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L1930) | Same names and shape: [palettes](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L55), [entry shape](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L116), [names](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L2036) | Same names and shape: [palettes](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L61), [entry shape](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L123), [names](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L2043) | Same names and shape: [palettes](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L72), [entry shape](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L144), [names](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L2064) |
| Default palette `base-1` | `o-color-1` to `o-color-5`: #714B67, #8595A2, #F3F2F2, #FFFFFF, #111827; colour 1 is `$o-enterprise-color`: [palette](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/static/src/scss/web_editor.variables.scss#L287), [colour 1](https://github.com/odoo/odoo/blob/17.0/addons/web/static/src/scss/primary_variables.scss#L70) | `o-color-1` to `o-color-5`: #714B67, #2D3142, #F3F2F2, #FFFFFF, #111827; colour 1 is `$o-enterprise-color`: [palette](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/static/src/scss/web_editor.variables.scss#L287), [colour 1](https://github.com/odoo/odoo/blob/18.0/addons/web/static/src/scss/primary_variables.scss#L74) | `o-color-1` to `o-color-5`: #714B67, #F0CDA8, #F6F5F4, #FFFFFF, #1B1319; colour 1 is `$o-enterprise-color`: [palette](https://github.com/odoo/odoo/blob/19.0/addons/html_editor/static/src/scss/html_editor.variables.scss#L119), [colour 1](https://github.com/odoo/odoo/blob/19.0/addons/web/static/src/scss/primary_variables.scss#L74) | `o-color-1` to `o-color-5`: #714B67, #F0CDA8, #F6F5F4, #FFFFFF, #1B1319; colour 1 is `$o-enterprise-color`: [palette](https://github.com/odoo/odoo/blob/20.0/addons/html_editor/static/src/scss/html_editor.variables.scss#L119), [colour 1](https://github.com/odoo/odoo/blob/20.0/addons/web/static/src/scss/primary_variables.scss#L105) |
| Fonts and theme defaults | `$o-theme-font-configs`: font name to `('family': ..., 'url': <Google Fonts part>, 'properties': ...)`; `$o-website-values-palettes`: a list of maps whose keys include `'color-palettes-name'`, `'font'`, `'headings-font'`; default base font `'SYSTEM_FONTS'`: [font configs](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L2135), [values palettes](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L2076), [keys](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/primary_variables.scss#L1992) | Same names and shape; default fonts `'Inter Tight'` (headings) and `'Inter'`: [font configs](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L2264), [values palettes](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L2204), [keys](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/primary_variables.scss#L2120) | Same names and shape; headings default is `$o-website-default-headings-font`: [font configs](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L2273), [values palettes](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L2212), [keys](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/primary_variables.scss#L2127) | Same as 19.0: [font configs](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L2350), [values palettes](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L2289), [keys](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/primary_variables.scss#L2162) |
| Asset order | Bundles are built in module dependency order, so a theme that depends on `website` loads after it: [sort](https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/models/ir_asset.py#L153) | [sort](https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/models/ir_asset.py#L153) | [sort](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/ir_asset.py#L156) | [sort](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_asset.py#L146) |
| Header and footer templates | `website.layout` (inherits `portal.frontend_layout`); header styles are views inheriting it, e.g. `website.template_header_default` replaces `//header//nav`; footer styles such as `website.footer_custom` replace `//div[@id='footer']`; `website.header_language_selector`: [layout](https://github.com/odoo/odoo/blob/17.0/addons/website/views/website_templates.xml#L49), [header](https://github.com/odoo/odoo/blob/17.0/addons/website/views/website_templates.xml#L483), [footer](https://github.com/odoo/odoo/blob/17.0/addons/website/views/website_templates.xml#L1637), [language](https://github.com/odoo/odoo/blob/17.0/addons/website/views/website_templates.xml#L2181) | Same ids and xpaths: [layout](https://github.com/odoo/odoo/blob/18.0/addons/website/views/website_templates.xml#L39), [header](https://github.com/odoo/odoo/blob/18.0/addons/website/views/website_templates.xml#L494), [footer](https://github.com/odoo/odoo/blob/18.0/addons/website/views/website_templates.xml#L1661), [language](https://github.com/odoo/odoo/blob/18.0/addons/website/views/website_templates.xml#L2204) | Same ids and xpaths: [layout](https://github.com/odoo/odoo/blob/19.0/addons/website/views/website_templates.xml#L81), [header](https://github.com/odoo/odoo/blob/19.0/addons/website/views/website_templates.xml#L524), [footer](https://github.com/odoo/odoo/blob/19.0/addons/website/views/website_templates.xml#L1639), [language](https://github.com/odoo/odoo/blob/19.0/addons/website/views/website_templates.xml#L2575) | Same ids and xpaths: [layout](https://github.com/odoo/odoo/blob/20.0/addons/website/views/website_templates.xml#L81), [header](https://github.com/odoo/odoo/blob/20.0/addons/website/views/website_templates.xml#L649), [footer](https://github.com/odoo/odoo/blob/20.0/addons/website/views/website_templates.xml#L1781), [language](https://github.com/odoo/odoo/blob/20.0/addons/website/views/website_templates.xml#L2732) |
| Shop templates (`website_sale`) | Shop page `website_sale.products`: `<div id="wrap">` with a static `class`. Product card `website_sale.products_item`: root `<form class="oe_product_cart ...">` with a static `class`, so `//form[hasclass('oe_product_cart')]` matches it. Both in `views/templates.xml`. A theme adds its own class with `<xpath ... position="attributes"><attribute name="class" add="..." separator=" "/>`, as website_sale does itself; website_sale's styles load in `web.assets_frontend`: [products](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/views/templates.xml#L289), [wrap](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/views/templates.xml#L317), [products_item](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/views/templates.xml#L183), [card root](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/views/templates.xml#L184), [class hook](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/views/templates.xml#L443), [bundle](https://github.com/odoo/odoo/blob/17.0/addons/website_sale/__manifest__.py#L56) | Same ids, file and xpaths as 17.0: [products](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/views/templates.xml#L313), [wrap](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/views/templates.xml#L341), [products_item](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/views/templates.xml#L183), [card root](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/views/templates.xml#L184), [class hook on the card](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/views/templates.xml#L245), [bundle](https://github.com/odoo/odoo/blob/18.0/addons/website_sale/__manifest__.py#L81) | Shop page as 17.0. The card moved to `views/product_tile_templates.xml`; its root `<form>` keeps its classes in `t-attf-class`: match it with `//form[contains(@t-attf-class, 'oe_product_cart')]` and add to `t-attf-class`: [products](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/views/templates.xml#L513), [wrap](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/views/templates.xml#L560), [products_item](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/views/product_tile_templates.xml#L7), [card root](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/views/product_tile_templates.xml#L41), [t-attf-class hook](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/views/templates.xml#L2455), [bundle](https://github.com/odoo/odoo/blob/19.0/addons/website_sale/__manifest__.py#L88) | Templates moved to `templates/`: the shop page to `shop_page_templates.xml` (`<div id="wrap">`, static `class`), the card to `product_tile_templates.xml`, whose root is now an `<article>` with `t-attf-class` (`//article[contains(@t-attf-class, 'oe_product_cart')]`): [products](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/templates/shop_page_templates.xml#L117), [wrap](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/templates/shop_page_templates.xml#L172), [products_item](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/templates/product_tile_templates.xml#L7), [card root](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/templates/product_tile_templates.xml#L42), [t-attf-class hook](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/templates/shop_page_templates.xml#L1327), [bundle](https://github.com/odoo/odoo/blob/20.0/addons/website_sale/__manifest__.py#L98) |
| Header style picker | XML `we-button` with `data-customize-website-views="<view ids>"` in `website.snippet_options`: [picker](https://github.com/odoo/odoo/blob/17.0/addons/website/views/snippets/snippets.xml#L756) | Same as 17.0: [picker](https://github.com/odoo/odoo/blob/18.0/addons/website/views/snippets/snippets.xml#L1026) | OWL template `website.HeaderTemplateOption`; each choice is a `BuilderSelectItem` running the `websiteConfig` action with `views` and `vars`: [picker](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/builder/plugins/options/header/header_template_option.xml#L3) | Choices come from the `header_templates_providers` resource of a plugin: [picker](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/builder/plugins/options/header/header_option_plugin.js#L49) |
| `.pot` merge drops entries | `PoFileReader` looks for `i18n/<module>.pot` next to each `.po`, merges it with `polib`, and skips every `obsolete` entry, so a `.po` entry missing from a stale `.pot` is dropped without a warning: [reader](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L707), [pot path](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L711), [merge](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L737), [skip](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L741) | Same: [reader](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L796), [pot path](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L800), [merge](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L826), [skip](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L830) | Same: [reader](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L822), [pot path](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L826), [merge](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L852), [skip](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L856) | Same: [reader](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L1389), [pot path](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L1393), [merge](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L1419), [skip](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L1423) |
| `.po` files per language, `en_US` included | For language `xx_YY` Odoo reads `i18n/xx.po` then `i18n/xx_YY.po` (so `en.po` for `en_US`, `ar.po` for `ar_001`); module terms load for every installed language with no `en_US` exception; when applying view terms the importer reads the source text from the `_en_US` key if present: [paths](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L1694), [load](https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/models/ir_module.py#L944), [source key](https://github.com/odoo/odoo/blob/17.0/odoo/tools/translate.py#L1498) | Same: [paths](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L1780), [load](https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/models/ir_module.py#L972), [source key](https://github.com/odoo/odoo/blob/18.0/odoo/tools/translate.py#L1588) | Same, via `get_base_langs`: [base langs](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L1826), [paths](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L1840), [load](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/ir_module.py#L984), [source key](https://github.com/odoo/odoo/blob/19.0/odoo/tools/translate.py#L1650) | Same as 19.0: [base langs](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L2431), [paths](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L2445), [load](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_module.py#L999), [source key](https://github.com/odoo/odoo/blob/20.0/odoo/tools/translate.py#L2264) |
| Arabic as the template source language | not verified: the rows above are the parts the source proves; the whole scheme (Arabic in XML, identity `ar.po`, `en.po`, no `.pot`) also needs hook code and was only proven on a real 19.0 project | not verified: as 17.0 | not verified from source alone: proven on a real 19.0 project; re-check in the Odoo 19 trial | not verified: as 17.0 |
| Homepage record | `website.homepage` (the view) is outside the `noupdate` block, so `-u website` rewrites its arch; only the page record `website.homepage_page` is `noupdate`. Updating skips records whose XML id is `noupdate`, so a theme that replaces the homepage arch should set `noupdate` on the `website.homepage` XML id in a hook. A website's own copy of the view is updated separately, by `_load_records_write_on_cow`: [view](https://github.com/odoo/odoo/blob/17.0/addons/website/data/website_data.xml#L18), [noupdate block](https://github.com/odoo/odoo/blob/17.0/addons/website/data/website_data.xml#L515), [skip rule](https://github.com/odoo/odoo/blob/17.0/odoo/models.py#L5103), [per-website copies](https://github.com/odoo/odoo/blob/17.0/addons/website/models/ir_ui_view.py#L165) | Same: [view](https://github.com/odoo/odoo/blob/18.0/addons/website/data/website_data.xml#L18), [noupdate block](https://github.com/odoo/odoo/blob/18.0/addons/website/data/website_data.xml#L488), [skip rule](https://github.com/odoo/odoo/blob/18.0/odoo/models.py#L5510), [per-website copies](https://github.com/odoo/odoo/blob/18.0/addons/website/models/ir_ui_view.py#L182) | Same: [view](https://github.com/odoo/odoo/blob/19.0/addons/website/data/website_data.xml#L17), [noupdate block](https://github.com/odoo/odoo/blob/19.0/addons/website/data/website_data.xml#L486), [skip rule](https://github.com/odoo/odoo/blob/19.0/odoo/orm/models.py#L5184), [per-website copies](https://github.com/odoo/odoo/blob/19.0/addons/website/models/ir_ui_view.py#L182) | Same: [view](https://github.com/odoo/odoo/blob/20.0/addons/website/data/website_data.xml#L17), [noupdate block](https://github.com/odoo/odoo/blob/20.0/addons/website/data/website_data.xml#L562), [skip rule](https://github.com/odoo/odoo/blob/20.0/odoo/orm/models.py#L4684), [per-website copies](https://github.com/odoo/odoo/blob/20.0/addons/website/models/ir_ui_view.py#L191) |
| Tour registration | `registry.category("web_tour.tours").add("website_example_tour", { test: true, url: "/", steps: () => [...] })`: [registry](https://github.com/odoo/odoo/blob/17.0/addons/web_tour/static/src/tour_service/tour_service.js#L67), [example](https://github.com/odoo/odoo/blob/17.0/addons/website/static/tests/tours/client_action_redirect.js#L43) | Same registry; the tour schema lists `name`, `steps` (a function), `url`, `wait_for`, and no `test` key: [schema](https://github.com/odoo/odoo/blob/18.0/addons/web_tour/static/src/tour_service/tour_service.js#L46) | Same as 18.0: [schema](https://github.com/odoo/odoo/blob/19.0/addons/web_tour/static/src/js/tour_service.js#L51) | Same registry, checked by a strict schema (`steps` function, optional `url`): [schema](https://github.com/odoo/odoo/blob/20.0/addons/web_tour/static/src/tour_plugin.js#L54), [registry](https://github.com/odoo/odoo/blob/20.0/addons/web_tour/static/src/tour_plugin.js#L59) |
| Tour launcher in Python | `HttpCase.start_tour(self, url_path, tour_name, step_delay=None, **kwargs)`; without the `websocket-client` package the test is skipped, not failed: [start_tour](https://github.com/odoo/odoo/blob/17.0/odoo/tests/common.py#L2230), [skip](https://github.com/odoo/odoo/blob/17.0/odoo/tests/common.py#L1027) | Same signature: [start_tour](https://github.com/odoo/odoo/blob/18.0/odoo/tests/common.py#L2514), [skip](https://github.com/odoo/odoo/blob/18.0/odoo/tests/common.py#L1268) | Same signature: [start_tour](https://github.com/odoo/odoo/blob/19.0/odoo/tests/common.py#L2590), [skip](https://github.com/odoo/odoo/blob/19.0/odoo/tests/common.py#L1274) | Same signature: [start_tour](https://github.com/odoo/odoo/blob/20.0/odoo/tests/common.py#L3004), [skip](https://github.com/odoo/odoo/blob/20.0/odoo/tests/common.py#L1593) |
| RTL bundles need `rtlcss` | Without the `rtlcss` command Odoo logs a warning and serves the RTL bundle unflipped: [warning](https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/models/assetsbundle.py#L712) | Same: [warning](https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/models/assetsbundle.py#L669) | Same: [warning](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/assetsbundle.py#L673) | Same: [warning](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/assetsbundle.py#L714) |
| Built bundles live in `ir_attachment` | Bundle files are attachments with URLs under `/web/assets/`: [pattern](https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/models/assetsbundle.py#L215) | Same: [pattern](https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/models/assetsbundle.py#L210) | Same: [pattern](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/assetsbundle.py#L206) | Same: [pattern](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/assetsbundle.py#L241) |
| Static file cache | Module static files are served with a one-week `max-age` (`STATIC_CACHE`): [constant](https://github.com/odoo/odoo/blob/17.0/odoo/http.py#L294) | Same: [constant](https://github.com/odoo/odoo/blob/18.0/odoo/http.py#L296) | Same: [constant](https://github.com/odoo/odoo/blob/19.0/odoo/http.py#L333) | Same, moved to the `odoo/http/` package: [constant](https://github.com/odoo/odoo/blob/20.0/odoo/http/stream.py#L24) |
| Manifests are cached per process | The parsed manifest (including `assets`) is cached until the server restarts: [cache](https://github.com/odoo/odoo/blob/17.0/odoo/modules/module.py#L400) | Same: [cache](https://github.com/odoo/odoo/blob/18.0/odoo/modules/module.py#L365) | Same: [cache](https://github.com/odoo/odoo/blob/19.0/odoo/modules/module.py#L278) | Same: [cache](https://github.com/odoo/odoo/blob/20.0/odoo/modules/module.py#L329) |
| Manifest `version` | A version that does not start with the series gets the series prefixed (`1.0.0` becomes `17.0.1.0.0`); write the full `17.0.x.y.z` form: [adapt_version](https://github.com/odoo/odoo/blob/17.0/odoo/modules/module.py#L476) | Same: [adapt_version](https://github.com/odoo/odoo/blob/18.0/odoo/modules/module.py#L454) | Same rule, 2 to 5 numeric parts: [adapt_version](https://github.com/odoo/odoo/blob/19.0/odoo/modules/module.py#L550) | Same as 19.0: [adapt_version](https://github.com/odoo/odoo/blob/20.0/odoo/modules/module.py#L579) |
| Data file order | `data` files load in manifest order; a `ref` or `inherit_id` to an XML id that is not loaded yet raises `External ID not found in the system`: [loop](https://github.com/odoo/odoo/blob/17.0/odoo/modules/loading.py#L68), [convert](https://github.com/odoo/odoo/blob/17.0/odoo/modules/loading.py#L73), [error](https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/models/ir_model.py#L2214) | Same: [loop](https://github.com/odoo/odoo/blob/18.0/odoo/modules/loading.py#L69), [convert](https://github.com/odoo/odoo/blob/18.0/odoo/modules/loading.py#L74), [error](https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/models/ir_model.py#L2298) | Same: [loop](https://github.com/odoo/odoo/blob/19.0/odoo/modules/loading.py#L55), [convert](https://github.com/odoo/odoo/blob/19.0/odoo/modules/loading.py#L61), [error](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/ir_model.py#L2306) | Same: [loop](https://github.com/odoo/odoo/blob/20.0/odoo/modules/loading.py#L51), [convert](https://github.com/odoo/odoo/blob/20.0/odoo/modules/loading.py#L57), [error](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_model.py#L2368) |
| Install hooks | Manifest keys `pre_init_hook`, `post_init_hook`, `uninstall_hook` name functions of the module package; each is called with `env`: [pre](https://github.com/odoo/odoo/blob/17.0/odoo/modules/loading.py#L194), [post](https://github.com/odoo/odoo/blob/17.0/odoo/modules/loading.py#L247), [uninstall](https://github.com/odoo/odoo/blob/17.0/odoo/modules/loading.py#L565) | Same: [pre](https://github.com/odoo/odoo/blob/18.0/odoo/modules/loading.py#L195), [post](https://github.com/odoo/odoo/blob/18.0/odoo/modules/loading.py#L248), [uninstall](https://github.com/odoo/odoo/blob/18.0/odoo/modules/loading.py#L581) | Same: [pre](https://github.com/odoo/odoo/blob/19.0/odoo/modules/loading.py#L187), [post](https://github.com/odoo/odoo/blob/19.0/odoo/modules/loading.py#L245), [uninstall](https://github.com/odoo/odoo/blob/19.0/odoo/modules/loading.py#L556) | Same: [pre](https://github.com/odoo/odoo/blob/20.0/odoo/modules/loading.py#L180), [post](https://github.com/odoo/odoo/blob/20.0/odoo/modules/loading.py#L241), [uninstall](https://github.com/odoo/odoo/blob/20.0/odoo/modules/loading.py#L549) |
| Inheritance xpath | An `<xpath>` in an inheriting view acts on the first node it matches; no match fails with `Element ... cannot be located in parent view`: [first match](https://github.com/odoo/odoo/blob/17.0/odoo/tools/template_inheritance.py#L82), [no match](https://github.com/odoo/odoo/blob/17.0/odoo/tools/template_inheritance.py#L134) | Same: [first match](https://github.com/odoo/odoo/blob/18.0/odoo/tools/template_inheritance.py#L93), [no match](https://github.com/odoo/odoo/blob/18.0/odoo/tools/template_inheritance.py#L145) | Same: [first match](https://github.com/odoo/odoo/blob/19.0/odoo/tools/template_inheritance.py#L93), [no match](https://github.com/odoo/odoo/blob/19.0/odoo/tools/template_inheritance.py#L146) | Same: [first match](https://github.com/odoo/odoo/blob/20.0/odoo/tools/template_inheritance.py#L93), [no match](https://github.com/odoo/odoo/blob/20.0/odoo/tools/template_inheritance.py#L146) |
| Website form route | `POST /website/form/<model_name>` writes only to models with `website_form_access`; `website_crm` sets it on `crm.lead`: [route](https://github.com/odoo/odoo/blob/17.0/addons/website/controllers/form.py#L28), [access](https://github.com/odoo/odoo/blob/17.0/addons/website/controllers/form.py#L57), [crm.lead](https://github.com/odoo/odoo/blob/17.0/addons/website_crm/data/ir_model_data.xml#L7) | Same: [route](https://github.com/odoo/odoo/blob/18.0/addons/website/controllers/form.py#L31), [access](https://github.com/odoo/odoo/blob/18.0/addons/website/controllers/form.py#L66), [crm.lead](https://github.com/odoo/odoo/blob/18.0/addons/website_crm/data/ir_model_data.xml#L7) | Same: [route](https://github.com/odoo/odoo/blob/19.0/addons/website/controllers/form.py#L31), [access](https://github.com/odoo/odoo/blob/19.0/addons/website/controllers/form.py#L63), [crm.lead](https://github.com/odoo/odoo/blob/19.0/addons/website_crm/data/ir_model_data.xml#L7) | Same: [route](https://github.com/odoo/odoo/blob/20.0/addons/website/controllers/form.py#L30), [access](https://github.com/odoo/odoo/blob/20.0/addons/website/controllers/form.py#L55), [crm.lead](https://github.com/odoo/odoo/blob/20.0/addons/website_crm/data/ir_model_data.xml#L7) |
| reCAPTCHA on the form route | The route calls `_verify_request_recaptcha_token('website_form')`; with `google_recaptcha` installed the token is read from the `recaptcha_token_response` parameter, and nothing is checked while no secret key is set: [route check](https://github.com/odoo/odoo/blob/17.0/addons/website/controllers/form.py#L44), [token](https://github.com/odoo/odoo/blob/17.0/addons/google_recaptcha/models/ir_http.py#L40), [no key](https://github.com/odoo/odoo/blob/17.0/addons/google_recaptcha/models/ir_http.py#L73) | Same: [route check](https://github.com/odoo/odoo/blob/18.0/addons/website/controllers/form.py#L47), [token](https://github.com/odoo/odoo/blob/18.0/addons/google_recaptcha/models/ir_http.py#L40), [no key](https://github.com/odoo/odoo/blob/18.0/addons/google_recaptcha/models/ir_http.py#L73) | Declared on the route as `captcha='website_form'` and checked for every unsafe method: [route](https://github.com/odoo/odoo/blob/19.0/addons/website/controllers/form.py#L31), [check](https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/models/ir_http.py#L350), [token](https://github.com/odoo/odoo/blob/19.0/addons/google_recaptcha/models/ir_http.py#L48), [no key](https://github.com/odoo/odoo/blob/19.0/addons/google_recaptcha/models/ir_http.py#L81) | Same as 19.0: [route](https://github.com/odoo/odoo/blob/20.0/addons/website/controllers/form.py#L30), [check](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_http.py#L480), [token](https://github.com/odoo/odoo/blob/20.0/addons/google_recaptcha/models/ir_http.py#L47), [no key](https://github.com/odoo/odoo/blob/20.0/addons/google_recaptcha/models/ir_http.py#L80) |

### Reading the matrix

- **Two families.** 17.0 and 18.0 share the `web_editor` editor: XML options in
  `website.snippet_options`, JS options in `website.assets_wysiwyg`, public code as
  `publicWidget`. 19.0 and 20.0 share the `html_builder` editor: OWL option components in
  `website.website_builder_assets`, public code as `Interaction`. The tools of this skill call
  these the `legacy` and `builder` profiles.
- **19.0 and 20.0 differ in how options are declared.** 19.0 lists option classes in a plugin's
  `builder_options` resource. 20.0 declares them as XML elements inside the
  `website.BuilderOptions` template. Do not copy a 19.0 option file into a 20.0 theme unchanged.
- **18.0 already groups snippets.** From 18.0 every `t-snippet` in `snippet_structure` carries a
  `group`. 17.0 has no groups: snippets go straight into panels such as `snippet_structure` and
  `snippet_content`, each shown with its `t-thumbnail` image.

## Colours and fonts

Put one SCSS file in `web._assets_primary_variables`. Because the theme depends on `website`, it
loads after website's own `primary_variables.scss` (matrix row "Asset order"), so the theme's
assignments replace website's defaults. In that file:

1. Add the theme palette to `$o-color-palettes` with `map-merge`: a name mapped to
   `'o-color-1'` to `'o-color-5'` and, if needed, `'menu'`, `'footer'`, `'copyright'` (numbers
   pick one of the five colours).
2. Add the name to `$o-selected-color-palettes-names` so the Theme tab offers it.
3. Add any font to `$o-theme-font-configs` (`'family'` and the Google Fonts `'url'` part).
4. Set `$o-website-values-palettes` to one map with `'color-palettes-name'`, `'font'` and
   `'headings-font'`, so a new website starts with the theme's choices.

Theme SCSS then reads Odoo's variables (for example `o-color('o-color-3')`, as in "Styles" of the
theming guide: [17.0](https://www.odoo.com/documentation/17.0/developer/howtos/website_themes/theming.html#styles), [18.0](https://www.odoo.com/documentation/18.0/developer/howtos/website_themes/theming.html#styles), [19.0](https://www.odoo.com/documentation/19.0/developer/howtos/website_themes/theming.html#styles), [20.0](https://www.odoo.com/documentation/20.0/developer/howtos/website_themes/theming.html#styles)) and Bootstrap
variables instead of hard-coded colours, so a change in the Theme tab reaches every snippet. Seed the five colours and the two
fonts from the design system this skill generates (`--design-system`).

## Translations

- With Arabic as the source language, write Arabic in the XML templates, ship `i18n/ar.po` as
  an identity file (`msgstr` equal to `msgid`) and `i18n/en.po` with the English text.
- Do not ship `i18n/<module>.pot`. If it exists and falls behind the `.po` files, Odoo drops the
  newer entries without a warning (matrix row "`.pot` merge drops entries"). To find terms that
  still lack a translation, export to a temporary file outside `i18n/` and compare by hand.
- Change the XML text and both `.po` files in the same commit. When a source text changes,
  remove the old `msgid` from both files.
- The full Arabic-source scheme is marked "not verified" in the matrix: on 19.0 it worked in a
  real project together with a `pre_init_hook` that activates `ar_001` before the data loads and
  code that keeps each view's Arabic text when the English terms are applied. Test it on the
  target version before relying on it. If it fails on a version, fall back to English templates
  with a normal `ar.po`, and record that in `tools/audit.md`.

## Development loop

- **Use a separate database and port.** Never develop or run tests on the client's live database
  or on the service's port (8069 by default). Run `odoo-bin` with its own `-d <dev_db>` and
  `--http-port`, and `--test-enable --test-tags /website_example --stop-after-init` for tests
  (command-line reference: [17.0](https://www.odoo.com/documentation/17.0/developer/reference/cli.html#cmdoption-odoo-bin-test-tags), [18.0](https://www.odoo.com/documentation/18.0/developer/reference/cli.html#cmdoption-odoo-bin-test-tags), [19.0](https://www.odoo.com/documentation/19.0/developer/reference/cli.html#cmdoption-odoo-bin-test-tags), [20.0](https://www.odoo.com/documentation/20.0/developer/reference/cli.html#cmdoption-odoo-bin-test-tags)).
- **Restart after a new asset file or any Python change.** The manifest (and its `assets` list)
  is cached per process, and Python code is imported once. A template that calls a Python method
  the running server has not loaded yet breaks the page with an error, so restart before you
  update the module on a running server.
- **After editing an existing asset file, drop the built bundles.** They are stored as
  attachments: `DELETE FROM ir_attachment WHERE url LIKE '/web/assets/%';` then reload the page
  without cache (Ctrl+Shift+R).
- **Renamed files beat the browser cache.** Static files under `/<module>/static/` are cached for
  one week without revalidation. A changed image or video that keeps its name can reach returning
  visitors a week late. Give a changed file a new name.
- **Bump `version` for Odoo.sh.** Odoo.sh updates a module on deploy only when its manifest
  `version` increases ("Production" in the Odoo.sh branches guide:
  [17.0](https://www.odoo.com/documentation/17.0/administration/odoo_sh/getting_started/branches.html#production),
  [18.0](https://www.odoo.com/documentation/18.0/administration/odoo_sh/getting_started/branches.html#production),
  [19.0](https://www.odoo.com/documentation/19.0/administration/odoo_sh/getting_started/branches.html#production),
  [20.0](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/branches.html#production)).
- **Install `rtlcss` on the server** (`npm install -g rtlcss`, on the PATH of the Odoo service)
  when the site has a right-to-left language. Without it the RTL bundles are not flipped: the
  editor's panels sit on the wrong side and, on 19.0, the Insert-block dialog showed an empty
  grey area.
- **Tours need Chrome and `websocket-client`.** Without the package Odoo skips the tour test
  instead of failing it, so a green run can hide a tour that never ran. The generated tour test
  skips with a clear reason when `websocket-client` is missing: check the skipped count in the
  test summary, and install `websocket-client` on the test host.

## Rules learned the hard way

These come from earlier Odoo 19.0 projects. Where the source matters, the rule says it: a browser
fact (MDN), a matrix row above, or "observed on Odoo 19.0 projects, not traced to Odoo source".
Re-check the observed ones on other versions.

- **Options write a class or a `data-*` attribute only.** The effect lives in SCSS or the
  interaction. Guard the contract with a test that reads both sides.
- **No `width`/`height` attributes on snippet `<img>`.** The editor's image Size option writes the
  chosen width as an inline style: the `ImageTools` "Size" buttons on
  [17.0](https://github.com/odoo/odoo/blob/17.0/addons/web_editor/views/snippets.xml#L745) and
  [18.0](https://github.com/odoo/odoo/blob/18.0/addons/web_editor/views/snippets.xml#L744),
  `resizeImage` on
  [19.0](https://github.com/odoo/odoo/blob/19.0/addons/html_editor/static/src/main/media/image_plugin.js#L272) and
  [20.0](https://github.com/odoo/odoo/blob/20.0/addons/html_editor/static/src/main/media/image_plugin.js#L245).
  That style overrides a `width` attribute, and a `height` attribute keeps the old height unless
  CSS resets it, so the resized image is stretched. Size the image in SCSS and reserve space with
  CSS `aspect-ratio`.
- **No `letter-spacing` on Arabic text.** A browser fact, not an Odoo one: letter-spacing breaks
  the joined letters of cursive scripts (MDN,
  [letter-spacing, internationalization concerns](https://developer.mozilla.org/en-US/docs/Web/CSS/letter-spacing#internationalization_concerns)).
  Scope it to English (`:lang(en)` or `[lang^="en"]`).
- **Logical CSS properties only** (`margin-inline-start`, `inset-inline-end`, `text-align:
  start`), so one stylesheet serves both directions.
- **Every snippet renders in the Insert-block panel without a website request.** Observed on Odoo
  19.0 projects, not traced to Odoo source: the panel was rendered from a backend request, and one
  failing snippet emptied the whole panel. Do not read
  `request.website` directly in a snippet template; use
  `env['website'].get_current_website()`, which also works without a frontend request
  ([19.0](https://github.com/odoo/odoo/blob/19.0/addons/website/models/website.py#L1386)).
- **An xpath into an Odoo template must match exactly one node.** Name the node by id or
  attribute instead of position (`[1]`), and test the xpath against the parent template, because
  an Odoo upgrade can reshape it. Odoo acts on the first match only and fails on no match (matrix
  row "Inheritance xpath").
- **Live content in a snippet stores settings, not data.** Keep the settings in `data-*`
  attributes and fetch the records with an interaction. Observed on Odoo 19.0 projects, not traced
  to Odoo source: a snippet that rendered records froze the data it had when it was dropped.
- **Keep a decision log** (`tools/audit.md`): for each fix, the report, the cause, the decision
  and how it was checked. Read it before changing something that looks odd.

## Using the tools together

The `odoo` stack data and two scripts work together. Run them from the skill folder.

1. **Rules:** search the `odoo` stack: `python scripts/search.py "<keyword>" --stack odoo`. Each
   rule says which Odoo versions it applies to. Read the rules for the area you are about to
   change.
2. **Generator** (new site):

   ```bash
   python scripts/odoo_theme.py <module> --odoo 17|18|19|20 [--name "<display>"] [--shop] [--colors "#hex,#hex,#hex,#hex,#hex"] [--heading-font "<Google font>"] [--body-font "<Google font>"] [--output-dir <dir>]
   ```

   It writes a minimal module for that version: manifest with the right bundles, layout, one
   complete example snippet with an option that toggles a class, ordered SCSS, `i18n/`, tests and
   a tour. `--shop` adds the `website_sale` dependency, `views/shop.xml` and
   `static/src/scss/shop.scss`. It refuses a folder that already has files, core Odoo module
   names and names that start with `theme_`; use `website_<name>`. Exit code 0 done, 2 refused.
3. **Checker** (existing module):

   ```bash
   python scripts/odoo_check.py <module_path> [--odoo 17|18|19|20] [--json]
   ```

   It reports the rule violations that can be found from the files, with the rule id. Exit code
   0 clean, 1 findings, 2 bad input. Run it after each change and before each commit.

Read the version from the manifest (`"19.0.1.0.0"` means 19). If it has no series, ask the user
which Odoo version runs the site.

### From `--design-system` to the generator

`python scripts/search.py "<product> <style>" --design-system` prints a COLORS block and a
TYPOGRAPHY block. The generator wants the five colours in Odoo's palette order, which the
generated `primary_variables.scss` writes as `o-color-1` to `o-color-5` (see the "Default
palette `base-1`" row: colour 1 is the brand colour, 2 the secondary, 3 a light surface, 4 white
or the page background, 5 the dark colour):

| Slot | Meaning in Odoo's palette | Take from `--design-system` |
|---|---|---|
| 1 | brand colour | Primary |
| 2 | secondary colour | Secondary |
| 3 | light surface | Muted |
| 4 | page background | Background |
| 5 | dark colour: Bootstrap `$dark`, which many palettes use for headings | Foreground |

Slot 5 is not the body text colour. Odoo computes the body text so it contrasts with the
background (`$dark` and `$body-color` in `bootstrap_overridden.scss`:
[17.0](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/bootstrap_overridden.scss#L20), [18.0](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/bootstrap_overridden.scss#L20), [19.0](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/bootstrap_overridden.scss#L20), [20.0](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/bootstrap_overridden.scss#L20);
body text [17.0](https://github.com/odoo/odoo/blob/17.0/addons/website/static/src/scss/bootstrap_overridden.scss#L70), [18.0](https://github.com/odoo/odoo/blob/18.0/addons/website/static/src/scss/bootstrap_overridden.scss#L73), [19.0](https://github.com/odoo/odoo/blob/19.0/addons/website/static/src/scss/bootstrap_overridden.scss#L74), [20.0](https://github.com/odoo/odoo/blob/20.0/addons/website/static/src/scss/bootstrap_overridden.scss#L74)).
The design system's Accent/CTA, Card and Muted Foreground colours are not carried over: Odoo's
palette has no slot for them.

Pass them as `--colors "<Primary>,<Secondary>,<Muted>,<Background>,<Foreground>"`. Pass the
heading font of the TYPOGRAPHY block as `--heading-font` and the body font as `--body-font`
(both are Google Fonts family names). The values land in `web._assets_primary_variables`, so the
client changes them later in the Theme tab of the editor.

### Other facts the generated module depends on

- The tour test skips with a reason when `websocket-client` is not installed; check the skipped
  count, and install it, or a green run can hide a tour that never ran.
- Install `rtlcss` on the server when the site has an RTL language such as Arabic.
- Bump the manifest `version` on every deploy to Odoo.sh.
- Static files are cached for about a week: give a changed image or video a new name. Do not
  rename bundled SCSS or JS: after editing one, drop the built bundles ("Development loop").

## Odoo 19 trial (2026-12-07)

The generator was tested on a real Odoo 19.0 install, on a throwaway PostgreSQL cluster, a new
database per module and HTTP port 8170 (never the live service or its databases).

```sh
python scripts/odoo_theme.py website_trial --odoo 19 --name "ثيم تجريبي" --output-dir <addons>
python scripts/odoo_theme.py website_trial_shop --odoo 19 --shop --output-dir <addons>
python scripts/odoo_check.py <addons>/website_trial --odoo 19        # no findings
odoo-bin --db_host=<host> --db_port=<port> --db_user=<user> --data-dir=<dir> \
  --addons-path=<odoo>/odoo/addons,<addons> --http-port=8170 --log-level=info \
  --screenshots=<dir> -d <new_db> -i website_trial \
  --test-enable --test-tags /website_trial --stop-after-init
```

- **Install and tests.** Both modules install with no SCSS, asset, view or translation warning.
  The guards and the install tests pass: both languages are active, the snippet renders, the
  Arabic source stays under `ar_001` and `en_US` holds the English. On `/ar` the page has
  `dir="rtl"` and the RTL bundle is built by `rtlcss` with the module's rules.
- **Editor check** (by hand, shop module): the hero is in the Intro group and inserts; its
  "Tinted background" option toggles `o_website_trial_shop_hero_tinted`, which survives the save
  on `/` and `/ar`; a new palette in the Theme tab changes `--o-color-1` and the hero tint
  follows. A block inserted while editing in English keeps its English text on `/ar` until it is
  translated: normal Odoo behaviour for new content.
- **Tour.** It runs (not skipped) but fails on the Windows test machine: the browser freezes at
  the first click inside the editor iframe (Chrome 159, Edge 158, headless or not). Odoo's own
  `website` `TestSnippets` tours freeze at the same step there, so this is a limit of that
  environment. The tour still needs a run on Linux or runbot.
- **Fixed after the trial.** The manifest had no `author`: Odoo 19.0/20.0 log "Missing `author`
  key" on every load and 17.0/18.0 credit the module to Odoo S.A.; the generator now writes
  Odoo's scaffold placeholder `'author': 'My Company'` with proof links.
- **Windows tips.** In Git Bash set `MSYS_NO_PATHCONV=1`, or `--test-tags /<module>` becomes a
  Windows path and no module test runs. Set `PYTHONUTF8=1`, or the log file is written in the
  locale code page and tour lines fail to log. Pass `--screenshots=<dir>` to keep Chrome logs and
  screenshots where you want them. Do not use `--dev=xml` when checking `/en`: it reads views from
  the files and shows the Arabic source.
