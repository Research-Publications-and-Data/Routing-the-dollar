#!/usr/bin/env python3
"""The money-market Granger tests Section IV.A.1 prints: ON RRP changes Granger-predict stablecoin supply changes at
lag 2 (F = 3.91, p = 0.022), and the reverse direction obtains at lag 5 (F = 4.13, p = 0.002).

Specification: the daily ON RRP balance (RRPONTSYD) and total stablecoin supply of the package's ten-token basket, joined
on their common dates, resampled to weeks ending Wednesday (the last value of each week), in first differences, 2023-02-01
to 2026-01-31 (156 weekly changes); statsmodels' grangercausalitytests, the ssr-based F test. Lags 1 to 6 are printed in
both directions, so the two the text names can be read beside their neighbours.

Usage: python3 a1_money_market_granger.py      Writes a1_money_market_granger.json beside this script.
"""
import json
import os
import warnings

import pandas as pd
from statsmodels.tsa.stattools import grangercausalitytests

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(HERE, "a1_money_market_granger.json")
MAX_LAG = 6

fred = pd.read_csv(os.path.join(PKG, "data", "raw", "fred_wide.csv"), index_col=0, parse_dates=True)
sc = pd.read_csv(os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv"), index_col=0, parse_dates=True)
w = fred[["RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]), how="inner").resample("W-WED").last()
d = w["2023-02-01":"2026-01-31"].dropna().diff().dropna()
d.columns = ["rrp", "supply"]
R = {"weeks": len(d), "start": str(d.index[0].date()), "end": str(d.index[-1].date()),
     "spec": "weekly (W-WED, last value) first differences of RRPONTSYD and total_supply; ssr F test",
     "rrp_to_supply": {}, "supply_to_rrp": {}}
print(f"weekly first differences, {len(d)} weeks, {d.index[0].date()} to {d.index[-1].date()}")
print(f"{'lag':>3}  {'ON RRP -> supply':>22}  {'supply -> ON RRP':>22}")
fw = grangercausalitytests(d[["supply", "rrp"]].values, maxlag=MAX_LAG, verbose=False)
rv = grangercausalitytests(d[["rrp", "supply"]].values, maxlag=MAX_LAG, verbose=False)
for lag in range(1, MAX_LAG + 1):
    f1, p1 = fw[lag][0]["ssr_ftest"][:2]
    f2, p2 = rv[lag][0]["ssr_ftest"][:2]
    R["rrp_to_supply"][str(lag)] = {"F": float(f1), "p": float(p1)}
    R["supply_to_rrp"][str(lag)] = {"F": float(f2), "p": float(p2)}
    print(f"{lag:>3}  F = {f1:6.2f}, p = {p1:.4f}    F = {f2:6.2f}, p = {p2:.4f}")
with open(OUT, "w") as f:
    json.dump(R, f, indent=2)
    f.write("\n")
print(f"wrote {os.path.basename(OUT)}")
