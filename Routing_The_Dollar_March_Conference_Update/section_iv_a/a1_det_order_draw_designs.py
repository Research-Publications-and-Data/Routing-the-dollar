#!/usr/bin/env python3
"""The headline system's conditional null at the other Johansen deterministic orders, under four draw designs.

WHY. With det_order = -1 statsmodels' Johansen test demeans nothing, so the drift and the starting level given to the
drawn series both move the null distribution, and with them the p-value. The conditional null of
a1_v48_onrrp_levels_null.py draws a Gaussian walk with supply's drift from 0. This runs that design and three others
(no drift, and either drift starting at log supply's first value) with the same seed and draw count, and a
det_order = +1 control, which is insensitive to the start. Section IV.A prints the corrected-basket run: with no
deterministic term p runs from 0.06 to 0.42 across the four designs, and with a linear trend p = 0.15.

METHOD. The conditional null of a1_v48_onrrp_levels_null.py with one change, the Johansen det_order as a parameter:
same data files, same weekly panel (securities held outright, ON RRP, total stablecoin supply; T = 157), same draw (a
Gaussian random walk with supply's drift and innovation sd), seed and draw count. The det_order = 0 trace is printed
first as the positive control (46.01 on the corrected basket, 46.22 on the package basket).

Usage: python3 -I a1_v50_run_corrected.py B a1_det_order_draw_designs.py [draws]     (corrected basket; default 6000 draws)
       python3 a1_det_order_draw_designs.py [draws]                                   (package basket)
Writes a1_det_order_draw_designs.json beside this script (a1_det_order_draw_designs_B.json on the corrected basket).
"""
import json
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SFX = "_B" if os.environ.get("A1_BASKET") == "B" else ""  # set by a1_v50_run_corrected.py
OUT = os.path.join(HERE, f"a1_det_order_draw_designs{SFX}.json")
SEED, K = 20261009, 7          # the levels null's positive-control seed and k_ar_diff (lag 8)


def load():
    fred = pd.read_csv(os.path.join(PKG, "data", "raw", "fred_wide.csv"), index_col=0, parse_dates=True)
    sc = pd.read_csv(os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv"), index_col=0, parse_dates=True)
    m = fred[["WSHOMCB", "RRPONTSYD", "WALCL", "WSHOSHO"]].join(
        pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
    b = m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
    if len(b) != 157:
        raise SystemExit(f"FATAL: expected 157 weekly observations, got {len(b)}")
    return b


def trace_stat(x1, x2, y, det):
    return float(coint_johansen(np.column_stack([x1, x2, y]), det_order=det, k_ar_diff=K).lr1[0])


ns = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
b = load()
x1, x2 = np.log(b.WSHOSHO.values), np.log(b.RRPONTSYD.values)
ls = np.log(b.total_supply.values); d = np.diff(ls); mu, sd = d.mean(), d.std(ddof=1); T = len(b)
res = {"levels": {"ls0": float(ls[0]), "ls_last": float(ls[-1]), "x1_mean": float(x1.mean()), "x2_range": [float(x2.min()), float(x2.max())]}}
t0 = trace_stat(x1, x2, ls, 0)
res["control_det0_trace"] = t0
print("det0 observed trace", round(t0, 2), "(46.01 means corrected basket)", flush=True)


def run(det, drift, start, seed, n):
    rng = np.random.default_rng(seed); t = trace_stat(x1, x2, ls, det); r = []
    for _ in range(n):
        y = np.cumsum(rng.normal(size=T) * sd + (mu if drift else 0.0)) + (ls[0] if start else 0.0)
        try: r.append(trace_stat(x1, x2, y, det))
        except Exception: pass
    r = np.array(r); p = float((r >= t).mean())
    return {"det": det, "drift": drift, "start_at_ls0": start, "trace": t, "cv95": float(np.percentile(r, 95)), "p": p,
            "se": float((p*(1-p)/len(r))**0.5), "draws": len(r), "seed": seed}


t = time.time()
for det, drift, start in ((-1, True, False), (-1, False, False), (-1, True, True), (-1, False, True), (1, True, False), (1, True, True)):
    c = run(det, drift, start, SEED + (1 if det == -1 else 2), ns)
    res[f"det{det}_drift{int(drift)}_start{int(start)}"] = c
    print(json.dumps(c), flush=True)
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)
    f.write("\n")
print("wrote", os.path.basename(OUT), flush=True)
