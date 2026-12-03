#!/usr/bin/env python3
"""Excess kurtosis of each Federal Reserve balance-sheet series' weekly log changes over the Section IV.A sample.

Section IV.A.0 explains why a null matched only on mean and standard deviation is oversized on Fed total assets: a
single week of emergency lending in March 2023 gives total assets (WALCL) an excess kurtosis of 41.6, against 0.02 for
the securities portfolio (WSHOSHO, securities held outright). This prints both, and the mortgage-backed-securities
holdings (WSHOMCB) beside them.

Panel: the weekly (W-WED) panel of scripts/a1_conditional_null.py, 2023-02-01 to 2026-01-31, T = 157, from the
package's data/raw/fred_wide.csv and data/processed/unified_extended_dataset.csv. Excess kurtosis is scipy's Fisher
definition (normal = 0) of the 156 weekly log differences.

Usage: python3 a1_balance_sheet_kurtosis.py      Writes a1_balance_sheet_kurtosis.json beside this script.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import kurtosis

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(HERE, "a1_balance_sheet_kurtosis.json")

fred = pd.read_csv(os.path.join(PKG, "data", "raw", "fred_wide.csv"), index_col=0, parse_dates=True)
sc = pd.read_csv(os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv"), index_col=0, parse_dates=True)
m = fred[["WSHOMCB", "RRPONTSYD", "WALCL", "WSHOSHO"]].join(pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
b = m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
if len(b) != 157:
    raise SystemExit(f"FATAL: expected 157 weekly observations, got {len(b)}")
R = {"T": len(b), "start": str(b.index[0].date()), "end": str(b.index[-1].date()), "excess_kurtosis": {}}
print(f"weekly panel T = {len(b)}, {b.index[0].date()} to {b.index[-1].date()}; excess kurtosis of weekly log changes:")
for col, label in (("WALCL", "total assets"), ("WSHOSHO", "securities held outright"), ("WSHOMCB", "mortgage-backed securities")):
    k = float(kurtosis(np.diff(np.log(b[col].values))))
    R["excess_kurtosis"][col] = k
    print(f"  {col:<8} {label:<28} {k:9.4f}")
with open(OUT, "w") as f:
    json.dump(R, f, indent=2)
    f.write("\n")
print(f"wrote {os.path.basename(OUT)}")
