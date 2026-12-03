#!/usr/bin/env python3
"""The single-equation robustness statistics of Section IV.A.1 ("Robustness and falsification"), and the spread's own unit-root test,
on the ten-token package basket (the series behind the printed Granger F).

The paragraph prints the model with ON RRP and securities held outright (WSHOSHO) in log differences and the regime split at the first
FOMC cut, 2024-09-18: coefficient -0.164, t = -4.96, interaction p = 0.84. This prints that model beside its variants (the
mortgage-backed-securities holdings WSHOMCB in place of WSHOSHO, and the two neighbouring split conventions), so a reader can see which
combination the text uses. It also prints the spread's ADF and KPSS tests on the 155 weeks of the yield-spread tests and on all 156
spread weeks (the text: ADF p = 0.053 on the 156 spread weeks and 0.049 on the 155 weeks tested).

Model: weekly supply growth on a constant, the spread, the weekly log difference of ON RRP (floored at 1) and of the Fed variable;
Bartlett HAC covariance, 4 lags, normal p; the regime interaction adds an easing dummy and its product with the spread. The levels
check replaces the differences by log levels.

Usage: python3 robustness_variants.py [--package <Routing_The_Dollar_March_Conference_Update>]
       (--package defaults to this folder's parent, the package root). The ADF and KPSS lines need statsmodels; without it they print
       UNMEASURED. The ADF p prints to six decimals so it is rounded once: the 156-week test gives 0.053478, which prints as 0.053.
Output: yield_spread_variants.json beside this script (every printed statistic, unrounded), and the report on stdout.
"""
import argparse
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yield_lib as L  # noqa: E402

OUT = os.path.join(HERE, "yield_spread_variants.json")

warnings.filterwarnings("ignore")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", default=os.path.dirname(HERE))
    a = ap.parse_args()
    RAW, PROC = os.path.join(a.package, "data", "raw"), os.path.join(a.package, "data", "processed")
    dtb3 = L.read_dtb3_daily(f"{RAW}/dtb3_daily.csv")
    aave = L.read_rate_daily(f"{RAW}/aave_v3_usdc_daily.csv")
    uni = pd.read_csv(f"{PROC}/unified_extended_dataset.csv", index_col=0, parse_dates=True)
    fred = pd.read_csv(f"{RAW}/fred_wide.csv", index_col=0, parse_dates=True)
    sp = L.weekly_spread(dtb3, aave)
    al = L.aligned_growth(sp, L.weekly_supply(uni["total_supply"]), "pct")
    print("series: ten-token package basket, percent change; %d weeks, %s to %s; the spread has %d weeks (%s to %s)" % (
        len(al), al.index[0].date(), al.index[-1].date(), len(sp), sp.index[0].date(), sp.index[-1].date()))
    R = {"series": {"basket": "ten-token package basket", "growth": "percent change", "weeks": len(al),
                    "start": str(al.index[0].date()), "end": str(al.index[-1].date()), "spread_weeks": len(sp),
                    "spread_start": str(sp.index[0].date()), "spread_end": str(sp.index[-1].date())},
         "variants": [], "manuscript": None, "stationarity": []}

    cols = {"RRPONTSYD": uni["RRPONTSYD"], "WSHOMCB": uni["WSHOMCB"],
            "WSHOSHO": uni["WSHOSHO"] if "WSHOSHO" in uni.columns else fred["WSHOSHO"]}
    base = pd.DataFrame(index=sp.index).join(pd.DataFrame(cols).resample("W-WED").last(), how="left").ffill()
    base["d_rrp"] = np.log(base.RRPONTSYD.clip(lower=1)).diff()
    base["l_rrp"] = np.log(base.RRPONTSYD.clip(lower=1))
    for f in ("WSHOMCB", "WSHOSHO"):
        base["d_" + f] = np.log(base[f]).diff()
        base["l_" + f] = np.log(base[f])

    splits = (("easing after 2024-08-31 (the earlier drafts' split)", lambda ix: ix > pd.Timestamp("2024-08-31")),
              ("easing from 2024-09-18 (the first FOMC cut, the week of the cut in easing)", lambda ix: ix >= pd.Timestamp("2024-09-18")),
              ("easing after 2024-09-18 (the week of the cut in tightening)", lambda ix: ix > pd.Timestamp("2024-09-18")))
    print("\n%-9s %-72s %5s %9s %8s %7s %7s %9s %8s" % ("Fed var", "regime split (tightening / easing weeks)", "n", "coef", "t", "p(rrp)", "p(fed)", "interact p", "levels t"))
    rows = []
    for fed in ("WSHOMCB", "WSHOSHO"):
        d = pd.DataFrame({"spread": al["spread"], "g": al["growth"]}).join(base[["d_rrp", "d_" + fed, "l_rrp", "l_" + fed]]).dropna()["2023-02-15":"2026-01-28"]
        one = np.ones(len(d))
        b, t, p = L.hac_ols(d["g"], np.column_stack([one, d["spread"], d["d_rrp"], d["d_" + fed]]))
        bl, tl, pl = L.hac_ols(d["g"], np.column_stack([one, d["spread"], d["l_rrp"], d["l_" + fed]]))
        for name, fn in splits:
            e = fn(d.index).astype(int)
            bi, ti, pi = L.hac_ols(d["g"], np.column_stack([one, d["spread"], e, d["spread"] * e, d["d_rrp"], d["d_" + fed]]))
            print("%-9s %-72s %5d %+9.5f %+8.4f %7.3f %7.3f %9.4f %+8.3f" % (
                fed, "%s (%d / %d)" % (name, len(d) - int(e.sum()), int(e.sum())), len(d), b[1], t[1], p[2], p[3], pi[3], tl[1]))
            rows.append((fed, name, b[1], t[1], pi[3]))
            R["variants"].append({"fed": fed, "split": name, "tightening_weeks": len(d) - int(e.sum()), "easing_weeks": int(e.sum()),
                                  "n": len(d), "coef": float(b[1]), "t": float(t[1]), "p_rrp": float(p[2]), "p_fed": float(p[3]),
                                  "interaction_p": float(pi[3]), "levels_t": float(tl[1])})

    m = [r for r in rows if r[0] == "WSHOSHO" and "from 2024-09-18" in r[1]][0]
    print("\nvalues for the manuscript if the model uses WSHOSHO and the stated split (easing from 2024-09-18): coefficient %.3f, t = %.2f, interaction p = %.2f" % (
        m[2], m[3], m[4]))
    R["manuscript"] = {"fed": "WSHOSHO", "split": m[1], "coef": float(m[2]), "t": float(m[3]), "interaction_p": float(m[4])}

    print("\nthe spread's own stationarity (constant, AIC lag): ADF p and KPSS")
    try:
        from statsmodels.tsa.stattools import adfuller, kpss
        warnings.simplefilter("ignore")  # importing statsmodels re-arms its InterpolationWarning; the KPSS line states the bound itself
    except Exception as exc:  # noqa: BLE001
        print("  UNMEASURED: statsmodels is not importable here (%s: %s)" % (type(exc).__name__, exc))
        _write(R)
        return 0
    for label, series in (("the 155 weeks of the yield-spread tests", al["spread"]), ("all %d spread weeks" % len(sp), sp["2023-02-01":"2026-01-31"].dropna())):
        s = series.dropna()
        ad = adfuller(s, regression="c", autolag="AIC")
        kp = kpss(s, regression="c", nlags="auto")
        print("  %-42s n %3d: ADF stat %+.4f, p %.6f (lag %d); KPSS stat %.4f, reported p %.3f (0.100 means 0.10 or more; the statistic is below the 5%% critical value %.3f: %s)" % (
            label, len(s), ad[0], ad[1], ad[2], kp[0], kp[1], kp[3]["5%"], "does not reject stationarity" if kp[0] < kp[3]["5%"] else "REJECTS stationarity"))
        R["stationarity"].append({"label": label, "n": len(s), "adf_stat": float(ad[0]), "adf_p": float(ad[1]), "adf_lag": int(ad[2]),
                                  "kpss_stat": float(kp[0]), "kpss_p": float(kp[1]), "kpss_cv5": float(kp[3]["5%"])})
    _write(R)
    return 0


def _write(R):
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    sys.exit(main())
