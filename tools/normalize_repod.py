"""Conservative workbook adapter; ambiguous prices stop for inspection."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path


def text(value):
    return re.sub(r"\s+", " ", str(value or "").strip()).casefold()


def numeric(value):
    if value is None or str(value).strip() == "":
        return ""
    if isinstance(value, bool):
        raise ValueError("Boolean in numeric field")
    if isinstance(value, (int, float)) and math.isfinite(value):
        return float(value)
    s = str(value).strip()
    if not re.fullmatch(r"[+-]?\d+(\.\d+)?", s):
        raise ValueError(f"Ambiguous numeric value: {s!r}; inspect decimal/thousands/currency format")
    return float(s)


def normalize(source, output):
    import openpyxl
    workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
    sheet = workbook.active
    rows = sheet.iter_rows(values_only=True)
    header = [str(x or "").strip().upper() for x in next(rows)]
    required = {"ARTIST", "TITLE OF ARTWORK", "TECHNIQUE", "SIGNATURE", "CONDITION", "PRICE", "YEAR", "TOTAL_DIMENSIONS"}
    if not required.issubset(header):
        raise ValueError(f"Workbook columns need review: {header}. Required: {sorted(required)}")
    cleaned, seen, excluded = [], set(), {"missing_identity": 0, "missing_or_nonpositive_price": 0, "duplicate_row": 0}
    for line, values in enumerate(rows, start=2):
        row = dict(zip(header, values))
        artist, title = text(row["ARTIST"]), text(row["TITLE OF ARTWORK"])
        if not artist or not title:
            excluded["missing_identity"] += 1
            continue
        try:
            price = numeric(row["PRICE"])
            year = numeric(row["YEAR"])
            area = numeric(row["TOTAL_DIMENSIONS"])
        except ValueError as e:
            raise ValueError(f"Workbook row {line}: {e}") from e
        if price == "" or price <= 0:
            excluded["missing_or_nonpositive_price"] += 1
            continue
        # Conservative grouping: all works with the same artist/title stay together.
        # Collisions reduce effective sample size rather than leak between splits.
        group = hashlib.sha256(json.dumps([artist, title], ensure_ascii=False).encode()).hexdigest()
        normalized = [group, price, year, area, artist, text(row["TECHNIQUE"]), text(row["SIGNATURE"]), text(row["CONDITION"])]
        key = tuple(normalized)
        if key in seen:
            excluded["duplicate_row"] += 1
            continue
        seen.add(key)
        cleaned.append(normalized)
    workbook.close()
    if not cleaned:
        raise ValueError("No usable rows after normalization")
    target = Path(output)
    if target.exists():
        raise ValueError("Output exists; use a new versioned filename")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["artwork_id", "price", "year", "area", "artist", "technique", "signature", "condition"])
        w.writerows(cleaned)
    quality = {"source": str(source), "retained_rows": len(cleaned), "excluded": excluded,
               "grouping": "normalized artist + title; manually review aliases and generic titles",
               "currency": "UNVERIFIED: establish from source before final experiments",
               "area_unit": "UNVERIFIED: values retained as supplied"}
    target.with_suffix(".quality.json").write_text(json.dumps(quality, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(quality, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="data/raw/results_2024_05_11.xlsx")
    p.add_argument("--output", default="data/raw/artworks-v1.csv")
    a = p.parse_args()
    normalize(a.input, a.output)
