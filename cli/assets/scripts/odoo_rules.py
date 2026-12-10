#!/usr/bin/env python3
"""Shared Odoo website-module checks and version profiles.

Used by odoo_check.py (the checker CLI) and by the theme generator. Python stdlib only.
Bundle names come from the version matrix of references/odoo-website.md (Odoo branches 17.0-20.0).
"""

import ast
import re
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_VERSIONS = (17, 18, 19, 20)

PROFILE_BUNDLES = {
    "legacy": {  # 17.0 and 18.0
        "frontend": "web.assets_frontend",
        "primary_variables": "web._assets_primary_variables",
        "editor": "website.assets_wysiwyg",
        "editor_iframe": "",  # no builder iframe bundle before 19.0
        "tests": "web.assets_tests",
    },
    "builder": {  # 19.0 and 20.0
        "frontend": "web.assets_frontend",
        "primary_variables": "web._assets_primary_variables",
        "editor": "website.website_builder_assets",
        "editor_iframe": "website.assets_inside_builder_iframe",
        "tests": "web.assets_tests",
    },
}

# Bundle keys that exist only on the other side of the 18.0/19.0 split (matrix row "Editor bundle").
_INVALID_BUNDLES = {
    "legacy": ("website.website_builder_assets", "website.assets_inside_builder_iframe",
               "website.assets_theme_colors_preview", "html_builder."),
    "builder": ("website.assets_wysiwyg", "web_editor."),
}
# New in 20.0 only (matrix row "Editor bundle").
_BUNDLES_FROM_20 = ("website.assets_theme_colors_preview",)

RULE_NAMES = {
    1: "letter-spacing", 2: "img width/height", 3: "physical CSS", 4: "outline removal",
    5: "bundle keys", 6: "manifest version", 7: "i18n .pot", 8: "public JS import",
}
VERSION_RULES = (5, 6, 8)

_STYLE_SUFFIXES = (".scss", ".css")
_IMPORT_BY_PROFILE = {
    "builder": "@web/legacy/js/public/public_widget",
    "legacy": "@web/public/interaction",
}


@dataclass(frozen=True)
class Finding:
    rule: int
    path: str
    line: int
    message: str


def profile_for(version):
    if version in (17, 18):
        return "legacy"
    if version in (19, 20):
        return "builder"
    raise ValueError(f"unsupported Odoo version: {version!r} (supported: 17, 18, 19, 20)")


def read_manifest(module_dir):
    path = Path(module_dir) / "__manifest__.py"
    try:
        data = ast.literal_eval(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError) as exc:
        raise ValueError(f"cannot read manifest {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"manifest {path} is not a dict")
    return data


def detect_version(manifest):
    parts = str(manifest.get("version", "")).split(".")
    if len(parts) >= 3 and parts[0].isdigit() and int(parts[0]) in SUPPORTED_VERSIONS:
        return int(parts[0])
    return None


# ---------------------------------------------------------------- comment stripping

def _blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_style_comments(text, line_comments=True):
    """Blank out comments, keeping every newline (line numbers stay correct).

    One pass: quoted strings and url(...) bodies are copied as they are, so a `//` or `/*` inside
    them never starts a comment. `//` comments apply to SCSS and JS only (line_comments=True).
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


def strip_xml_comments(text):
    return re.sub(r"<!--.*?-->", _blank, text, flags=re.S)


# ---------------------------------------------------------------- style declarations

def iter_declarations(text):
    """Yield (line, selectors, declaration) for each declaration of comment-free CSS/SCSS."""
    stack, buf, buf_line = [], [], 0
    line, depth, quote, i, n = 1, 0, "", 0, len(text)

    def flush():
        decl = "".join(buf).strip()
        buf.clear()
        return decl

    while i < n:
        ch = text[i]
        if not ch.isspace() and not any(part.strip() for part in buf):
            buf_line = line
        if ch == "\n":
            line += 1
        if quote:
            if ch == quote:
                quote = ""
            buf.append(ch)
        elif ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch == "#" and text[i + 1:i + 2] == "{":  # SCSS interpolation
            end = text.find("}", i)
            end = n - 1 if end < 0 else end
            chunk = text[i:end + 1]
            line += chunk.count("\n")
            buf.append(chunk)
            i = end
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif depth:
            buf.append(ch)
        elif ch == "{":
            stack.append(flush())
        elif ch == "}":
            decl = flush()
            if decl:
                yield buf_line, tuple(stack), decl
            if stack:
                stack.pop()
        elif ch == ";":
            decl = flush()
            if decl:
                yield buf_line, tuple(stack), decl
        else:
            buf.append(ch)
        i += 1
    decl = flush()
    if decl:
        yield buf_line, tuple(stack), decl


_DECL_RE = re.compile(r"^([a-zA-Z-]+)\s*:\s*(.*)$", re.S)
_PHYSICAL_RE = re.compile(
    r"^(margin-(left|right)|padding-(left|right)|border-(left|right)(-[a-z]+)*|left|right)$")
_ZERO_SPACING = re.compile(r"^([+-]?0*\.?0+(px|em|rem|%)?|normal|inherit|initial|unset)$", re.I)
_ENGLISH_SCOPE = re.compile(r""":lang\(\s*["']?en|\[lang\^?=\s*["']?en""")
_NEGATED = re.compile(r":not\((?:[^()]|\([^()]*\))*\)")


def _english_scoped(selector):
    return bool(_ENGLISH_SCOPE.search(_NEGATED.sub("", selector)))


def _check_style(rel, text, line_comments=True):
    out = []
    for line, selectors, decl in iter_declarations(strip_style_comments(text, line_comments)):
        m = _DECL_RE.match(decl)
        if not m:
            continue
        prop = m.group(1).lower()
        value = re.sub(r"\s*!important\s*$", "", m.group(2).strip(), flags=re.I).lower()
        if prop == "letter-spacing":
            if not _ZERO_SPACING.match(value) and not any(_english_scoped(s) for s in selectors):
                out.append(Finding(1, rel, line, f"letter-spacing: {value} breaks Arabic letter joining; "
                                   "scope it to English (:lang(en)) or remove it"))
        if _PHYSICAL_RE.match(prop):
            out.append(Finding(3, rel, line, f"physical property {prop}; use a logical one "
                               "(margin-inline-*, padding-inline-*, border-inline-*, inset-inline-*)"))
        elif (prop == "float" or prop == "text-align") and value in ("left", "right"):
            out.append(Finding(3, rel, line, f"{prop}: {value} is physical; use "
                               + ("inline-start/inline-end" if prop == "float" else "start/end")))
        if prop == "outline" and re.fullmatch(r"none|0(px)?(\s+none)?", value):
            out.append(Finding(4, rel, line, "outline removed; keep a visible focus style"))
    return out


# ---------------------------------------------------------------- other checks

_IMG_TAG_RE = re.compile(r"""<img\b(?:"[^"]*"|'[^']*'|[^>"'])*>""", re.S)
_QUOTED_RE = re.compile(r""""[^"]*"|'[^']*'""")


def _check_views(rel, text):
    text = strip_xml_comments(text)
    out = []
    for m in _IMG_TAG_RE.finditer(text):
        bare = _QUOTED_RE.sub(lambda q: re.sub(r"[^\n]", " ", q.group(0)), m.group(0))
        for a in re.finditer(r"(?<![\w:.-])(width|height)\s*=", bare):
            line = text.count("\n", 0, m.start() + a.start()) + 1
            out.append(Finding(2, rel, line, f"<img> has a {a.group(1)} attribute; "
                               "size the image in CSS so the editor can resize it"))
    return out


def _line_of(text, needle):
    pos = text.find(needle)
    return text.count("\n", 0, pos) + 1 if pos >= 0 else 1


def _bundle_valid(key, version, profile):
    if any(key == b or (b.endswith(".") and key.startswith(b)) for b in _INVALID_BUNDLES[profile]):
        return False
    return not (key in _BUNDLES_FROM_20 and version < 20)


def _bundle_message(key, version, profile):
    editor = PROFILE_BUNDLES[profile]["editor"]
    if key in _BUNDLES_FROM_20 and version < 20:
        return f"bundle {key} is new in 20.0; it is not available on {version}.0"
    if profile == "builder":
        return (f"bundle {key} is not where {version}.0 loads option code (the builder reads "
                f"{editor}); on 19.0 {key} still exists but holds no option code")
    return (f"bundle {key} belongs to the 19.0+ builder; {version}.0 loads option code from {editor}")


def _import_message(needle, version):
    if profile_for(version) == "legacy":
        return (f"{needle} (Interaction) is absent on {version}.0; use publicWidget "
                "from @web/legacy/js/public/public_widget")
    if version == 19:
        return (f"{needle} is legacy on 19.0: it still ships but website code no longer uses it "
                "and it is removed in 20.0; use Interaction from @web/public/interaction")
    return (f"{needle} is absent on {version}.0 (removed after 19.0); "
            "use Interaction from @web/public/interaction")


def _check_manifest(manifest_text, manifest, version):
    out, profile = [], profile_for(version)
    shown = str(manifest.get("version", ""))
    if not shown.startswith(f"{version}.0."):
        out.append(Finding(6, "__manifest__.py", _line_of(manifest_text, "version"),
                           f"version {shown!r} must start with '{version}.0.'"))
    assets = manifest.get("assets")
    for key in (assets if isinstance(assets, dict) else {}):
        if not _bundle_valid(key, version, profile):
            out.append(Finding(5, "__manifest__.py", _line_of(manifest_text, key),
                               _bundle_message(key, version, profile)))
    return out


def _check_js_imports(rel, text, version):
    needle = _IMPORT_BY_PROFILE[profile_for(version)]
    out = []
    for m in re.finditer(re.escape(needle), strip_style_comments(text)):
        out.append(Finding(8, rel, text.count("\n", 0, m.start()) + 1,
                           _import_message(needle, version)))
    return out


def _read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def check_module(module_dir, version):
    """Return (findings, skipped): findings sorted by path/line, skipped = version checks not run."""
    root = Path(module_dir)
    findings = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if path.suffix in _STYLE_SUFFIXES:
            findings += _check_style(rel, _read(path), path.suffix == ".scss")
        elif path.suffix == ".xml" and rel.startswith("views/"):
            findings += _check_views(rel, _read(path))
        elif path.suffix == ".js" and version is not None:
            findings += _check_js_imports(rel, _read(path), version)
    pots = sorted((root / "i18n").glob("*.pot")) if (root / "i18n").is_dir() else []
    if pots and (root / "i18n" / "en.po").is_file():
        findings.append(Finding(7, f"i18n/{pots[0].name}", 1,
                                "a .pot next to en.po: Arabic is the source language, ship ar.po and en.po only"))
    skipped = []
    if version is None:
        skipped = [f"#{r} {RULE_NAMES[r]}" for r in VERSION_RULES]
    else:
        manifest = read_manifest(root)
        text = _read(root / "__manifest__.py")
        findings += _check_manifest(text, manifest, version)
    findings.sort(key=lambda f: (f.path, f.line, f.rule))
    return findings, skipped
