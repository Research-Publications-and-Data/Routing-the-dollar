#!/usr/bin/env python3
"""Table C1's extended-sample row and its two deposit rows, from the package's own FRED pull.

The paper's extended-sample row reads: Extended sample (9 series, January 1, 2019 to January 31, 2026; package
data/raw/fred_all_series.csv), 9,354 total: 2,588 calendar-daily, 5,547 business-daily, 1,110 weekly, 109 monthly. Its
deposit rows count observations in the primary sample: 157 weekly for each H.8 series (DPSACBW027SBOG,
LTDACBW027SBOG), and 35 and 0 monthly for the H.6 series (DEMDEPSL, and SAVINGSL, which ends in April 2020).

  window     ../config/settings.py, parsed at run time: EXTENDED_START to PRIMARY_END, and for the deposit rows
             PRIMARY_START to PRIMARY_END.
  counts     ../data/raw/fred_all_series.csv, which 01_fred_pull.py writes. A count is a row FRED returned, which is
             what the pull stores and the extended-sample row reports. Rows holding no value (holidays in the
             business-daily series) are counted separately and reported. The deposit rows count rows with a value.
  frequency  FRED's own label for each series, read through its API, so the split by class is FRED's.

    FRED_API_KEY=<your key> python3 a1_extended_sample_composition.py

Without a key the counts still run and each class reads UNMEASURED. Output:
../data/processed/a1_extended_sample_composition.json. Exit 0 when the total, the number of series, the split and the
deposit counts all match the paper's rows (without a key, all but the split), 1 otherwise.

a1_fred_frequency_and_counts.py produces Table C1's first three FRED rows.
"""

import collections
import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request

FRED_API = "https://api.stlouisfed.org/fred"
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS = "config/settings.py"
FRED_PULL = "data/raw/fred_all_series.csv"

# Table C1's extended-sample row as the paper prints it.
ROW_TOTAL = 9354
ROW_SERIES_COUNT = 9
ROW_BY_CLASS = {"calendar-daily": 2588, "business-daily": 5547, "weekly": 1110, "monthly": 109}
# Its two deposit rows, H.8 and H.6: observations in the primary sample.
DEPOSIT_ROWS = {"DPSACBW027SBOG": 157, "LTDACBW027SBOG": 157, "DEMDEPSL": 35, "SAVINGSL": 0}


def read(path):
    with open(os.path.join(PKG, *path.split("/")), encoding="utf-8", newline="") as fh:
        return fh.read()


def package_window():
    """EXTENDED_START, PRIMARY_END and PRIMARY_START as the package's config declares them."""
    src = read(SETTINGS)
    got = {}
    for name in ("EXTENDED_START", "PRIMARY_END", "PRIMARY_START"):
        m = re.search(rf'^{name}\s*=\s*"([0-9-]+)"', src, re.MULTILINE)
        if not m:
            sys.exit(f"could not parse {name} from {SETTINGS}")
        got[name] = m.group(1)
    return got


def package_fred_rows(start, end):
    """Per-series observation rows in the package pull, inside the window."""
    reader = csv.DictReader(read(FRED_PULL).splitlines())
    rows = collections.defaultdict(lambda: {"rows": 0, "nonnull": 0,
                                            "first": None, "last": None})
    outside = 0
    for r in reader:
        date, sid = r["date"], r["series_id"]
        if not (start <= date <= end):
            outside += 1
            continue
        e = rows[sid]
        e["rows"] += 1
        if r["value"].strip() != "":
            e["nonnull"] += 1
        e["first"] = date if e["first"] is None else min(e["first"], date)
        e["last"] = date if e["last"] is None else max(e["last"], date)
    return dict(rows), outside


def deposit_rows(start, end):
    """Observations with a value in the primary sample, and the last one the pull holds, for each deposit series."""
    out = {sid: {"n": 0, "last_observation": None} for sid in DEPOSIT_ROWS}
    for r in csv.DictReader(read(FRED_PULL).splitlines()):
        e = out.get(r["series_id"])
        if e is None or r["value"].strip() == "":
            continue
        e["n"] += start <= r["date"] <= end
        e["last_observation"] = max(e["last_observation"] or r["date"], r["date"])
    return out


def fred_frequency(sid):
    key = os.environ.get("FRED_API_KEY", "")
    if not key:
        return None
    params = urllib.parse.urlencode({"series_id": sid, "api_key": key,
                                     "file_type": "json"})
    with urllib.request.urlopen(f"{FRED_API}/series?{params}", timeout=60) as resp:
        return json.loads(resp.read().decode())["seriess"][0]["frequency"]


def classify(freq):
    """FRED's declared frequency to the class Table C1 reports."""
    if freq is None:
        return "UNMEASURED"
    f = freq.lower()
    if f.startswith("daily, 7-day"):
        return "calendar-daily"
    if f.startswith("daily"):
        return "business-daily"
    if f.startswith("weekly"):
        return "weekly"
    if f.startswith("monthly"):
        return "monthly"
    if f.startswith("quarterly"):
        return "quarterly"
    return f


def main():
    win = package_window()
    start, end = win["EXTENDED_START"], win["PRIMARY_END"]
    per, outside = package_fred_rows(start, end)

    series = []
    for sid in sorted(per, key=lambda s: (-per[s]["rows"], s)):
        freq = fred_frequency(sid)
        series.append({"id": sid, "fred_frequency": freq,
                       "class": classify(freq), **per[sid]})

    total = sum(s["rows"] for s in series)
    nonnull = sum(s["nonnull"] for s in series)
    by_class = collections.Counter()
    for s in series:
        by_class[s["class"]] += s["rows"]
    split_measured = "UNMEASURED" not in by_class
    deposits = deposit_rows(win["PRIMARY_START"], end)
    deposits_match = {sid: e["n"] for sid, e in deposits.items()} == DEPOSIT_ROWS

    out = {
        "measured_at_utc": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_source": SETTINGS,
        "count_source": FRED_PULL,
        "window": {"start": start, "end": end,
                   "primary_start": win["PRIMARY_START"]},
        "rows_outside_window_in_pull": outside,
        "series": series,
        "series_count": len(series),
        "total_rows": total,
        "total_nonnull": nonnull,
        "rows_by_class": dict(by_class),
        "table_c1_row": {"total": ROW_TOTAL, "series": ROW_SERIES_COUNT,
                         "by_class": ROW_BY_CLASS},
        "reconstructs": total == ROW_TOTAL and len(series) == ROW_SERIES_COUNT
                        and (not split_measured or dict(by_class) == ROW_BY_CLASS),
        "table_c1_deposit_rows": {sid: {**e, "printed": DEPOSIT_ROWS[sid]} for sid, e in deposits.items()},
        "deposit_rows_match": deposits_match,
    }

    print(f"Window {start} .. {end}, from {SETTINGS}")
    print(f"Counts from {FRED_PULL}\n")
    hdr = f"{'series':<17}{'FRED frequency':<26}{'class':<16}{'rows':>6}{'nonnull':>9}  window"
    print(hdr)
    print("-" * len(hdr))
    for s in series:
        print(f"{s['id']:<17}{str(s['fred_frequency'] or 'UNMEASURED'):<26}"
              f"{s['class']:<16}{s['rows']:>6}{s['nonnull']:>9}  "
              f"{s['first']} .. {s['last']}")
    print("-" * len(hdr))
    print(f"{'TOTAL':<17}{'':<26}{'':<16}{total:>6}{nonnull:>9}  "
          f"{len(series)} series")
    print("\nrows by class: " + ", ".join(
        f"{k} {v}" for k, v in sorted(by_class.items(), key=lambda kv: -kv[1])))
    print(f"rows in the pull outside the window: {outside}")
    print(f"\nTable C1's extended-sample row: {ROW_SERIES_COUNT} series, {ROW_TOTAL:,} rows")
    print("reconstructs: " + ("YES" if out["reconstructs"] else "NO")
          + ("" if split_measured else " (total and series count; the split by class needs FRED_API_KEY)"))

    print(f"\nTable C1's deposit rows, observations {win['PRIMARY_START']} .. {end}:")
    for sid, e in deposits.items():
        print(f"  {sid:<17}{e['n']:>5}  printed {DEPOSIT_ROWS[sid]:>3}  last observation {e['last_observation']}")
    print("deposit rows match: " + ("YES" if deposits_match else "NO"))

    dest = os.path.join(PKG, "data", "processed", "a1_extended_sample_composition.json")
    with open(dest, "w") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print("\nwrote data/processed/a1_extended_sample_composition.json")
    return 0 if out["reconstructs"] and deposits_match else 1


if __name__ == "__main__":
    sys.exit(main())
