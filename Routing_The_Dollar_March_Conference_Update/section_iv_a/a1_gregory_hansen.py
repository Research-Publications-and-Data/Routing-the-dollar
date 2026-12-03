#!/usr/bin/env python3
"""The Gregory-Hansen endogenous-break cointegration test Section IV.A.1 prints (C/S model, ADF* = -4.28).

Gregory and Hansen (1996) test the null of no cointegration against cointegration with one structural break at an
unknown date. For each candidate break date in the middle 70 percent of the sample (15 percent trimmed at each end)
the cointegrating regression is estimated with a level shift (model C), a level shift and trend (C/T), or a regime
shift in the level and in every slope (C/S); an ADF test runs on its residuals (no deterministic term, lag chosen by
AIC); ADF* is the smallest of those statistics, and its break date the one that gives it.

System: log total stablecoin supply on log mortgage-backed-securities holdings (WSHOMCB) and log ON RRP, m = 2
regressors, on the weekly panel of scripts/a1_conditional_null.py (W-WED, 2023-02-01 to 2026-01-31, T = 157).

Critical values are not computed here: Gregory and Hansen (1996, Table 1) tabulate them by model and by m, the number
of regressors (here m = 2), and the statistic is compared with the entry for that model and m.

Usage: python3 a1_gregory_hansen.py      Writes a1_gregory_hansen.json beside this script.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(HERE, "a1_gregory_hansen.json")
TRIM = 0.15

fred = pd.read_csv(os.path.join(PKG, "data", "raw", "fred_wide.csv"), index_col=0, parse_dates=True)
sc = pd.read_csv(os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv"), index_col=0, parse_dates=True)
m = fred[["WSHOMCB", "RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
b = m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
if len(b) != 157:
    raise SystemExit(f"FATAL: expected 157 weekly observations, got {len(b)}")
y = np.log(b.total_supply.values)
X = np.log(b[["WSHOMCB", "RRPONTSYD"]].values)
n = len(y)
t = np.arange(n)


def gh(model):
    best = (np.inf, None, None)
    for k in range(int(np.floor(TRIM * n)), int(np.ceil((1 - TRIM) * n))):
        phi = (t >= k).astype(float)
        cols = [np.ones(n), phi]
        if model == "C/T":
            cols.append(t.astype(float))
        cols += [X[:, j] for j in range(X.shape[1])]
        if model == "C/S":
            cols += [X[:, j] * phi for j in range(X.shape[1])]
        Z = np.column_stack(cols)
        e = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
        stat, _, lag = adfuller(e, regression="n", autolag="AIC")[:3]
        if stat < best[0]:
            best = (float(stat), k, int(lag))
    return best


R = {"T": n, "start": str(b.index[0].date()), "end": str(b.index[-1].date()), "m": X.shape[1], "trim": TRIM,
     "system": "log total_supply on log WSHOMCB and log RRPONTSYD", "models": {}}
print(f"Gregory-Hansen, log supply on log WSHOMCB and log ON RRP, T = {n}, m = {X.shape[1]}, trim {TRIM}")
for model in ("C", "C/T", "C/S"):
    stat, k, lag = gh(model)
    R["models"][model] = {"adf_star": stat, "break_index": k, "break_week": str(b.index[k].date()), "adf_lag": lag}
    print(f"  {model:<4} ADF* = {stat:7.3f}  break {b.index[k].date()}  (ADF lag {lag})")
with open(OUT, "w") as f:
    json.dump(R, f, indent=2)
    f.write("\n")
print(f"wrote {os.path.basename(OUT)}")
