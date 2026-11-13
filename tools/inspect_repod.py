"""Reproduce a bounded profile of the original RepOD workbook's main sheet."""
import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import openpyxl

from tools.normalize_repod import text


def inspect(source):
    workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
    sheet = workbook["Sheet1"]
    rows = sheet.iter_rows(values_only=True)
    header = [str(x or "").strip().upper() for x in next(rows)]
    missing, types = Counter(), defaultdict(Counter)
    values = {name: Counter() for name in header if name not in ("DESCRIPTION", "PHOTO0_TEXT", "PHOTO0")}
    numeric = defaultdict(list)
    dates, bad_dates = [], Counter()
    identities, lot_keys = Counter(), Counter()
    lot_prices = defaultdict(set)
    invalid_years, dimensions = Counter(), Counter()
    currency_marks = Counter()
    complete_rows = Counter()
    count = 0
    for raw in rows:
        if all(v is None or str(v).strip() == "" for v in raw):
            continue
        row = dict(zip(header, raw))
        count += 1
        complete_rows[hashlib.sha256(json.dumps(raw, default=str).encode()).hexdigest()] += 1
        for name in header:
            v = row.get(name)
            types[name][type(v).__name__] += 1
            if v is None or str(v).strip() == "":
                missing[name] += 1
            elif name in values:
                values[name][str(v)] += 1
            if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                numeric[name].append(v)
        identities[(text(row.get("ARTIST")), text(row.get("TITLE OF ARTWORK")))] += 1
        lot_keys[str(row.get("URL"))] += 1
        url = str(row.get("URL", "")).strip()
        match = re.search(r"/l/(\d+)", url)
        lot = match.group(1) if match else url.removesuffix(".0")
        price = row.get("PRICE")
        if isinstance(price, (float, int)) and math.isfinite(price):
            lot_prices[lot].add(float(price))
        else:
            lot_prices[lot]
        year = row.get("YEAR")
        try:
            y = float(year)
            if not math.isfinite(y) or y != int(y) or not 1000 <= y <= 2024:
                invalid_years[str(year)] += 1
        except (ValueError, TypeError):
            invalid_years[str(year)] += 1
        dimensions[str(row.get("TOTAL_DIMENSIONS") or row.get("TOTAL DIMENSIONS"))] += 1
        estimate = str(row.get("ESTIMATION") or "")
        for marker in ("€", "$", "£", "PLN", "EUR", "USD", "GBP"):
            if marker in estimate:
                currency_marks[marker] += 1
        v = row.get("AUCTION DATE")
        parsed = v if isinstance(v, datetime) else None
        for fmt in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y", "%Y-%m-%d"):
            if parsed:
                break
            try:
                parsed = datetime.strptime(str(v).strip(), fmt)
            except ValueError:
                pass
        if parsed:
            dates.append(parsed)
        else:
            bad_dates[str(v)] += 1
    result = {"source_file": str(source), "worksheet": "Sheet1", "rows": count, "columns": header,
              "missing": {c: {"count": missing[c], "rate": missing[c] / count} for c in header},
              "types": {k: dict(v) for k, v in types.items()},
              "distinct_nonempty": {k: len(v) for k, v in values.items()},
              "top_values": {k: v.most_common(12) for k, v in values.items()},
              "numeric": {k: {"count": len(v), "quantiles": dict(zip(["min", "p25", "median", "p75", "p95", "p99", "max"],
                                           np.quantile(v, [0, .25, .5, .75, .95, .99, 1]).tolist()))} for k, v in numeric.items()},
              "exact_duplicate_excess_rows": sum(n - 1 for n in complete_rows.values()),
              "artist_title_groups": len(identities),
              "artist_title_repeated_groups": sum(n > 1 for n in identities.values()),
              "artist_title_largest_groups": [{"artist": k[0], "title": k[1], "count": v} for k, v in identities.most_common(8)],
              "raw_url_distinct": len(lot_keys), "raw_url_duplicate_excess_rows": sum(n - 1 for n in lot_keys.values()),
              "canonical_lot_count": len(lot_prices),
              "canonical_lots_conflicting_prices": sum(len(p) > 1 for p in lot_prices.values()),
              "year_not_plain_valid_integer": {"count": sum(invalid_years.values()), "examples": invalid_years.most_common(20)},
              "dimension_distinct": len(dimensions), "dimension_examples": dimensions.most_common(30),
              "estimation_currency_markers": dict(currency_marks),
              "auction_dates": {"parsed": len(dates), "unparsed": sum(bad_dates.values()),
                                 "min": min(dates).isoformat() if dates else None,
                                 "max": max(dates).isoformat() if dates else None,
                                 "years": dict(sorted(Counter(d.year for d in dates).items())),
                                 "unparsed_examples": bad_dates.most_common(8)},
              "workbook_sheets": workbook.sheetnames}
    workbook.close()
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="data/raw/results_2024_05_11.xlsx")
    p.add_argument("--output", default="reports/data-profile.json")
    a = p.parse_args()
    result = inspect(a.input)
    target = Path(a.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ["rows", "missing", "numeric", "exact_duplicate_excess_rows", "artist_title_groups", "auction_dates"]}, indent=2, ensure_ascii=False))
