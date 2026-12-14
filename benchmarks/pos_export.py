"""How many cells a plain Python pipeline loses on an Arabic POS export.

Builds a 1,000-row fixture shaped like an Egyptian point-of-sale export
(Arabic-Indic digits, ٫ decimal and ٬ thousands separators, "ج.م" suffixes,
four different date layouts, harakat and tatweel in customer names), then
counts the cells a naive loader gets wrong and the cells ar-clean reads.

The fixture is synthetic and generated here so the run is reproducible; the
messiness it imitates is the real thing. See data/pos_export_synthetic.csv.

Run:  python benchmarks/pos_export.py
Writes benchmarks/pos_export_results.json
"""
from __future__ import annotations

import csv
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ar_clean.dates import parse_date  # noqa: E402
from ar_clean.numbers import parse_number  # noqa: E402
from ar_clean.text import normalize  # noqa: E402

ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ARABIC_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
                 "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
NAMES = ["أحمد محمود", "مُحَمَّد عَلي", "إبراهيم سعيد", "فاطمة حســـان",
         "مصطفى كامل", "سعاد إمام", "خالد عبد الله", "نادية فهمي"]


def to_arabic_digits(text: str) -> str:
    return "".join(ARABIC_DIGITS[int(ch)] if ch.isdigit() else ch for ch in text)


def money(value: float) -> str:
    """Write an amount the way the export writes it: ١٬٢٣٤٫٥٠ ج.م"""
    whole, _, cents = f"{value:,.2f}".partition(".")
    whole = whole.replace(",", "\u066c")
    return to_arabic_digits(f"{whole}.{cents}").replace(".", "\u066b") + " ج.م"


def date_cell(day: date, rng: random.Random) -> str:
    style = rng.choices(["dmy", "arabic", "dash", "named", "iso"], [40, 25, 15, 12, 8])[0]
    if style == "dmy":
        return day.strftime("%d/%m/%Y")
    if style == "arabic":
        return to_arabic_digits(day.strftime("%d/%m/%Y"))
    if style == "dash":
        return day.strftime("%d-%m-%Y")
    if style == "named":
        return f"{day.day} {ARABIC_MONTHS[day.month - 1]} {day.year}"
    return day.isoformat()


def build(rows: int, seed: int = 14) -> list:
    rng = random.Random(seed)
    start = date(2026, 1, 1)
    out = []
    for index in range(1, rows + 1):
        day = start + timedelta(days=rng.randrange(340))
        qty = rng.randint(1, 9)
        price = round(rng.uniform(15, 950), 2)
        out.append({
            "invoice_no": to_arabic_digits(f"{index:05d}"),
            "date": date_cell(day, rng),
            "customer": rng.choice(NAMES),
            "qty": str(qty),
            "unit_price": money(price).replace(" ج.م", ""),
            "total": money(round(qty * price, 2)),
        })
    return out


def naive_float(cell: str):
    """What a plain float() loader does with the cell."""
    try:
        return float(cell.replace(",", "").replace(" ج.م", ""))
    except ValueError:
        return None


def naive_date(cell: str):
    """What a plain datetime.strptime('%d/%m/%Y') loader does."""
    try:
        return date(*map(int, reversed(cell.split("/"))))
    except Exception:  # noqa: BLE001 - the whole point is that it fails
        return None


def main() -> int:
    rows = build(1000)
    data_path = Path("data/pos_export_synthetic.csv")
    data_path.parent.mkdir(parents=True, exist_ok=True)
    with data_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    numeric_cells = [r[c] for r in rows for c in ("qty", "unit_price", "total")]
    date_cells = [r["date"] for r in rows]

    naive_numeric_fail = sum(1 for cell in numeric_cells if naive_float(cell) is None)
    clean_numeric_fail = sum(1 for cell in numeric_cells if parse_number(cell) is None)
    naive_date_fail = sum(1 for cell in date_cells if naive_date(cell) is None)
    clean_date_fail = sum(1 for cell in date_cells if parse_date(cell) is None)
    text_changed = sum(1 for r in rows if normalize(r["customer"]) != r["customer"])

    results = {
        "fixture": str(data_path),
        "rows": len(rows),
        "numeric_cells": len(numeric_cells),
        "naive_numeric_failures": naive_numeric_fail,
        "naive_numeric_failure_pct": round(100 * naive_numeric_fail / len(numeric_cells), 1),
        "ar_clean_numeric_failures": clean_numeric_fail,
        "ar_clean_numeric_failure_pct": round(100 * clean_numeric_fail / len(numeric_cells), 1),
        "date_cells": len(date_cells),
        "naive_date_failures": naive_date_fail,
        "naive_date_failure_pct": round(100 * naive_date_fail / len(date_cells), 1),
        "ar_clean_date_failures": clean_date_fail,
        "ar_clean_date_failure_pct": round(100 * clean_date_fail / len(date_cells), 1),
        "customer_names_changed_by_normalize": text_changed,
        "sample_raw_total": rows[0]["total"],
        "sample_parsed_total": str(parse_number(rows[0]["total"])),
        "sample_raw_date": rows[0]["date"],
        "sample_parsed_date": str(parse_date(rows[0]["date"])),
    }
    out = Path("benchmarks/pos_export_results.json")
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
