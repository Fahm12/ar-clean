"""Command line interface: ``python -m ar_clean <command>``."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from decimal import Decimal

from .dates import parse_date
from .digits import has_arabic_digits, to_ascii_digits
from .numbers import parse_number
from .text import normalize


def _cmd_digits(args):
    print(to_ascii_digits(args.text))
    return 0


def _cmd_text(args):
    print(normalize(args.text, ta_marbuta=not args.keep_ta_marbuta))
    return 0


def _cmd_number(args):
    value = parse_number(args.text, allow_percent=args.allow_percent)
    print("" if value is None else str(value))
    return 0 if value is not None else 1


def _cmd_date(args):
    value = parse_date(args.text, dayfirst=not args.month_first)
    print(value.isoformat() if value else "")
    return 0 if value else 1


def _cmd_csv(args):
    with open(args.input, newline="", encoding=args.encoding) as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames or []

    numeric = [c for c in (args.numbers or "").split(",") if c]
    dates = [c for c in (args.dates or "").split(",") if c]
    texts = [c for c in (args.text or "").split(",") if c]
    for column in numeric + dates + texts:
        if column not in fields:
            print(f"unknown column: {column}", file=sys.stderr)
            return 2

    stats = {
        "rows": len(rows),
        "numbers_parsed": 0,
        "numbers_failed": 0,
        "dates_parsed": 0,
        "dates_failed": 0,
        "text_cells_changed": 0,
        "cells_with_arabic_digits": 0,
    }

    for row in rows:
        for column in numeric:
            raw = row[column]
            if raw and has_arabic_digits(raw):
                stats["cells_with_arabic_digits"] += 1
            parsed = parse_number(raw)
            if parsed is None:
                if raw.strip():
                    stats["numbers_failed"] += 1
            else:
                stats["numbers_parsed"] += 1
                row[column] = str(parsed)
        for column in dates:
            parsed_date = parse_date(row[column])
            if parsed_date is None:
                if row[column].strip():
                    stats["dates_failed"] += 1
            else:
                stats["dates_parsed"] += 1
                row[column] = parsed_date.isoformat()
        for column in texts:
            cleaned = normalize(row[column])
            if cleaned != row[column]:
                stats["text_cells_changed"] += 1
            row[column] = cleaned

    with open(args.output, "w", newline="", encoding=args.encoding) as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="ar_clean", description="Clean Arabic numbers, dates and text.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("digits", help="convert Arabic-Indic digits to ASCII")
    p.add_argument("text")
    p.set_defaults(func=_cmd_digits)

    p = sub.add_parser("text", help="normalise Arabic text")
    p.add_argument("text")
    p.add_argument("--keep-ta-marbuta", action="store_true")
    p.set_defaults(func=_cmd_text)

    p = sub.add_parser("number", help="parse a numeric cell to a decimal")
    p.add_argument("text")
    p.add_argument("--allow-percent", action="store_true")
    p.set_defaults(func=_cmd_number)

    p = sub.add_parser("date", help="parse a date cell to ISO")
    p.add_argument("text")
    p.add_argument("--month-first", action="store_true")
    p.set_defaults(func=_cmd_date)

    p = sub.add_parser("csv", help="clean columns of a CSV file")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--numbers", default="", help="comma separated numeric columns")
    p.add_argument("--dates", default="", help="comma separated date columns")
    p.add_argument("--text", default="", help="comma separated text columns")
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=_cmd_csv)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
