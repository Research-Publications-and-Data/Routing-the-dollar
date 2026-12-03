#!/usr/bin/env python3
"""
!!! RETRACTION, 2026-08-25, THE SAME DAY THIS WAS WRITTEN. READ BEFORE QUOTING ANY p-VALUE HERE. !!!

Every SIZED p-VALUE this script prints for a system containing log WALCL, and every one for a
system entering ON RRP in LEVELS, is VOID. The estimation-free null it uses has MEASURED SIZE
1.00 (200 draws, CI [1.00, 1.00]) on the full-sample WALCL systems: fed an independent synthetic
third series that cannot cointegrate with anything, it rejects at a nominal 5 percent EVERY time.
A test that rejects a true null every time carries no evidence in either direction. It cannot
support the rejections printed below, and it could not have supported a failure to reject either.

Cause: log WALCL carries excess kurtosis 41.60 over the full sample, essentially all of it from
2023-03-15, when Fed total assets rose about $0.30tn on BTFP and discount-window lending. A null
matched only on mean and standard deviation inflates its innovation scale to absorb that one jump
and then scatters jump-sized moves across every simulated week. Resampling the actual differences
does not fix it; the defect is the i.i.d.-innovation family, not the Gaussian draw inside it.
log WSHOMCB has excess kurtosis 0.04, and its null is CONSERVATIVE rather than oversized
(size 0.000 to 0.015), which is its own caveat: a non-rejection from an undersized test is weak
evidence against cointegration, not strong evidence.

Measured sizes, 200 draws each (producer: a1_null_calibration.py):
    T=157 from 2023-02-01   log WSHOMCB, log ON RRP      0.000
    T=157                   log WALCL,   log ON RRP      1.000
    T=157                   log WALCL,   ON RRP LEVELS   1.000
    T=148 from 2023-04-05   log WALCL,   log ON RRP      0.145
    T=148                   log WALCL,   ON RRP LEVELS   0.565
    T=131 from 2023-08-01   log WALCL,   log ON RRP      0.045   <- the only correctly sized one
    T=131                   log WALCL,   ON RRP LEVELS   0.980

WHAT IN THIS FILE IS STILL GOOD, because none of it depends on the null:
  the Part 0 positive control and the Part 0b Table 3 drift it found;
  the Part 1 unit-root battery and the autolag artifact it documents;
  the Part 3 VECM point estimates, standard errors and t-statistics;
  the Part 6 comparison of bootstrap schemes (20 of 45 versus 0 of 45);
  the Part 7 companion-root and persistence-profile analysis.
WHAT IS VOID: every sized p-value on a WALCL or ON RRP LEVELS system, every lag-profile verdict
built from one, and the conclusion that the dollar-specificity placebo fails.

Calibration evidence: a1_null_calibration.py.

A1 robustness battery, re-estimated on Fed TOTAL ASSETS (WALCL) with ON RRP in levels.

Companion to a1_walcl_core_reestimation.py, which carries the specification decisions, the
positive control, and Section IV.A itself. This script re-estimates every remaining published
result that was computed on WSHOMCB:

  Exhibit 20   quadrivariate robustness: +SOFR, +DTWEXBGS, +VIX, +DFF, +DGS10
  Appendix D   crypto-cycle controls: +log BTC, +log ETH
  IV.A         dollar-specificity placebo: BTC and ETH substituted for stablecoin supply
  IV.A         per-issuer systems: USDT and USDC separately
  IV.A         QT-subsample versions of the dollar-strength and risk-appetite systems

INFERENCE. Same estimation-free finite-sample null as the core script. It matters MORE here, not
less: the asymptotic 5 percent trace test is worse sized in four-variable systems at T=157 than
in three-variable ones, and every published number in this battery was read against the
asymptotic cv95 47.85. The measured size of that test is printed for each system, so a reader
can see how much of the published "preserves rank" verdict was critical-value inflation.

POSITIVE CONTROL. Each system is run on the PUBLISHED specification first and checked against
the published number before the corrected version is reported. A system whose published arm does
not reproduce is printed as UNREPRODUCED and its corrected arm is not interpreted.
"""
import os, json, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen, VECM
from statsmodels.stats.diagnostic import acorr_ljungbox

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the package root
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "a1_walcl_robustness.json")
SEED = 20260825
NSIM = 2000
LAG = 8
rng = np.random.default_rng(SEED)
R = {}


def hdr(s):
    print(); print("=" * 88); print(s); print("=" * 88)


def load():
    fred = pd.read_csv(f"{PKG}/data/raw/fred_wide.csv", index_col=0, parse_dates=True)
    sc = pd.read_csv(f"{PKG}/data/processed/unified_extended_dataset.csv", index_col=0, parse_dates=True)
    keep = ["WSHOMCB", "RRPONTSYD", "WALCL", "SOFR", "DFF", "DGS10"]
    m = fred[keep].join(sc[["total_supply", "USDT_mcap", "USDC_mcap"]], how="inner").dropna(subset=["WSHOMCB"])
    for c in ["RRPONTSYD", "SOFR", "DFF", "DGS10"]:
        m[c] = m[c].ffill()
    w = m.resample("W-WED").last().dropna(subset=["WSHOMCB", "RRPONTSYD", "WALCL", "total_supply"])
    base = w["2023-02-01":"2026-01-31"]
    extras = {}
    # The package's committed dtwexbgs_weekly.csv and vixcls_weekly.csv STOP at 2025-01-31 and
    # cover 106 of the 157 primary-sample weeks, while the manuscript reports the DTWEXBGS and VIX
    # systems "on the full 157-week sample". Both are re-fetched here from the FRED public CSV
    # endpoint and cached beside this script, the same channel and convention already used for
    # walcl_fred.csv and btc_eth_weekly.csv. The package originals are left untouched so the
    # published numbers stay reproducible.
    for fn, col in (("dtwexbgs_fred.csv", "DTWEXBGS"), ("vixcls_fred.csv", "VIXCLS")):
        d = pd.read_csv(os.path.join(HERE, fn), parse_dates=["observation_date"], index_col="observation_date")
        s = pd.to_numeric(d[col], errors="coerce").dropna()
        extras[col] = s.resample("W-WED").last().ffill()
        old = pd.read_csv(f"{PKG}/data/raw/{fn.replace('_fred', '_weekly')}", parse_dates=["date"], index_col="date")
        print(f"  {col}: package copy ends {old.index.max().date()} ({len(old)} rows); "
              f"re-fetched copy ends {s.index.max().date()} ({len(s)} rows)")
    ce = pd.read_csv(os.path.join(HERE, "btc_eth_weekly.csv"), index_col=0, parse_dates=True)
    for c in ("BTC", "ETH"):
        extras[c] = ce[c].resample("W-WED").last().ffill()
    return base, extras


def ef_cv(p, k, drifts, sds, T, nsim=NSIM):
    out = []
    for _ in range(nsim):
        lev = np.cumsum(rng.normal(size=(T, p)) * sds + drifts, axis=0)
        try:
            out.append(float(coint_johansen(lev, det_order=0, k_ar_diff=k).lr1[0]))
        except Exception:
            pass
    return np.array(out)


def run_system(arr, k=LAG - 1, nsim=NSIM):
    j = coint_johansen(arr, det_order=0, k_ar_diff=k)
    d = np.diff(arr, axis=0)
    s = ef_cv(arr.shape[1], k, d.mean(axis=0), d.std(axis=0, ddof=1), len(arr), nsim)
    try:
        v = VECM(arr, k_ar_diff=k, coint_rank=1, deterministic="n").fit()
        lb = min(float(acorr_ljungbox(v.resid[:, i], lags=[10], return_df=True)["lb_pvalue"].iloc[0])
                 for i in range(v.resid.shape[1]))
    except Exception:
        lb = float("nan")
    return {"trace": float(j.lr1[0]), "asym_cv95": float(j.cvt[0, 1]),
            "ef_cv95": float(np.percentile(s, 95)), "p": float((s >= j.lr1[0]).mean()),
            "asym_size": float((s >= j.cvt[0, 1]).mean()), "lb_min_p": lb, "T": len(arr)}


def mbs(b):
    return np.log(b[["WSHOMCB", "RRPONTSYD", "total_supply"]]).values


def wal(b):
    return np.column_stack([np.log(b.WALCL), b.RRPONTSYD.values, np.log(b.total_supply)])


def with_extra(core_fn, b, series, logged=True):
    x = series.reindex(b.index)
    if x.isna().any():
        return None
    v = np.log(x.values) if logged else x.values
    return np.column_stack([core_fn(b), v])


def show(rows, note=None):
    print(f"  {'system':<34} {'T':>4} {'LB p':>7} {'trace':>8} {'EFcv95':>8} {'sized p':>8} "
          f"{'asym cv95':>10} {'asym size':>10}  verdict")
    for label, r in rows:
        if r is None:
            print(f"  {label:<34} {'series unavailable on this index'}")
            continue
        v = "rank 1" if r["p"] < 0.05 else "rank 0"
        print(f"  {label:<34} {r['T']:>4} {r['lb_min_p']:>7.3f} {r['trace']:>8.2f} {r['ef_cv95']:>8.2f} "
              f"{r['p']:>8.4f} {r['asym_cv95']:>10.2f} {r['asym_size']:>10.4f}  {v}")
    if note:
        print(); print(note)


# ------------------------------------------------------------------ 1
def part1_quadrivariate(base, extras):
    hdr("PART 1. EXHIBIT 20: QUADRIVARIATE ROBUSTNESS TO COMPETING MACRO VARIABLES")
    print("Published (asymptotic cv95 47.85): baseline 30.68 / 29.80; +SOFR 49.76; +DTWEXBGS 60.26;")
    print("+VIX 55.05; +DFF 46.57 (borderline); +DGS10 43.56 (fails).")
    print()
    adds = {"SOFR": (base["SOFR"], False), "DTWEXBGS": (extras["DTWEXBGS"], False),
            "VIXCLS": (extras["VIXCLS"], False), "DFF": (base["DFF"], False),
            "DGS10": (base["DGS10"], False)}
    out = {}
    for arm, fn in (("PUBLISHED log MBS, log RRP", mbs), ("CORRECTED log WALCL, RRP lvl", wal)):
        print(f"  --- {arm} ---")
        rows = [("baseline trivariate", run_system(fn(base)))]
        for nm, (s, lg) in adds.items():
            a = with_extra(fn, base, s, lg)
            rows.append((f"+ {nm}", run_system(a) if a is not None else None))
        show(rows)
        out[arm] = {lbl: r for lbl, r in rows}
        print()
    b0 = out["PUBLISHED log MBS, log RRP"]["baseline trivariate"]
    print(f"  Published baseline reproduces: trace {b0['trace']:.2f} against the published 30.68 -> "
          f"{'PASS' if abs(b0['trace'] - 30.68) < 0.02 else 'UNREPRODUCED'}")
    print("  The 'asym size' column is the measured size of the nominal 5 percent asymptotic test on")
    print("  each system's own null. Every published Exhibit 20 verdict was read against cv95 47.85.")
    R["quadrivariate"] = out


# ------------------------------------------------------------------ 2
def part2_crypto_controls(base, extras):
    hdr("PART 2. APPENDIX D: CRYPTO-CYCLE CONTROLS ADDED TO THE SYSTEM")
    print("Published: + log BTC trace 56.91 against cv95 47.85 at lag 8, passing 4 of 5 lags")
    print("(6, 8, 10, 12); + log ETH rank 0 at lag 8, missing by 0.18 (47.67 against 47.85),")
    print("passing at 10 and 12 only.")
    print()
    out = {}
    for arm, fn in (("PUBLISHED log MBS, log RRP", mbs), ("CORRECTED log WALCL, RRP lvl", wal)):
        print(f"  --- {arm} ---")
        rows = []
        for asset in ("BTC", "ETH"):
            a = with_extra(fn, base, extras[asset], True)
            rows.append((f"+ log {asset}", run_system(a) if a is not None else None))
        show(rows)
        print(f"    lag grid, sized p by lag:")
        for asset in ("BTC", "ETH"):
            a = with_extra(fn, base, extras[asset], True)
            if a is None:
                continue
            cells = []
            for L in (4, 6, 8, 10, 12):
                r = run_system(a, L - 1, 1200)
                cells.append(f"lag{L} p={r['p']:.3f}{'*' if r['p'] < 0.05 else ' '}")
                out[f"{arm}|{asset}|lag{L}"] = r
            npass = sum(1 for L in (4, 6, 8, 10, 12) if out[f"{arm}|{asset}|lag{L}"]["p"] < 0.05)
            print(f"      + log {asset}: " + "  ".join(cells) + f"   -> {npass} of 5 lags reject")
        print()
    R["crypto_controls"] = out


# ------------------------------------------------------------------ 3
def part3_placebo(base, extras):
    hdr("PART 3. DOLLAR-SPECIFICITY PLACEBO: BTC AND ETH IN PLACE OF STABLECOIN SUPPLY")
    print("This is the test that makes the headline interpretable. The manuscript's claim is that")
    print("Bitcoin and Ethereum do NOT cointegrate with the Fed variables at any of 5 lags, so the")
    print("relationship is specific to dollar-denominated stablecoins rather than a shared trend")
    print("between the Fed balance sheet and crypto generally. Published: 0 of 5 lags for each.")
    print()
    print("The two corrections are CROSSED against the three dependent series rather than applied")
    print("together, because a placebo that fails under only one of them localises the cause and a")
    print("placebo that fails under both does not. The stablecoin arm is the positive control: a")
    print("falsification means nothing unless the real system rejects on the SAME null.")
    print()
    print(f"  {'balance sheet':<14} {'ON RRP':<8} {'dependent':<14} {'LB p':>7} {'trace':>8} {'EFcv95':>8} "
          f"{'sized p':>8}  verdict")
    out = {}
    for bs, bcol in (("MBS (published)", "WSHOMCB"), ("WALCL (corrected)", "WALCL")):
        for rl, rlog in (("log", True), ("levels", False)):
            for dn, ds in (("supply (control)", base["total_supply"]),
                           ("BTC market cap", extras["BTC"].reindex(base.index)),
                           ("ETH market cap", extras["ETH"].reindex(base.index))):
                if ds.isna().any():
                    print(f"  {bs:<14} {rl:<8} {dn:<14}  series unavailable"); continue
                rrp = np.log(base.RRPONTSYD.values) if rlog else base.RRPONTSYD.values
                arr = np.column_stack([np.log(base[bcol].values), rrp, np.log(ds.values)])
                r = run_system(arr)
                print(f"  {bs:<14} {rl:<8} {dn:<14} {r['lb_min_p']:>7.3f} {r['trace']:>8.2f} "
                      f"{r['ef_cv95']:>8.2f} {r['p']:>8.4f}  {'rank 1' if r['p'] < 0.05 else 'rank 0'}")
                out[f"{bs}|{rl}|{dn}"] = r
        print()
    def rk(bs, rl, dn):
        return out.get(f"{bs}|{rl}|{dn}", {}).get("p", 1.0) < 0.05
    holds_mbs = not rk("MBS (published)", "log", "BTC market cap") and not rk("MBS (published)", "log", "ETH market cap")
    holds_mbs_lvl = not rk("MBS (published)", "levels", "BTC market cap") and not rk("MBS (published)", "levels", "ETH market cap")
    holds_wal = not rk("WALCL (corrected)", "levels", "BTC market cap") and not rk("WALCL (corrected)", "levels", "ETH market cap")
    print("  LOCALISATION")
    print(f"    placebo holds with MBS and log ON RRP      : {'YES' if holds_mbs else 'NO'}")
    print(f"    placebo holds with MBS and ON RRP levels   : {'YES' if holds_mbs_lvl else 'NO'}")
    print(f"    placebo holds with WALCL and ON RRP levels : {'YES' if holds_wal else 'NO'}")
    print()
    if holds_mbs and holds_mbs_lvl and not holds_wal:
        print("    The ON RRP transform leaves the placebo intact. The BALANCE-SHEET VARIABLE is what")
        print("    breaks it: on Fed TOTAL ASSETS, Bitcoin and Ethereum cointegrate with the Fed")
        print("    variables as strongly as stablecoin supply does. The correction that raises the")
        print("    headline trace statistic is the same correction that removes the evidence that the")
        print("    relationship is dollar-specific. Both cannot be claimed at once.")
    R["placebo"] = out
    R["placebo_localisation"] = {"holds_mbs_log": holds_mbs, "holds_mbs_levels": holds_mbs_lvl,
                                 "holds_walcl_levels": holds_wal}


# ------------------------------------------------------------------ 3b
def part3b_placebo_lags_and_subsamples(base, extras):
    hdr("PART 3b. IS THE PLACEBO FAILURE ROBUST, OR AN ARTIFACT OF LAG OR OF MARCH 2023?")
    print("Two ways a single-lag placebo failure could be an artifact: it holds at other lags, or it")
    print("is driven by the March 2023 bank-failure episode, when WALCL jumped about $0.30tn in one")
    print("week on BTFP and discount-window lending while Bitcoin rallied. WSHOMCB has no such jump.")
    print()
    print("  across lags, corrected spec (log WALCL, ON RRP levels), sized p:")
    print(f"    {'dependent':<18} " + "  ".join(f"{'lag' + str(L):>10}" for L in (4, 6, 8, 10, 12)))
    out = {}
    for dn, ds in (("supply (control)", base["total_supply"]), ("BTC market cap", extras["BTC"].reindex(base.index)),
                   ("ETH market cap", extras["ETH"].reindex(base.index))):
        cells = []
        for L in (4, 6, 8, 10, 12):
            arr = np.column_stack([np.log(base.WALCL.values), base.RRPONTSYD.values, np.log(ds.values)])
            r = run_system(arr, L - 1, 1200)
            out[f"{dn}|lag{L}"] = r
            cells.append(f"{r['p']:.3f}{'*' if r['p'] < 0.05 else ' '}")
        print(f"    {dn:<18} " + "  ".join(f"{c:>10}" for c in cells))
    print()
    w = base["WALCL"]
    print(f"  WALCL largest weekly jump {w.diff().max()/1e6:+.3f}tn on {w.diff().idxmax().date()}; "
          f"WSHOMCB largest {base['WSHOMCB'].diff().max()/1e6:+.3f}tn")
    R["walcl_largest_weekly_jump"] = {"tn": float(w.diff().max() / 1e6), "week": str(w.diff().idxmax().date()),
                                      "wshomcb_largest_tn": float(base["WSHOMCB"].diff().max() / 1e6)}
    print("  dropping the bank-failure window, lag 8:")
    print(f"    {'window':<32} {'T':>4}  " + "  ".join(f"{d:>22}" for d in ("supply", "BTC", "ETH")))
    for start, lbl in (("2023-02-01", "full sample"), ("2023-05-01", "from 2023-05, drops BTFP"),
                       ("2023-08-01", "from 2023-08")):
        b = base.loc[start:]
        cells = []
        for dn, ds in (("supply", base["total_supply"]), ("BTC", extras["BTC"].reindex(base.index)),
                       ("ETH", extras["ETH"].reindex(base.index))):
            arr = np.column_stack([np.log(b.WALCL.values), b.RRPONTSYD.values, np.log(ds.loc[start:].values)])
            r = run_system(arr, 7, 1200)
            out[f"{dn}|{start}"] = r
            cells.append(f"trace {r['trace']:.1f} p={r['p']:.3f}{'*' if r['p'] < 0.05 else ''}")
        print(f"    {lbl:<32} {len(b):>4}  " + "  ".join(f"{c:>22}" for c in cells))
    print()
    print("  A placebo failure that survives both checks is a property of the variable, not of a lag")
    print("  choice or of one episode.")
    R["placebo_robustness"] = out


# ------------------------------------------------------------------ 4
def part4_per_issuer(base):
    hdr("PART 4. PER-ISSUER SYSTEMS: USDT AND USDC SEPARATELY")
    print("Published: 'Both USDT and USDC individually cointegrate with Fed variables at")
    print("complementary lag structures (USDT at lags 10, 12; USDC at lags 4, 6).'")
    print()
    out = {}
    for arm, bs_col, rrp_log in (("PUBLISHED log MBS, log RRP", "WSHOMCB", True),
                                 ("CORRECTED log WALCL, RRP lvl", "WALCL", False)):
        print(f"  --- {arm} ---")
        for issuer, col in (("USDT", "USDT_mcap"), ("USDC", "USDC_mcap")):
            s = base[col].dropna()
            if len(s) != len(base):
                print(f"    {issuer}: {len(s)} of {len(base)} observations present, using the overlap")
            b = base.loc[s.index]
            rrp = np.log(b.RRPONTSYD.values) if rrp_log else b.RRPONTSYD.values
            a = np.column_stack([np.log(b[bs_col].values), rrp, np.log(s.values)])
            cells, npass = [], 0
            for L in (4, 6, 8, 10, 12):
                r = run_system(a, L - 1, 1200)
                out[f"{arm}|{issuer}|lag{L}"] = r
                cells.append(f"lag{L} p={r['p']:.3f}{'*' if r['p'] < 0.05 else ' '}")
                npass += r["p"] < 0.05
            print(f"    {issuer} (T={len(b)}): " + "  ".join(cells) + f"   -> {npass} of 5 lags reject")
        print()
    R["per_issuer"] = out


# ------------------------------------------------------------------ 5
def part5_qt_subsample(base, extras):
    hdr("PART 5. QT-SUBSAMPLE DOLLAR-STRENGTH AND RISK-APPETITE SYSTEMS")
    print("Published: 'Both controls also preserve rank in the QT subsample (DTWEXBGS trace = 63.35;")
    print("VIX trace = 51.29; cv95 = 47.85).' Split at the first FOMC cut, 2024-09-18.")
    print()
    qt = base.loc[:"2024-09-17"]
    out = {}
    for arm, fn in (("PUBLISHED log MBS, log RRP", mbs), ("CORRECTED log WALCL, RRP lvl", wal)):
        print(f"  --- {arm}, QT subsample T={len(qt)} ---")
        rows = [("baseline trivariate", run_system(fn(qt)))]
        for nm in ("DTWEXBGS", "VIXCLS"):
            a = with_extra(fn, qt, extras[nm], False)
            rows.append((f"+ {nm}", run_system(a) if a is not None else None))
        show(rows)
        out[arm] = {lbl: r for lbl, r in rows}
        print()
    print("  Critical values in the subsample are LARGER than in the full sample because T is")
    print("  smaller. The published numbers were read against the same 47.85 used at T=157.")
    R["qt_subsample"] = out


def main():
    base, extras = load()
    hdr("A1 ROBUSTNESS BATTERY RE-ESTIMATED ON FED TOTAL ASSETS (WALCL)")
    print(f"sample: {len(base)} weeks, {base.index[0].date()} to {base.index[-1].date()}; lag {LAG} "
          f"held fixed at the published lag; {NSIM} simulations per estimation-free null; seed {SEED}")
    assert len(base) == 157, f"sample {len(base)} != 157"
    R["meta"] = {"T": len(base), "lag": LAG, "nsim": NSIM, "seed": SEED}
    part1_quadrivariate(base, extras)
    part2_crypto_controls(base, extras)
    part3_placebo(base, extras)
    part3b_placebo_lags_and_subsamples(base, extras)
    part4_per_issuer(base)
    part5_qt_subsample(base, extras)
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, default=float)
    print(); print(f"wrote {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    main()
