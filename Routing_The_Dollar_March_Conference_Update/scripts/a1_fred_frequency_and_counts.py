#!/usr/bin/env python3
"""Frequency and primary-sample count of the eight macro series in the paper's Data Sources section.

They are the first three FRED rows of the paper's Table C1. The paper reports them at three native frequencies over the
primary sample, February 1, 2023 to January 31, 2026: DFF calendar-daily (1,096 observations); DGS2 and DGS10 (749
each), SOFR and RRPONTSYD (748 each) business-daily; WSHOSHO, WALCL and WSHOMCB weekly, as of each Wednesday (157
each). This script reads FRED's own frequency label for each series and counts the observations FRED returns inside that
window, with its missing-value sentinel "." excluded.

Source: the FRED API (api.stlouisfed.org), which needs a free key in the environment:

    FRED_API_KEY=<your key> python3 a1_fred_frequency_and_counts.py

Output: ../data/processed/a1_fred_frequency_and_counts.json.

DGS2, the two-year Treasury yield, is listed among the paper's sources and enters none of its results, so no other
script reads it. Its observations over the primary sample ship in ../data/raw/DGS2_fred_source.csv, which is FRED's
public CSV export and needs no key:
https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2&cosd=2023-02-01&coed=2026-01-31
This script checks that file against what the API returns.

a1_extended_sample_composition.py produces Table C1's other three FRED rows.
"""

import csv
import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://api.stlouisfed.org/fred"
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DGS2_FILE = os.path.join(PKG, "data", "raw", "DGS2_fred_source.csv")

# The paper's primary sample: "February 1, 2023 through January 31, 2026".
SAMPLE_START = "2023-02-01"
SAMPLE_END = "2026-01-31"

# The eight macro series of the Data Sources section, in the order Table C1's first three FRED rows list them.
SERIES = ["DFF", "DGS2", "DGS10", "SOFR", "RRPONTSYD", "WSHOSHO", "WALCL", "WSHOMCB"]


def _get(path, **params):
    key = os.environ.get("FRED_API_KEY", "")
    if not key:
        sys.exit("FRED_API_KEY is not set (a free key: https://fred.stlouisfed.org/docs/api/api_key.html)")
    params.update(api_key=key, file_type="json")
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.loads(resp.read().decode())


def series_meta(sid):
    s = _get("series", series_id=sid)["seriess"][0]
    return {
        "id": sid,
        "title": s["title"],
        "frequency": s["frequency"],
        "frequency_short": s["frequency_short"],
        "units_short": s["units_short"],
    }


def sample_observations(sid):
    """Observations FRED returns inside the primary window, sentinel excluded."""
    obs = _get(
        "series/observations",
        series_id=sid,
        observation_start=SAMPLE_START,
        observation_end=SAMPLE_END,
    )["observations"]
    dates = [o["date"] for o in obs if o["value"] != "."]
    gaps = sorted({
        (_d(dates[i + 1]) - _d(dates[i])).days for i in range(len(dates) - 1)
    })
    weekdays = sorted({_d(d).strftime("%A") for d in dates})
    return {
        "n": len(dates),
        "first": dates[0] if dates else None,
        "last": dates[-1] if dates else None,
        "distinct_gap_days": gaps,
        "distinct_weekdays": weekdays,
    }


def _d(s):
    from datetime import date
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def dgs2_file_check():
    """data/raw/DGS2_fred_source.csv against the API: the same dates and the same values."""
    obs = _get("series/observations", series_id="DGS2",
               observation_start=SAMPLE_START, observation_end=SAMPLE_END)["observations"]
    api = {o["date"]: float(o["value"]) for o in obs if o["value"] != "."}
    with open(DGS2_FILE, newline="") as fh:
        rows = list(csv.DictReader(fh))
    shipped = {r["observation_date"]: float(r["DGS2"]) for r in rows if r["DGS2"] not in ("", ".")}
    return {
        "file": "data/raw/DGS2_fred_source.csv",
        "n": len(shipped),
        "differs_from_api": sorted(d for d in set(api) | set(shipped) if api.get(d) != shipped.get(d)),
    }


def decomposition_check():
    """Securities held outright has three components, of which two are large.

    WSHOSHO minus Treasury securities held outright (TREAST) minus mortgage-backed securities (WSHOMCB) leaves a small
    federal agency debt residual.
    """
    vals = {}
    for sid in ("WSHOSHO", "TREAST", "WSHOMCB"):
        obs = _get("series/observations", series_id=sid,
                   observation_start=SAMPLE_START, observation_end=SAMPLE_END)["observations"]
        vals[sid] = {o["date"]: float(o["value"]) for o in obs if o["value"] != "."}
    common = sorted(set(vals["WSHOSHO"]) & set(vals["TREAST"]) & set(vals["WSHOMCB"]))
    resid = [vals["WSHOSHO"][d] - vals["TREAST"][d] - vals["WSHOMCB"][d] for d in common]
    share = [r / vals["WSHOSHO"][d] * 100 for r, d in zip(resid, common)]
    return {
        "weeks_compared": len(common),
        "residual_millions_min": round(min(resid), 1),
        "residual_millions_max": round(max(resid), 1),
        "residual_pct_of_total_min": round(min(share), 4),
        "residual_pct_of_total_max": round(max(share), 4),
        "components": "Treasury (TREAST) + MBS (WSHOMCB) + federal agency debt residual",
    }


# The same eight series and DTB3 over the extended window. Table C1's extended-sample row counts the package's own FRED
# pull instead, a different set of nine series: a1_extended_sample_composition.py produces that row.
EXTENDED_START = "2019-01-01"
EXTENDED_END = "2026-01-31"
EXTENDED_SERIES = SERIES + ["DTB3"]


def extended_sample_check():
    rows, total = [], 0
    for sid in EXTENDED_SERIES:
        obs = _get("series/observations", series_id=sid,
                   observation_start=EXTENDED_START, observation_end=EXTENDED_END)["observations"]
        n = sum(1 for o in obs if o["value"] != ".")
        freq = series_meta(sid)["frequency"]
        rows.append({"id": sid, "frequency": freq, "n": n})
        total += n
    return {
        "window": f"{EXTENDED_START} .. {EXTENDED_END}",
        "series": rows,
        "total_observations_all_series": total,
        "weekly_series": [r["id"] for r in rows if r["frequency"].startswith("Weekly")],
        "series_set": "the paper's eight FRED series and DTB3, not the package pull Table C1's extended row reports",
        "table_c1_row_producer": "a1_extended_sample_composition.py",
    }


def main():
    span = (_d(SAMPLE_END) - _d(SAMPLE_START)).days + 1
    out = {
        "measured_at_utc": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "api.stlouisfed.org (keyed FRED API)",
        "sample_start": SAMPLE_START,
        "sample_end": SAMPLE_END,
        "calendar_days_in_sample_inclusive": span,
        "series": [],
    }
    print(f"Primary sample {SAMPLE_START} through {SAMPLE_END} "
          f"({span} calendar days inclusive)\n")
    hdr = f"{'series':<11}{'FRED frequency':<25}{'n in sample':>12}  window"
    print(hdr)
    print("-" * len(hdr))
    for sid in SERIES:
        meta = series_meta(sid)
        obs = sample_observations(sid)
        row = {**meta, **obs}
        out["series"].append(row)
        print(f"{sid:<11}{meta['frequency']:<25}{obs['n']:>12}  "
              f"{obs['first']} .. {obs['last']}")
        print(f"{'':<11}gaps(days)={obs['distinct_gap_days']} "
              f"weekdays={obs['distinct_weekdays']}")
    dgs2 = dgs2_file_check()
    out["dgs2_file_check"] = dgs2
    print(f"\n{dgs2['file']}: {dgs2['n']} observations, "
          f"{len(dgs2['differs_from_api'])} differ from the API")
    dec = decomposition_check()
    out["decomposition_check"] = dec
    print(f"\nSecurities-held-outright decomposition over {dec['weeks_compared']} weeks:")
    print(f"  WSHOSHO - TREAST - WSHOMCB residual (federal agency debt) = "
          f"{dec['residual_millions_min']} to {dec['residual_millions_max']} millions USD, "
          f"{dec['residual_pct_of_total_min']}% to {dec['residual_pct_of_total_max']}% of total")
    ext = extended_sample_check()
    out["extended_sample_check"] = ext
    print(f"\nThe same series and DTB3 over {ext['window']} "
          f"(Table C1's extended row: see {ext['table_c1_row_producer']}):")
    for r in ext["series"]:
        print(f"  {r['id']:<11}{r['frequency']:<25}{r['n']:>7}")
    print(f"  {'TOTAL':<36}{ext['total_observations_all_series']:>7}"
          f"   weekly: {', '.join(ext['weekly_series'])}")
    dest = os.path.join(PKG, "data", "processed", "a1_fred_frequency_and_counts.json")
    with open(dest, "w") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print("\nwrote data/processed/a1_fred_frequency_and_counts.json")
    return 1 if dgs2["differs_from_api"] else 0


if __name__ == "__main__":
    sys.exit(main())
