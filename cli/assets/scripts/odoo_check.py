#!/usr/bin/env python3
"""Check an Odoo website module against the UI UX Pro Max Odoo rules.

Usage: python odoo_check.py <module_path> [--odoo 17|18|19|20] [--json]
Exit codes: 0 no findings, 1 findings, 2 not a module or bad arguments.
"""

import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from odoo_rules import SUPPORTED_VERSIONS, check_module, detect_version, read_manifest

# Force UTF-8 for stdout/stderr to handle Arabic paths on Windows (cp1252 default)
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check an Odoo website module")
    parser.add_argument("module_path")
    parser.add_argument("--odoo", type=int, choices=SUPPORTED_VERSIONS,
                        help="Odoo version; default: read from the manifest")
    parser.add_argument("--json", action="store_true", help="print JSON")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0

    try:
        manifest = read_manifest(args.module_path)
    except ValueError as exc:
        print(f"not an Odoo module: {exc}", file=sys.stderr)
        return 2
    version = args.odoo or detect_version(manifest)
    findings, skipped = check_module(args.module_path, version)

    if args.json:
        print(json.dumps({"version": version, "findings": [f.__dict__ for f in findings],
                          "skipped": skipped}, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"{f.path}:{f.line}: [odoo #{f.rule}] {f.message}")
        notice = "skipped (no Odoo version, pass --odoo): " + ", ".join(skipped) if skipped else ""
        if notice:
            print(notice, file=sys.stderr)
        if not findings:
            # The skip notice also goes on stdout, so a run that discards stderr does not read
            # as fully clean.
            print(f"{args.module_path}: no findings" + (f"; {notice}" if notice else ""))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
