#!/usr/bin/env python3
"""A1: how much of Tether's issued supply the ten-token basket captures, the Table 4 note's figures.

The Table 4 note says the basket captures about 1 percent of Tether's issued supply in January 2019, about 67 percent
at the end of 2019, and roughly 90 percent or more from May 2020, against Coin Metrics issued supply on the Omni,
Ethereum and Tron layers.

COVERAGE = package USDT_mcap / (Coin Metrics community SplyCur, usdt_omni + usdt_eth + usdt_trx), daily, on days both
exist. USDT_mcap is the same column on the package basket and on the corrected basket (the correction moves only
TerraUSD, Dai and TrueUSD), so one series serves both. The Coin Metrics series end on 2021-01-01, so "from May 2020" is
measured from 2020-05-01 to that date.

CHECKS (each must hold, or the run stops before writing):
  1  January 2019: every day rounds to 1 percent.
  2  31 December 2019 rounds to 67 percent ("about 67 percent at the end of 2019").
  3  From May 2020: the median is at least 90 percent and at least 95 percent of days are at or above 90 percent
     ("roughly 90 percent or more").

INPUT. The package's own data/processed/unified_extended_dataset.csv and data/coinmetrics_usdt_{omni,eth,trx}_2026-10-19.json
beside this script, which this package does not redistribute (README.md, Inputs, says how to fetch them).
OUTPUT. usdt_coverage.json (every printed number). Run: python3 -I a1_v50_usdt_coverage.py
"""
import json, os, sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, os.pardir, "data", "processed", "unified_extended_dataset.csv")  # the package's own
OUT = os.path.join(HERE, "usdt_coverage.json")


def cm(a):
    path = os.path.join(HERE, "data", f"coinmetrics_usdt_{a}_2026-10-19.json")
    if not os.path.exists(path):
        raise SystemExit(f"{os.path.relpath(path, HERE)} is missing: this package does not redistribute the Coin "
                         "Metrics series; README.md (Inputs) gives the community API request that fetches it")
    raw = json.load(open(path))
    return pd.Series({pd.Timestamp(x["time"][:10]): float(x["SplyCur"]) for x in raw["data"] if x.get("SplyCur")})


def main():
    u = pd.read_csv(SRC, parse_dates=["date"]).set_index("date").sort_index()
    cmu = pd.concat([cm("omni"), cm("eth"), cm("trx")], axis=1).fillna(0).sum(axis=1)
    cov = (u["USDT_mcap"] / cmu.reindex(u.index)).dropna()
    pct = lambda x: round(100 * float(x), 1)
    R = {"span": [str(cov.index.min().date()), str(cov.index.max().date())], "days": int(len(cov))}
    print("A1: basket USDT_mcap as a share of Coin Metrics issued USDT (Omni + Ethereum + Tron)")
    print(f"days with both series: {len(cov)}, {R['span'][0]} to {R['span'][1]}")

    j19 = cov["2019-01"]
    R["jan_2019"] = {"min": pct(j19.min()), "median": pct(j19.median()), "max": pct(j19.max())}
    print(f"January 2019: min {R['jan_2019']['min']}, median {R['jan_2019']['median']}, max {R['jan_2019']['max']} percent")
    d19 = cov["2019-12"]
    R["dec_2019"] = {"min": pct(d19.min()), "median": pct(d19.median()), "max": pct(d19.max()),
                     "on_2019_12_31": pct(cov.loc["2019-12-31"])}
    print(f"December 2019: min {R['dec_2019']['min']}, median {R['dec_2019']['median']}, max {R['dec_2019']['max']}; "
          f"31 December 2019: {R['dec_2019']['on_2019_12_31']} percent")
    first = cov["2020-01-01":"2020-01-06"]
    usdt = u.loc["2020-01-01":"2020-01-04", "USDT_mcap"] / 1e9
    R["jan_2020_first_days"] = {str(k.date()): pct(v) for k, v in first.items()}
    R["jan_2020_median"] = pct(cov["2020-01"].median())
    print("January 2020, first days: " + ", ".join(f"{k} {v}" for k, v in R["jan_2020_first_days"].items())
          + f"; package USDT_mcap $bn {[round(float(x), 3) for x in usdt]}, Coin Metrics "
          f"${round(float(cmu.loc['2020-01-01']) / 1e9, 3)}bn; January 2020 median {R['jan_2020_median']} percent")
    m = cov["2020-01":"2020-04"].resample("MS")
    R["jan_apr_2020_monthly"] = {str(k.date())[:7]: {"min": pct(a), "median": pct(b)}
                                 for (k, a), (_, b) in zip(m.min().items(), m.median().items())}
    print("January to April 2020, monthly min / median: " + "; ".join(
        f"{k} {v['min']} / {v['median']}" for k, v in R["jan_apr_2020_monthly"].items()))
    s = cov["2020-05-01":]
    R["from_may_2020"] = {"days": int(len(s)), "median": pct(s.median()), "share_days_ge_90": pct((s >= 0.9).mean()),
                          "min": pct(s.min()), "min_on": str(s.idxmin().date()), "through": str(s.index.max().date())}
    f = R["from_may_2020"]
    print(f"From May 2020 to {f['through']}: {f['days']} days, median {f['median']}, {f['share_days_ge_90']} percent of "
          f"days at or above 90, minimum {f['min']} on {f['min_on']}")

    checks = [
        ("CHECK 1: every day of January 2019 rounds to 1 percent", all(round(100 * x) == 1 for x in j19)),
        ("CHECK 2: 31 December 2019 rounds to 67 percent", round(100 * float(cov.loc["2019-12-31"])) == 67),
        ("CHECK 3: from May 2020 the median is at least 90 percent and at least 95 percent of days are at or "
         "above 90 percent", s.median() >= 0.9 and (s >= 0.9).mean() >= 0.95),
    ]
    for text, ok in checks:
        print(f"   {text}: {ok}")
    R["checks"] = {text: bool(ok) for text, ok in checks}
    if not all(ok for _, ok in checks):
        raise SystemExit("FATAL: the Table 4 note's coverage figures do not reproduce")
    with open(OUT, "w") as fh:
        json.dump(R, fh, indent=2)
    print(f"wrote {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    sys.exit(main())
