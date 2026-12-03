#!/usr/bin/env python3
"""Does the Section IV.A relation depend on entering ON RRP in logs? Logs versus levels under the conditional null.

WHY THIS EXISTS. Section IV.A.1 keeps ON RRP in logs and calls the transform question open: the
simulate-all-three null is badly oversized on the ON RRP levels cells, so it cannot test that transform.
This builds the measurement under a null that can.

DESIGN. The conditional randomisation null of scripts/a1_conditional_null.py, unmodified in substance:
hold the two REAL Federal Reserve series fixed, draw ONLY the dependent series (log stablecoin supply)
as an independent Gaussian random walk with the observed drift and innovation standard deviation, and
take the 95th percentile of the same Johansen trace statistic as the critical value. The size of that
test is 0.05 by construction whatever transform the conditioning series carries, because the
conditioning series never enter the simulation as random quantities. That is why a levels result is
expressible here at all.

POSITIVE CONTROL (load-bearing). Before any levels number is printed, the logged system on securities
held outright must reproduce the headline statistic EXACTLY at lag 8, T = 157 (trace 46.22 on the
package basket; 46.01 on the corrected basket, run with --basket B under a1_v50_run_corrected.py B) and
a conditional p inside the band 0.020 to 0.031. If either fails, the run stops and reports no levels
result.

ALSO MEASURED. The September 2024 regime split on securities held outright.

INPUTS. data/raw/fred_wide.csv and data/processed/unified_extended_dataset.csv of this package. No
other input, no network.

Run: python3 a1_v48_onrrp_levels_null.py [--ns 2000] [--ns-headline 6000]          (package basket)
     python3 -I a1_v50_run_corrected.py B a1_v48_onrrp_levels_null.py --basket B    (corrected basket,
     the run Section IV.A prints)
Writes onrrp_levels_null.json (package basket) or onrrp_levels_null_B.json beside this file and prints
the run log.
"""
import argparse
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.vector_ar.vecm import VECM, coint_johansen

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(HERE, "onrrp_levels_null.json")
HEADLINE_TRACE = 46.22
HEADLINE_TRACE_BY_BASKET = {"package": 46.22, "B": 46.01}
CONTROL_P_BAND = (0.020, 0.031)


def load():
    """Weekly W-WED panel, 2023-02-01 to 2026-01-31, built as a1_conditional_null.load() builds it."""
    fred = pd.read_csv(os.path.join(PKG, "data", "raw", "fred_wide.csv"), index_col=0, parse_dates=True)
    sc = pd.read_csv(os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv"), index_col=0, parse_dates=True)
    m = fred[["WSHOMCB", "RRPONTSYD", "WALCL", "WSHOSHO"]].join(
        pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
    b = m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
    if len(b) != 157:
        raise SystemExit(f"FATAL: expected 157 weekly observations, got {len(b)}")
    return b


def transform(b, rrp):
    return np.log(b.RRPONTSYD.values) if rrp == "log" else b.RRPONTSYD.values / 1e3  # $bn


def trace_stat(x1, x2, y, k):
    return float(coint_johansen(np.column_stack([x1, x2, y]), det_order=0, k_ar_diff=k).lr1[0])


def conditional_p(b, rrp, k, rng, ns):
    x1 = np.log(b.WSHOSHO.values)
    x2 = transform(b, rrp)
    ls = np.log(b.total_supply.values)
    d = np.diff(ls)
    mu, sd = d.mean(), d.std(ddof=1)
    T = len(b)
    t = trace_stat(x1, x2, ls, k)
    r = []
    for _ in range(ns):
        try:
            r.append(trace_stat(x1, x2, np.cumsum(rng.normal(size=T) * sd + mu), k))
        except Exception:
            pass
    r = np.array(r)
    p = float((r >= t).mean())
    se = float((p * (1 - p) / len(r)) ** 0.5)
    return {"trace": t, "cv95": float(np.percentile(r, 95)), "p": p, "mc_se": se,
            "ci_lo": max(0.0, p - 1.96 * se), "ci_hi": p + 1.96 * se, "draws": int(len(r)), "T": T}


def ljung_box_min(b, rrp, lag):
    y = np.column_stack([np.log(b.WSHOSHO.values), transform(b, rrp), np.log(b.total_supply.values)])
    v = VECM(y, k_ar_diff=lag - 1, coint_rank=1, deterministic="n").fit()
    return min(float(acorr_ljungbox(v.resid[:, i], lags=[10], return_df=True)["lb_pvalue"].iloc[0])
               for i in range(3))


def verdict(c):
    if c["ci_hi"] < 0.05:
        return "REJECTS"
    return "marginal" if c["p"] < 0.05 else "does not reject"


def row(lbl, c, extra=""):
    print(f"  {lbl:<40} {c['T']:>4} {c['trace']:>7.2f} {c['cv95']:>7.2f} {c['p']:>7.4f} "
          f"[{c['ci_lo']:.4f}, {c['ci_hi']:.4f}] {c['draws']:>5}  {verdict(c)}{extra}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns", type=int, default=2000, help="draws per lag-grid and regime cell")
    ap.add_argument("--ns-headline", type=int, default=6000, help="draws for the two lag-8 cells")
    ap.add_argument("--seed", type=int, default=20261009)
    ap.add_argument("--basket", choices=("package", "B"), default="B" if os.environ.get("A1_BASKET") == "B" else "package",
                    help="B: the corrected basket, run under a1_v50_run_corrected.py B (pins its control at 46.01)")
    a = ap.parse_args()
    global HEADLINE_TRACE, OUT
    HEADLINE_TRACE = HEADLINE_TRACE_BY_BASKET[a.basket]
    if a.basket == "B":
        OUT = os.path.join(HERE, "onrrp_levels_null_B.json")
    b = load()
    R = {"inputs": {"T": len(b), "start": str(b.index[0].date()), "end": str(b.index[-1].date()),
                    "rrp_range_bn": [float(b.RRPONTSYD.min()), float(b.RRPONTSYD.max())]},
         "seed": a.seed, "ns": a.ns, "ns_headline": a.ns_headline, "basket": a.basket}

    print("=" * 108)
    print("A1 v48 ITEM 4: ON RRP IN LOGS VERSUS LEVELS UNDER THE CONDITIONAL NULL (size 0.05 by construction)")
    print("=" * 108)
    print(f"  system : log WSHOSHO, ON RRP (log or levels), log total stablecoin supply; T = {len(b)}, "
          f"{b.index[0].date()} to {b.index[-1].date()}")
    print(f"  ON RRP : ${b.RRPONTSYD.min():,.1f}bn to ${b.RRPONTSYD.max():,.1f}bn over the window")
    print(f"  {'cell':<40} {'T':>4} {'trace':>7} {'cv95':>7} {'p':>7} {'MC 95 pct CI':>18} {'draws':>5}  verdict")

    print("  -- POSITIVE CONTROL: the logged headline cell must reproduce " + "-" * 44)
    rng = np.random.default_rng(a.seed)
    ctrl = conditional_p(b, "log", 7, rng, a.ns_headline)
    row("log ON RRP, lag 8 (headline)", ctrl)
    ok_trace = round(ctrl["trace"], 2) == HEADLINE_TRACE
    ok_p = CONTROL_P_BAND[0] <= ctrl["p"] <= CONTROL_P_BAND[1]
    R["positive_control"] = dict(ctrl, trace_reproduces=ok_trace, p_in_committed_band=ok_p,
                                 committed_band=list(CONTROL_P_BAND))
    print(f"     trace reproduces {HEADLINE_TRACE:.2f}: {ok_trace};  p in committed band {CONTROL_P_BAND}: {ok_p}")
    if not (ok_trace and ok_p):
        print("  CONTROL FAILED: no levels result is reported.")
        with open(OUT, "w") as f:
            json.dump(R, f, indent=2)
        raise SystemExit(1)

    print("  -- ON RRP IN LEVELS, same design " + "-" * 72)
    rng = np.random.default_rng(a.seed + 1)
    lv8 = conditional_p(b, "levels", 7, rng, a.ns_headline)
    row("levels ON RRP, lag 8 (headline lag)", lv8)
    R["levels_lag8"] = lv8

    print("  -- lag grid, both transforms (Ljung-Box min p over the three VECM residuals, lag 10) " + "-" * 20)
    R["lag_grid"] = {}
    for rrp in ("log", "levels"):
        for L in (4, 6, 8, 10, 12):
            lb = ljung_box_min(b, rrp, L)
            rng = np.random.default_rng(a.seed + 100 * L + (0 if rrp == "log" else 1))
            c = conditional_p(b, rrp, L - 1, rng, a.ns)
            c.update(lb_min_p=lb, adequate=bool(lb > 0.05))
            row(f"{rrp} ON RRP, lag {L}", c, f"   LB {lb:.3f} {'adequate' if lb > 0.05 else 'INADEQUATE'}")
            R["lag_grid"][f"{rrp}|{L}"] = c

    print("  -- regime split at the first FOMC cut (2024-09-18), securities held outright, log ON RRP " + "-" * 15)
    R["regime"] = {}
    for lbl, sl in (("tightening", slice(None, "2024-09-17")), ("easing", slice("2024-09-18", None))):
        bb = b.loc[sl]
        rng = np.random.default_rng(a.seed + (7 if lbl == "tightening" else 8))
        c = conditional_p(bb, "log", 7, rng, a.ns)
        row(f"{lbl} (WSHOSHO, lag 8)", c)
        R["regime"][lbl] = c

    with open(OUT, "w") as f:
        json.dump(R, f, indent=2)
    print(f"\nwrote {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    main()
