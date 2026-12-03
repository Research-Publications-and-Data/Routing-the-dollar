#!/usr/bin/env python3
"""A1: measure the SIZE of the finite-sample null before any p-value from it is quoted.

WHY THIS EXISTS
The 2026-08-24 bootstrap was retired for having measured size 0.018 and power 0.055. It was
replaced by an "estimation-free" null (p independent random walks carrying the data's own drifts
and innovation standard deviations) on the argument that nothing is estimated inside the
simulation, so nothing inside it can be misspecified. That argument is true and insufficient:
nothing inside the loop is misspecified, and the loop can still be the WRONG NULL for the data.
It was accepted without a size measurement, which is the same failure one level up.

THE TEST
Feed the procedure a third series that CANNOT cointegrate with the other two: an independent
synthetic random walk carrying log supply's own drift and innovation sd. A correctly sized 5
percent test rejects about 1 draw in 20. Count the rejections.

WHAT IT FOUND (the two runs committed beside this script: a1_null_calibration_run.txt, 15 draws per
cell, and a1_null_calibration_200draws_run.txt, 200 draws per cell)
    sample      specification              excess kurt   false rejections
                                                          15 draws    200 draws
    T=157       log WSHOMCB, log ON RRP           0.04     0 of 15      3 of 200
    T=157       log WALCL,   log ON RRP          41.60    15 of 15    200 of 200
    T=157       log WALCL,   ON RRP LEVELS       41.60    15 of 15    200 of 200
    T=148       log WSHOMCB, log ON RRP          -0.05     2 of 15      3 of 200
    T=148       log WALCL,   log ON RRP           2.08     3 of 15     26 of 200
    T=148       log WALCL,   ON RRP LEVELS        2.08     4 of 15     95 of 200
    T=131       log WALCL,   log ON RRP           2.43     2 of 15     10 of 200
    T=131       log WALCL,   ON RRP LEVELS        2.43    15 of 15    188 of 200

15 draws distinguishes size 1.00 from size 0.15; it CANNOT certify size 0.05. On 200 draws, T=148
with log ON RRP is size 0.13, still oversized, and only T=131 from 2023-08-01 is correct, at 0.05.
ON RRP in levels is oversized in every sample: 0.475 to 1.00. A cell moves by a few points with the
seed and the order of the cases, which share one generator; the verdicts do not move.

log WALCL carries excess kurtosis 41.60 over the full sample, essentially all of it from one
week: 2023-03-15, when Fed total assets rose about $0.30tn on BTFP and discount-window lending
after the March 2023 bank failures. A null matched only on mean and sd inflates its innovation
scale to absorb that jump and then scatters jump-sized moves across every simulated week, so the
simulated paths wander far more than the real series does and the test over-rejects. Resampling
the ACTUAL differences does NOT fix it (12 of 12 either way): an i.i.d. resample destroys the
timing that makes the real series smooth everywhere except once. The defect is the
i.i.d.-innovation family, not the Gaussian assumption inside it.

CONSEQUENCE. Every p-value this program quoted on a full-sample WALCL system, and every p-value
on any ON RRP LEVELS system in any sample tested, is VOID IN BOTH DIRECTIONS: it can support
neither a rejection nor a failure to reject. Starting the sample at 2023-08-01 (T = 131) restores
calibration for log WALCL with log ON RRP; dropping only the nine weeks through 2023-04-05 (T = 148)
does not, and no sample tested restores it for ON RRP in levels.

USE
  python3 a1_null_calibration.py           full table, 15 draws per cell (a1_null_calibration.json)
  python3 a1_null_calibration.py --draws 200
                                           the same cells on 200 draws each (a1_null_calibration_200draws.json);
                                           CALIBRATED still means at most 20 percent false rejections, the 15-draw
                                           screen's 3 of 15
  python3 a1_null_calibration.py --check   exit 0 only if the full-sample WALCL systems are STILL
                                           shown to be miscalibrated. This is a regression guard
                                           on the finding, not a closure test for the work: it
                                           must keep failing to pass, so to speak, and it says
                                           nothing about whether a usable null has been built.
"""
import sys, os, json
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen
from scipy.stats import kurtosis

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the package root
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20260825
rng = np.random.default_rng(SEED)
HEADLINE_START = "2023-08-01"   # the only start date whose WALCL null measured correct size on 200 draws


def load():
    fred = pd.read_csv(f"{PKG}/data/raw/fred_wide.csv", index_col=0, parse_dates=True)
    sc = pd.read_csv(f"{PKG}/data/processed/unified_extended_dataset.csv", index_col=0, parse_dates=True)
    m = fred[["WSHOMCB", "RRPONTSYD", "WALCL"]].join(pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
    return m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]


def sized_p(arr, k, nsim):
    t = float(coint_johansen(arr, det_order=0, k_ar_diff=k).lr1[0])
    d = np.diff(arr, axis=0)
    sims = []
    for _ in range(nsim):
        e = rng.normal(size=(len(arr), arr.shape[1])) * d.std(axis=0, ddof=1) + d.mean(axis=0)
        try:
            sims.append(float(coint_johansen(np.cumsum(e, axis=0), det_order=0, k_ar_diff=k).lr1[0]))
        except Exception:
            pass
    s = np.array(sims)
    return t, float(np.percentile(s, 95)), float((s >= t).mean())


def negative_control(x1, x2, moments, T, k=7, ndraw=15, nsim=800):
    """Independent synthetic third series cannot cointegrate. Count rejections."""
    d = np.diff(np.log(moments)); mu, sd = d.mean(), d.std(ddof=1)
    n = 0
    for _ in range(ndraw):
        s3 = np.cumsum(rng.normal(size=T) * sd + mu)
        _, _, p = sized_p(np.column_stack([x1, x2, s3]), k, nsim)
        n += p < 0.05
    return n, ndraw


def build(b, bs, rrp):
    x1 = np.log(b.WALCL.values) if bs == "WALCL" else np.log(b.WSHOMCB.values)
    x2 = np.log(b.RRPONTSYD.values) if rrp == "log" else b.RRPONTSYD.values.astype(float)
    return x1, x2


def main():
    check = "--check" in sys.argv
    ndraw = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else 15
    full = load()
    rows, out = [], {}
    cases = [("2023-02-01", "WSHOMCB", "log"), ("2023-02-01", "WALCL", "log"), ("2023-02-01", "WALCL", "lvl"),
             ("2023-04-05", "WSHOMCB", "log"), ("2023-04-05", "WALCL", "log"), ("2023-04-05", "WALCL", "lvl"),
             ("2023-08-01", "WALCL", "log"), ("2023-08-01", "WALCL", "lvl")]
    print("A1 NULL CALIBRATION: false-rejection rate against an independent synthetic third series")
    print("A correctly sized 5 percent test rejects about 1 draw in 20. Above 3 of 15 the p-values")
    print("from that specification are void in BOTH directions.")
    print()
    print(f"{'sample':<12} {'T':>4} {'specification':<26} {'exc kurt':>9} {'false rej':>10} {'size':>6}  verdict")
    for start, bs, rrp in cases:
        b = full.loc[start:]
        x1, x2 = build(b, bs, rrp)
        n, nd = negative_control(x1, x2, b.total_supply.values, len(b), ndraw=ndraw)
        kur = float(kurtosis(np.diff(x1)))
        ok = n <= round(0.2 * nd)
        label = f"log {'WALCL' if bs=='WALCL' else 'WSHOMCB'}, {'log ON RRP' if rrp=='log' else 'ON RRP LEVELS'}"
        print(f"{start:<12} {len(b):>4} {label:<26} {kur:>9.2f} {f'{n} of {nd}':>10} {n/nd:>6.2f}  "
              f"{'CALIBRATED' if ok else 'MISCALIBRATED'}")
        out[f"{start}|{bs}|{rrp}"] = {"T": len(b), "excess_kurtosis": kur, "false_rejections": n,
                                      "draws": nd, "size": n / nd, "calibrated": bool(ok)}
        rows.append((start, bs, rrp, ok))
    with open(os.path.join(HERE, "a1_null_calibration.json" if ndraw == 15 else f"a1_null_calibration_{ndraw}draws.json"), "w") as f:
        json.dump({"seed": SEED, "headline_start": HEADLINE_START, "results": out}, f, indent=2)
    print()
    headline = out[f"{HEADLINE_START}|WALCL|log"]
    fullwalcl = out["2023-02-01|WALCL|log"]
    levels = out[f"{HEADLINE_START}|WALCL|lvl"]
    print(f"  headline specification (log WALCL, log ON RRP, from {HEADLINE_START}): "
          f"{'CALIBRATED' if headline['calibrated'] else 'MISCALIBRATED'}")
    print(f"  same specification on the FULL sample: size {fullwalcl['size']:.2f}, which is why the")
    print(f"  nine weeks through {HEADLINE_START} are excluded rather than kept for length.")
    print(f"  ON RRP in LEVELS on the headline sample: size {levels['size']:.2f}; that branch stays unusable.")
    if check:
        good = (not fullwalcl["calibrated"]) and (not out["2023-02-01|WALCL|lvl"]["calibrated"])
        print()
        print(f"  --check: {'PASS' if good else 'FAIL'}")
        return 0 if good else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
