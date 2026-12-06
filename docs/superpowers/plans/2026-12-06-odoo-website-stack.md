# Odoo Website Stack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Teach the UI UX Pro Max skill to work on Odoo 17–20 websites: an `odoo` stack with rules, project detection, a theme-skeleton generator and a module checker.

**Architecture:** A new `odoo` stack CSV registered in `core.py` like the other 23 stacks, with a validator contract widened for multi-version rows. Three new stdlib-only scripts in `src/ui-ux-pro-max/scripts/`: `odoo_rules.py` (shared checks + version profiles), `odoo_check.py` (checker CLI), `odoo_theme.py` (generator CLI, file templates in `odoo_templates.py`). Odoo versions fall into two profiles: `legacy` (17.0, 18.0: `web_editor`, `publicWidget`) and `builder` (19.0, 20.0: `html_builder`, `Interaction`). A hand-written Claude-only reference `references/odoo-website.md` carries the verified version matrix.

**Tech Stack:** Python 3 stdlib (`ast`, `xml.etree`, `re`, `string.Template`, `unittest`/pytest), CSV data, Node sync script (`cli/scripts/sync-assets.mjs`), Odoo 19 Community at `C:\Program Files\Odoo 19.0.20260829` for the real trial.

**Spec:** `docs/superpowers/specs/2026-12-06-odoo-website-stack-design.md` (Arabic). Read it before starting.

## Global Constraints

- Source of truth `src/ui-ux-pro-max/`. After any change there run `cd cli && npm run sync:assets`, then `npm run check:assets` must pass. `.claude/skills/ui-ux-pro-max/SKILL.md` and `references/` are hand-edited directly.
- Python stdlib only. Scripts run as `python` on Windows. Any CLI that prints must wrap stdout/stderr in UTF-8 exactly like `search.py:56-59`.
- Versions = branches `17.0`, `18.0`, `19.0`, `20.0` of `github.com/odoo/odoo` only. No `saas-*`, no `master`. Current version for `STACK_CURRENT_*` = 20.
- Every version-specific claim (rule, template, matrix cell) carries a link `https://github.com/odoo/odoo/blob/<N>.0/<path>` (or `www.odoo.com/documentation/<N>.0/...`) that proves it. No guessing.
- Privacy: nothing from client projects enters the repo: no client/brand names, domains, texts, images, code copied verbatim. Example names are fictional (`theme_example`). Client projects may be read for lessons (paths in spec "أسئلة حُسمت"). The denylist of client names lives outside the repo at `C:\Users\saleh-xl\AppData\Local\Temp\claude\s\050701333168\scratchpad\odoo-denylist.txt` (one term per line, created in Task 1) and is grepped against staged files before every commit.
- Odoo editor contract (from the model project): an editor option writes only a class or a `data-*` attribute; the effect lives in SCSS or the interaction. No `width`/`height` on snippet `<img>`. No `letter-spacing` on Arabic text. Logical CSS properties only.
- Arabic is the source language: templates in Arabic, `ar.po` = identity file (`msgstr` == `msgid`), `en.po` = translation, **no `.pot`** in `i18n/`.
- Theme colours/fonts plug into Odoo's palette and font system (`web._assets_primary_variables`) so the client edits them in the editor's Theme tab. Theme SCSS derives from Odoo variables, no hard-coded brand colours.
- Odoo reference, `odoo_theme.py`, `odoo_check.py` are pointed to from the Claude Code `SKILL.md` only. Installer (`cli/src`) and platform templates are not changed beyond the stack-count text (Task 2).
- Real trial only on Odoo 19, on a new database and an HTTP port other than 8069; the running service and its databases are never touched. Ask the owner before installing `websocket-client` or `rtlcss`.
- Work on local `main`. Commit after each task. No push, no PR unless the owner asks. Git `user.name`/`user.email` must be set by the owner before the first commit (they are not set today).

## Verified facts (2026-12-06, raw files of `odoo/odoo`)

| | 17.0 | 18.0 | 19.0 | 20.0 |
|---|---|---|---|---|
| `addons/web/static/src/public/interaction.js` | absent | absent | present | present |
| `addons/html_builder` | absent | absent | present | present |
| `addons/web_editor` | present | present | absent | absent |
| editor bundles in `addons/website/__manifest__.py` | `website.assets_wysiwyg`, `website.assets_wysiwyg_inside` | same as 17 | `website.website_builder_assets`, `website.assets_inside_builder_iframe`, `html_builder.iframe_add_dialog` | as 19, plus `website.assets_theme_colors_preview` |
| `web._assets_primary_variables`, `web._assets_frontend_helpers`, `web.assets_frontend`, `web.assets_tests` | yes | yes | yes | yes |

Everything else in the matrix (snippet registration, option registration, palette/font variables, i18n loading) is verified in Task 1.

## Review Focus

1. **Arabic and spaces in paths and content on a Windows console** (a folder like `D:\مشاريع عميل\...`, Arabic template text): CLIs must not crash with `UnicodeEncodeError` and must write files as UTF-8. Tests: `test_check_cli_arabic_path_utf8` (Task 4), `test_generate_arabic_display_name` (Task 5).
2. **Output folder already exists and is not empty**: the generator refuses and writes nothing (no half-written module). Test: `test_refuses_non_empty_output_dir_and_writes_nothing` (Task 5).
3. **Bad module name** (uppercase, dash, starts with digit, or an Odoo core name like `website`, `web`, `theme_default`): rejected with exit 2 before writing. Test: `test_rejects_invalid_or_core_module_name` (Task 5).
4. **Checker on a folder that is not an Odoo module, or a manifest with no version**: exit 2 with a clear message; with no version and no `--odoo`, version-specific checks are skipped and reported as skipped, not silently passed. Tests: `test_check_not_a_module_exits_2`, `test_unknown_version_skips_version_checks` (Task 4).
5. **Checker false positives on correct code**: `letter-spacing` scoped to English (`:lang(en)` / `[lang^="en"]`), physical properties inside comments, the generated skeleton itself. Tests: `test_letter_spacing_scoped_to_english_is_allowed`, `test_comments_are_ignored` (Task 4), `test_generated_module_passes_checker` (Tasks 5–7).

---

### Task 1: Verify the version matrix and write the Odoo reference

**Files:**
- Create: `.claude/skills/ui-ux-pro-max/references/odoo-website.md`
- Create (outside repo): `C:\Users\saleh-xl\AppData\Local\Temp\claude\s\050701333168\scratchpad\odoo-denylist.txt`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_reference.py`

**Interfaces:**
- Produces: the reference file with a section `## Version matrix` whose table has columns `17.0 | 18.0 | 19.0 | 20.0`; every cell that names an API ends with a `github.com/odoo/odoo/blob/<N>.0/...` link. Later tasks copy bundle names, template ids, JS module paths and SCSS variable names from this table only.

- [ ] **Step 1: Build the denylist** from the client project folder names, module names, `__manifest__.py` `name`/`author` fields and the brand names seen in those projects (read-only). Never commit it.
- [ ] **Step 2: Write the failing test** `test_reference_matrix_has_links_for_every_version`: reads the reference, finds the `## Version matrix` table, asserts each of `17.0`, `18.0`, `19.0`, `20.0` appears in the header and that the table contains at least one `https://github.com/odoo/odoo/blob/<N>.0/` link per version; `test_reference_has_no_denylisted_terms`: skipped when the denylist file is absent, else asserts no term (case-insensitive) occurs. The test file lives in `src/.../tests` and locates the reference via `Path(__file__).resolve().parents[4] / ".claude/skills/ui-ux-pro-max/references/odoo-website.md"`; skip if that path does not exist (the mirrored copy under `.claude/skills` runs from a different depth — compute the repo root by walking up to the folder containing `.claude`).
- [ ] **Step 3: Run** `python -m pytest src/ui-ux-pro-max/scripts/tests/test_odoo_reference.py -v` → FAIL (file missing).
- [ ] **Step 4: Verify from source, per branch, and record with links:**
  - public JS: `publicWidget` registry path (17/18) vs `Interaction` class + `registry.category("public.interactions")` (19/20), and whether interactions skip edit mode (`edit` registry / `website.edit_interactions` or equivalent).
  - snippet registration: the template inherited to add a snippet to the Insert-block panel and the exact `t-snippet`/`t-thumbnail` syntax per version.
  - snippet options: XML `website.snippet_options` + JS options (17/18) vs `html_builder` plugin/option classes and how a theme registers them (19/20); the option kind that toggles a class (`selectClass`/`classAction` or equivalent) per version.
  - palette and fonts: `$o-color-palettes`, `$o-selected-color-palettes-names`, `$o-theme-font-configs`, `$o-website-values-palettes` (names and shape) in `addons/website/static/src/scss/` per version.
  - header/footer templates the theme may extend and the `website.layout` hook per version.
  - i18n: in `odoo/tools/translate.py`, `PoFileReader` merging `<module>.pot` and dropping `obsolete` entries; whether `en_US` `.po` files are loaded (`load_language`/`_load_module_terms`) per version.
  - homepage: the `website.homepage` view record and how `noupdate` protects it.
  - tour tests: `web_tour.tours` registry path and `HttpCase.start_tour` signature per version.
- [ ] **Step 5: Write the reference**: why the in-Odoo theme approach; module layout; the matrix; dev loop (separate DB and port, restart after new asset file or Python change, delete `ir_attachment` rows with `url like '/web/assets/%'` after editing an existing asset, bump `version` for Odoo.sh, renamed static files beat the one-week cache); `rtlcss` on the server; how `--stack odoo`, `odoo_theme.py`, `odoo_check.py` are used together (filled in by Task 8 if commands change). English, plain language.
- [ ] **Step 6: Run** the test → PASS.
- [ ] **Step 7: Commit** (`docs(odoo): add verified Odoo 17-20 reference`) after `git diff --cached --name-only | xargs grep -i -F -f <denylist>` returns nothing.

### Task 2: Register the `odoo` stack and widen the validator contract

**Files:**
- Create: `src/ui-ux-pro-max/data/stacks/odoo.csv` (header + 3 seed rows, one per category Module Structure / Assets / Editor Options)
- Modify: `src/ui-ux-pro-max/scripts/core.py` (`STACK_CONFIG`, `STACK_CURRENT_VERSIONS`, `STACK_CURRENT_APPLICABILITY`, `_STACK_QUERY_NAMES`)
- Modify: `src/ui-ux-pro-max/scripts/validate_data.py` (`STACK_OFFICIAL_HOSTS`, `_check_stack_freshness_contract`)
- Modify: `scripts/smoke-stacks.sh` (default count 24, `odoo)` query), `src/ui-ux-pro-max/scripts/tests/fixtures/relevance-cases.json` (add `odoo` to the stacks list), every "23 stacks" / "23 technology stacks" string (`.claude-plugin/plugin.json`, `SKILL.md` lines 3 and 8, `src/ui-ux-pro-max/templates/platforms/*.json`, `cli/tests/e2e/agent-query-contract.spec.ts`, `AGENTS.md`, `.github/copilot-instructions.md`, `CLAUDE.md` stacks list, `templates/base/skill-content.md` stacks list), `data/catalog-summary.json` via `python scripts/generate-catalog-summary.py`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_stack.py`

**Interfaces:**
- Produces: `STACK_CONFIG["odoo"] == {"file": "stacks/odoo.csv"}`; `STACK_CURRENT_VERSIONS["odoo"] == (20,)`; `STACK_CURRENT_APPLICABILITY["odoo"] == "odoo"`; `_STACK_QUERY_NAMES["odoo"] == r"odoo"`; `STACK_OFFICIAL_HOSTS["odoo"] == {"www.odoo.com", "github.com"}`; module constant `ODOO_APPLIES_TO_RE` in `validate_data.py`.
- `Applies To` format for odoo rows (my call, fixed here): `odoo <N>.0` (one version), `odoo <A>.0-<B>.0` (inclusive range), or `odoo <N>.0+` (N and later); N in 17..20. Regex: `^odoo (1[7-9]|20)\.0(\+|-(1[7-9]|20)\.0)?$`.

- [ ] **Step 1: Write failing tests**: `test_odoo_registered` (keys above with the exact values); `test_odoo_search_returns_rows` (`search_stack("editor option class", "odoo")` returns ≥1 row); `test_odoo_applies_to_format` (every row matches `ODOO_APPLIES_TO_RE`; a row with `odoo 16.0` or `odoo 19` makes `validate_data` report a problem); `test_odoo_high_rows_have_official_links` (Critical/High rows: host in `{"www.odoo.com","github.com"}` and, for github, path starts with `/odoo/odoo/blob/1[7-9].0/` or `/odoo/odoo/blob/20.0/`).
- [ ] **Step 2: Run** `python -m pytest src/ui-ux-pro-max/scripts/tests/test_odoo_stack.py -v` → FAIL.
- [ ] **Step 3: Implement** the registrations; in `_check_stack_freshness_contract`, for `stack == "odoo"` replace the `startswith(expected)` check with `ODOO_APPLIES_TO_RE.match` (other stacks unchanged). Seed rows use facts from Task 1's reference only.
- [ ] **Step 4: Update counts** 23 → 24 and add `odoo` to every stacks list named in Files; add `odoo) echo "Odoo website snippet editor option" ;;` to `smoke-stacks.sh`; regenerate the catalog summary.
- [ ] **Step 5: Run** the new test → PASS, then `cd cli && npm run sync:assets && npm run verify:data` → all green (this includes `smoke:stacks`, `evaluate:relevance`, `test:python`). If `evaluate:relevance` needs a baseline refresh for the new stack, follow the procedure in `scripts/evaluate-relevance.py --help` and commit the refreshed baseline.
- [ ] **Step 6: Commit** (`feat(odoo): register odoo stack`) after the denylist grep.

### Task 3: Write the Odoo rule set

**Files:**
- Modify: `src/ui-ux-pro-max/data/stacks/odoo.csv`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_stack.py` (extend)

**Interfaces:**
- Produces: stable rule numbers (`No`) that `odoo_rules.py` cites. Fixed numbers (my call): `1` letter-spacing on Arabic, `2` width/height on snippet images, `3` physical CSS properties, `4` `outline: none`, `5` assets bundle for the version, `6` manifest version prefix, `7` no `.pot` with Arabic source, `8` interaction API for the version, `9` editor options write class/`data-*` only. Rows 10+ are free.

- [ ] **Step 1: Extend tests**: `test_odoo_rule_categories_covered` (each spec category present: Module Structure, Assets, Snippets, Editor Options, Interactions, RTL & Arabic, Pages & Homepage, Deploy & Cache, Forms, Testing, Performance & A11y); `test_odoo_checker_rule_numbers_exist` (rows 1–9 exist and their `Guideline` matches the topics above); `test_odoo_rows_have_no_denylisted_terms` (skip without denylist).
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Write rows** (target 35–50): lessons from the spec table and the model project's decision log, generalised; fictional names in `Code Good`/`Code Bad`; per-row `Applies To` per the Task 2 format; Docs URL from Task 1's links; `Verified At` = the day verified.
- [ ] **Step 4: Run** the test and `cd cli && npm run sync:assets && npm run verify:data` → green.
- [ ] **Step 5: Commit** (`feat(odoo): add Odoo website rules`) after the denylist grep.

### Task 4: Shared checks and the checker CLI

**Files:**
- Create: `src/ui-ux-pro-max/scripts/odoo_rules.py`, `src/ui-ux-pro-max/scripts/odoo_check.py`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_check.py` (fixtures built in `tempfile.TemporaryDirectory`)

**Interfaces:**
- Produces (in `odoo_rules.py`):
  - `SUPPORTED_VERSIONS = (17, 18, 19, 20)`; `profile_for(version: int) -> str` → `"legacy"` for 17/18, `"builder"` for 19/20, `ValueError` otherwise.
  - `PROFILE_BUNDLES: dict[str, dict[str, str]]` — keys `"frontend"`, `"primary_variables"`, `"editor"`, `"editor_iframe"`, `"tests"`; values from Task 1's matrix.
  - `@dataclass(frozen=True) class Finding: rule: int; path: str; line: int; message: str`
  - `read_manifest(module_dir: Path) -> dict` (`ast.literal_eval`; `ValueError` if missing/invalid).
  - `detect_version(manifest: dict) -> int | None` (first part of `version` when it has ≥3 dot parts and the first is in `SUPPORTED_VERSIONS`).
  - `check_module(module_dir: Path, version: int | None) -> tuple[list[Finding], list[str]]` — findings, and names of checks skipped for lack of a version.
- `odoo_check.py`: `main(argv: list[str] | None = None) -> int`; usage `python odoo_check.py <module_path> [--odoo 17|18|19|20] [--json]`; exit 0 = no findings, 1 = findings, 2 = not a module / bad args. Text output one line per finding: `<path>:<line>: [odoo #<rule>] <message>`; `--json` prints `{"version": N|null, "findings": [...], "skipped": [...]}`.
- Checks: rule 1 (`letter-spacing` with a non-zero value in `.scss`/`.css` unless the enclosing selector contains `:lang(en` or `[lang^="en"]`/`[lang="en`); 2 (`<img` with `width=`/`height=` attribute in `views/**/*.xml`); 3 (`margin-left|margin-right|padding-left|padding-right|border-left|border-right|left:|right:|float: left|float: right|text-align: left|text-align: right` in styles); 4 (`outline: none|0`); 5 (bundle keys in manifest `assets` not valid for the profile, e.g. `website.website_builder_assets` on legacy, `website.assets_wysiwyg`/`web_editor.*` on builder); 6 (`version` not starting `<N>.0.`); 7 (`i18n/*.pot` present together with `en.po`); 8 (builder profile importing `@web/legacy/js/public/public_widget`; legacy profile importing `@web/public/interaction`). Comments (`//`, `/* */`, `<!-- -->`) are stripped before matching.

- [ ] **Step 1: Write failing tests**: one positive + one negative fixture per rule 1–8 asserting `Finding.rule`; `test_letter_spacing_scoped_to_english_is_allowed`; `test_comments_are_ignored`; `test_check_not_a_module_exits_2`; `test_unknown_version_skips_version_checks` (no version, no `--odoo` → rules 5, 6, 8 listed in `skipped`, exit 0 for an otherwise clean module); `test_cli_flag_overrides_manifest_version`; `test_json_output_shape`; `test_check_cli_arabic_path_utf8` (module under a temp folder named `مجلد تجريبي` with an Arabic XML string; `main([...])` returns 0 and captured stdout decodes as UTF-8).
- [ ] **Step 2: Run** `python -m pytest src/ui-ux-pro-max/scripts/tests/test_odoo_check.py -v` → FAIL.
- [ ] **Step 3: Implement** `odoo_rules.py` then `odoo_check.py` (UTF-8 stdout wrapper as in `search.py:56-59`).
- [ ] **Step 4: Run** → PASS; `cd cli && npm run sync:assets && npm run verify:data` → green.
- [ ] **Step 5: Commit** (`feat(odoo): add Odoo module checker`).

### Task 5: Generator, `builder` profile (19.0/20.0)

**Files:**
- Create: `src/ui-ux-pro-max/scripts/odoo_templates.py`, `src/ui-ux-pro-max/scripts/odoo_theme.py`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_theme.py`

**Interfaces:**
- Consumes: `odoo_rules.profile_for`, `PROFILE_BUNDLES`, `check_module`.
- Produces:
  - `odoo_templates.render(profile: str, ctx: dict[str, str], shop: bool) -> dict[str, str]` — relative POSIX path → file text. `ctx` keys: `module`, `display_name`, `odoo` (e.g. `"19"`), `colors` (5 hex values joined by `,`), `heading_font`, `body_font`.
  - `odoo_theme.generate_theme(module: str, odoo: int, display_name: str, output_dir: Path, shop: bool = False, colors: tuple[str, ...] | None = None, heading_font: str | None = None, body_font: str | None = None) -> Path` — returns `output_dir / module`.
  - `odoo_theme.main(argv=None) -> int`; usage `python odoo_theme.py <module> --odoo 17|18|19|20 [--name "<display>"] [--shop] [--colors "#hex,#hex,#hex,#hex,#hex"] [--heading-font "<Google font>"] [--body-font "<Google font>"] [--output-dir <dir>]`; exit 0 ok, 2 invalid input/refused.
- Module name rule: `^[a-z][a-z0-9_]{2,}$` and not in `CORE_MODULE_NAMES = {"web", "website", "website_sale", "website_blog", "website_crm", "website_mass_mailing", "base", "mail", "portal", "theme_default", "html_builder", "web_editor", "html_editor"}`.
- Defaults (my call): `display_name` = module title-cased; `colors` = Odoo's default palette for that version (taken from Task 1); fonts unset → no font override emitted.
- Skeleton contents (builder): `__init__.py`, `__manifest__.py` (version `<N>.0.1.0.0`, depends `website`, `license` `LGPL-3`, `pre_init_hook`/`post_init_hook`, assets in the builder bundles), `hooks.py` (Arabic-source i18n mechanism per Task 1; activate `ar_001` and `en_US` on the website), `views/layout.xml` (header, footer, language switcher), `views/snippets/s_<module>_hero.xml` + `views/snippets/snippets.xml` (registration), `static/src/scss/primary_variables.scss` (palette + fonts in Odoo's variables), `static/src/scss/{tokens,typography,components,layout}.scss`, `static/src/snippets/s_<module>_hero/{hero.scss,hero.js}` (Interaction), `static/src/website_builder/` (one option toggling a class), `i18n/ar.po` (identity), `i18n/en.po`, `tests/__init__.py`, `tests/test_install.py`, `tests/test_guards.py` (runs the same checks as `odoo_check.check_module` on its own module), `static/tests/tours/<module>_editor.js` + tour test, `README.md`, `tools/audit.md` (empty log with a heading).

- [ ] **Step 1: Write failing tests** (parametrised over 19, 20): `test_generates_expected_file_set`; `test_manifest_is_literal_and_versioned` (`ast.literal_eval`, version `19.0.1.0.0`/`20.0.1.0.0`, only builder bundle keys); `test_xml_files_parse`; `test_no_pot_and_identity_ar_po`; `test_colors_and_fonts_land_in_primary_variables` (given `--colors` and fonts, `primary_variables.scss` contains them, no other SCSS file contains a hex colour); `test_generated_module_passes_checker` (`check_module(..., odoo)` → no findings); `test_refuses_non_empty_output_dir_and_writes_nothing` (pre-existing file stays the only file); `test_rejects_invalid_or_core_module_name` (`Bad-Name`, `1theme`, `website` → exit 2, nothing written); `test_generate_arabic_display_name` (`--name "ثيم تجريبي"` in a folder with Arabic and spaces; files read back as UTF-8 contain the name).
- [ ] **Step 2: Run** `python -m pytest src/ui-ux-pro-max/scripts/tests/test_odoo_theme.py -v` → FAIL.
- [ ] **Step 3: Implement** templates (`string.Template`, `$`-escaped SCSS) and the generator; write to a temp sibling folder then rename, so a failure leaves nothing.
- [ ] **Step 4: Run** → PASS; sync + `npm run verify:data` → green.
- [ ] **Step 5: Commit** (`feat(odoo): generate Odoo 19/20 theme skeleton`).

### Task 6: Generator, `legacy` profile (17.0/18.0)

**Files:**
- Modify: `src/ui-ux-pro-max/scripts/odoo_templates.py`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_theme.py` (extend parametrisation to 17, 18)

**Interfaces:**
- Consumes: Task 5's `render`/`generate_theme` unchanged.
- Legacy differences (from Task 1's matrix): snippet JS as `publicWidget` with edit-mode guard; snippet option as `website.snippet_options` XML + option JS in the legacy editor bundle; tour registration per 17/18; no `static/src/website_builder/`.

- [ ] **Step 1: Extend tests** to 17 and 18 for every test in Task 5, plus `test_legacy_has_no_builder_files` (no path under `static/src/website_builder/`, no builder bundle key).
- [ ] **Step 2: Run** → FAIL for 17/18.
- [ ] **Step 3: Implement** the legacy templates.
- [ ] **Step 4: Run** → PASS; sync + `npm run verify:data` → green.
- [ ] **Step 5: Commit** (`feat(odoo): generate Odoo 17/18 theme skeleton`).

### Task 7: `--shop` option

**Files:**
- Modify: `src/ui-ux-pro-max/scripts/odoo_templates.py`
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_theme.py` (extend)

**Interfaces:**
- `--shop` adds `website_sale` to `depends`, `views/shop.xml` (product-card and shop-page template inherits verified in Task 1's reference for that version) and `static/src/scss/shop.scss`.

- [ ] **Step 1: Write failing tests** (all four versions): `test_shop_adds_website_sale_and_files`; `test_shop_module_passes_checker`; `test_without_shop_no_sale_dependency`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement**; add the shop template ids to the reference matrix with links if Task 1 did not cover them.
- [ ] **Step 4: Run** → PASS; sync + `npm run verify:data` → green.
- [ ] **Step 5: Commit** (`feat(odoo): add --shop to theme generator`).

### Task 8: Teach the skill to detect Odoo and use the tools

**Files:**
- Modify: `.claude/skills/ui-ux-pro-max/SKILL.md` (stack detection list, Available stacks, an "Odoo websites" subsection pointing to `references/odoo-website.md`, `scripts/odoo_theme.py`, `scripts/odoo_check.py`)
- Modify: `src/ui-ux-pro-max/templates/base/skill-content.md` (detection line + `odoo` in Available stacks only; no reference or script mention)
- Modify: `.claude/skills/ui-ux-pro-max/references/odoo-website.md` (final command examples)
- Test: `src/ui-ux-pro-max/scripts/tests/test_odoo_skill_docs.py`

**Interfaces:**
- Detection text (fixed): a folder with `__manifest__.py` whose `depends` includes `website` → stack `odoo`; version = first part of `version`; ask the user if absent. New site → `python scripts/odoo_theme.py ...` with colours/fonts from `--design-system`; existing module → `python scripts/odoo_check.py <module>` then `--stack odoo` searches.

- [ ] **Step 1: Write failing tests**: `test_skill_md_mentions_odoo_detection_and_tools` (SKILL.md contains `__manifest__.py`, `--stack odoo`, `odoo_theme.py`, `odoo_check.py`, `references/odoo-website.md`); `test_shared_template_has_no_claude_only_tools` (`skill-content.md` contains `odoo` in the stacks list and does not contain `odoo_theme.py`/`odoo_check.py`); `test_skill_script_paths` still passes.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Edit** the two files and the reference.
- [ ] **Step 4: Run** → PASS; sync + `npm run verify:data` → green; `python -m pytest .claude/skills -v` → green.
- [ ] **Step 5: Commit** (`feat(odoo): detect Odoo projects in the skill`).

### Task 9: Real trial on Odoo 19

**Files:**
- Modify (only if the trial finds a defect): generator/templates/rules from Tasks 4–7, with a regression test in the owning test file.
- Record: a dated "Odoo 19 trial" section in `references/odoo-website.md` (commands and outcome, no machine secrets).

**Interfaces:**
- Odoo: `C:\Program Files\Odoo 19.0.20260829\python\python.exe` + `server\odoo-bin`, config `server\odoo.conf` read for DB host/user only (never edited). Database `uipro_odoo19_trial` (new). HTTP port 8170. Addons path = Odoo's default addons + a scratch folder holding the generated modules.

- [ ] **Step 1: Check prerequisites**: `websocket-client` importable by Odoo's Python, Chrome present, `rtlcss` on PATH. If any is missing, stop and ask the owner before installing.
- [ ] **Step 2: Generate** `theme_trial` (`--odoo 19 --name "ثيم تجريبي"`) and `theme_trial_shop` (`--odoo 19 --shop`) into the scratch folder.
- [ ] **Step 3: Install + test** each on the trial DB: `odoo-bin -c <conf> -d uipro_odoo19_trial --addons-path=<odoo addons>,<scratch> -i theme_trial --test-enable --test-tags /theme_trial --http-port=8170 --stop-after-init --without-demo=all` → exit 0, log shows tests ran, 0 failed, 0 errors (tours not skipped). Repeat for `theme_trial_shop` (fresh DB `uipro_odoo19_trial_shop`).
- [ ] **Step 4: Editor check** in the browser pane at `http://localhost:8170` (trial DB admin login set at DB creation, a test value): insert the hero snippet, toggle its option, save, reload → class persisted; switch to `/en` → English text; Theme tab palette change → hero colours follow.
- [ ] **Step 5: Drop** both trial databases.
- [ ] **Step 6: Commit** fixes + reference section (`test(odoo): verify skeleton on Odoo 19`).

### Task 10: Final verification

- [ ] **Step 1:** `cd cli && npm run sync:assets && npm run verify:data` → green.
- [ ] **Step 2:** `python -m pytest .claude/skills -v` → green.
- [ ] **Step 3:** Denylist grep over `git diff 9b553f6 --name-only` files → nothing.
- [ ] **Step 4:** Spec walk: each item in the spec's components 1–6 and "التحقق" maps to a passing test or the Task 9 record; list any gap to the owner.
