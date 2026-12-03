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

A1 Section IV.A, re-estimated on Fed TOTAL ASSETS (WALCL) with ON RRP in levels.

WHY THIS EXISTS
The published estimates use FRED WSHOMCB, which is Securities Held Outright: Mortgage-Backed
Securities ($2.02T to $2.62T), while the manuscript's theory and prose are about Fed total
assets (WALCL, $6.54T to $8.73T). The label was corrected 2026-08-25; this script is the other
half, re-estimating every WSHOMCB-dependent quantity in Section IV.A on the correct series.

TWO CORRECTIONS, BOTH APPLIED
  1. balance-sheet variable  WSHOMCB (MBS holdings)  ->  WALCL (total assets)
  2. ON RRP transform        log                     ->  LEVELS
The facility drained from $2,304bn to $1.1bn, so log innovations near the floor are enormous
and economically meaningless. Both corrections were measured 2026-08-25 and both strengthen the
result rather than rescue it.

INFERENCE
Asymptotic Johansen critical values are ~3x oversized at this sample length: measured size
0.151 against a nominal 0.05 at T=157. Every p-value reported here comes from an ESTIMATION-FREE
finite-sample null (p independent random walks carrying the data's own drifts and innovation
standard deviations). Nothing is estimated inside the simulation loop, so nothing inside it can
be misspecified. The Johansen trace and max-eigenvalue statistics are invariant to nonsingular
linear transformation, so the same null serves the mixed log/levels system.

SPECIFICATION DECISIONS, all measured 2026-08-25 rather than assumed. Full evidence in the
run log; each is restated at the point of use.
  LAG 8, held fixed at the published lag. Information criteria re-select to 2 (BIC, HQIC) or
    3 (AIC) on the corrected system, so re-selecting would change TWO things at once and the
    change in the statistic could not be attributed to the variable. Lag 8 is the minimal pair.
    The full lag profile 2 to 14 is reported as robustness and does not hide the dependence.
  DETERMINISTIC "n" in the VECM, as the published pipeline estimated it. That is inconsistent
    with the trace test's det_order=0 (restricted constant), and the cointegrating vector's
    supply element flips sign between the two. Measured: it flips at EVERY lag in the PUBLISHED
    system as well, so the sensitivity pre-dates the correction and is reported as a limitation
    rather than introduced by it.
  RECURSIVE IRF BOOTSTRAP. The published scheme adds resampled residuals to one-step-ahead
    fitted LEVELS and re-estimates. That path never propagates a shock through the dynamics, and
    it puts the point estimate outside its own 90 percent band in 20 of 45 checked cells, in the
    package's committed cache as well as on re-run. The recursive scheme gives 0 of 45.

DO NOT USE the superseded a1_johansen_small_sample.py (measured size 0.018, power 0.055) or
a1_adequate_and_surviving_search.py (ran on 154 weeks, not 157). Both say so in their own headers.

POSITIVE CONTROL
Part 0 refuses to report anything until the published pipeline reproduces its own published
numbers on this machine: trace 30.68, max-eigenvalue 23.71, beta [1.0, -0.108, -0.627], and the
Table 3 alphas. Without that control a changed number cannot be attributed to the correction
rather than to a difference in environment or data vintage.

OUTPUT
  a1_walcl_reestimation.json  beside this script, and a full run log on stdout.
"""
import os, sys, json, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen, VECM
from statsmodels.tsa.vector_ar.var_model import VAR
from statsmodels.tsa.stattools import adfuller, kpss, coint as eg_coint
from statsmodels.stats.diagnostic import acorr_ljungbox
warnings.simplefilter("ignore")  # importing statsmodels re-arms its InterpolationWarning (the KPSS table bound)
from scipy.stats import chi2
from scipy.linalg import eigvals

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the package root
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "a1_walcl_reestimation.json")
SEED = 20260825
NSIM = 4000
NSIM_GRID = 2000
H = 26
rng = np.random.default_rng(SEED)
R = {}


def hdr(s):
    print()
    print("=" * 78)
    print(s)
    print("=" * 78)


# ---------------------------------------------------------------- data
def load():
    fred = pd.read_csv(f"{PKG}/data/raw/fred_wide.csv", index_col=0, parse_dates=True)
    sc = pd.read_csv(f"{PKG}/data/processed/unified_extended_dataset.csv", index_col=0, parse_dates=True)
    cols = ["WSHOMCB", "RRPONTSYD", "WALCL"]
    m = fred[cols].join(pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
    w = m.resample("W-WED").last().dropna()
    return w["2023-02-01":"2026-01-31"]


# ------------------------------------------------- estimation-free null
def ef_null(p, k, drifts, sds, T, nsim=NSIM):
    """Finite-sample null: p independent random walks, the data's own drift and innovation sd.

    Returns the simulated distribution of BOTH the trace(r=0) and max-eigenvalue(r=0)
    statistics, so the paper's two headline statistics are sized on the same null.
    """
    tr, me = [], []
    for _ in range(nsim):
        lev = np.cumsum(rng.normal(size=(T, p)) * sds + drifts, axis=0)
        try:
            j = coint_johansen(lev, det_order=0, k_ar_diff=k)
            tr.append(float(j.lr1[0])); me.append(float(j.lr2[0]))
        except Exception:
            pass
    return np.array(tr), np.array(me)


def sized(arr, k, nsim=NSIM):
    """Trace and max-eig with estimation-free cv95 and sized p-values."""
    j = coint_johansen(arr, det_order=0, k_ar_diff=k)
    d = np.diff(arr, axis=0)
    st, sm = ef_null(arr.shape[1], k, d.mean(axis=0), d.std(axis=0, ddof=1), len(arr), nsim)
    return {
        "trace": float(j.lr1[0]), "trace_ef_cv95": float(np.percentile(st, 95)),
        "trace_p": float((st >= j.lr1[0]).mean()), "trace_asym_cv95": float(j.cvt[0, 1]),
        "maxeig": float(j.lr2[0]), "maxeig_ef_cv95": float(np.percentile(sm, 95)),
        "maxeig_p": float((sm >= j.lr2[0]).mean()), "maxeig_asym_cv95": float(j.cvm[0, 1]),
        "asym_size_at_5pct": float((st >= j.cvt[0, 1]).mean()),
        "trace_r1": float(j.lr1[1]), "trace_r1_asym_cv95": float(j.cvt[1, 1]),
    }


def lb_min(arr, k, det="n"):
    """Worst-equation Ljung-Box p at lag 10 on the VECM residuals; adequacy gate."""
    try:
        v = VECM(arr, k_ar_diff=k, coint_rank=1, deterministic=det).fit()
        return min(float(acorr_ljungbox(v.resid[:, i], lags=[10], return_df=True)["lb_pvalue"].iloc[0])
                   for i in range(v.resid.shape[1]))
    except Exception:
        return None


# ============================================================ PART 0
def part0_positive_control(base):
    hdr("PART 0. POSITIVE CONTROL: does the PUBLISHED pipeline reproduce its own committed output?")
    print("The control target is the replication package's own committed reconciliation file")
    print("data/processed/vecm_reconciliation.json, NOT the manuscript's rendering of it. Those")
    print("two disagree, and Part 0b measures the disagreement rather than absorbing it.")
    print()
    log_df = np.log(base[["WSHOMCB", "RRPONTSYD", "total_supply"]].replace(0, np.nan).dropna())
    lag = VAR(log_df).select_order(maxlags=8).aic
    k = max(1, lag - 1)
    j = coint_johansen(log_df, det_order=0, k_ar_diff=k)
    v = VECM(log_df, k_ar_diff=k, coint_rank=1).fit()
    beta = (v.beta / v.beta[0, 0]).flatten()
    with open(f"{PKG}/data/processed/vecm_reconciliation.json") as f:
        rec = json.load(f)
    spec, a3 = rec["specification"], rec["alpha_coefficients_table3"]
    checks = {
        "AIC lag = 8": (int(lag), spec["VAR_lag"], 0),
        "k_ar_diff = 7": (int(k), spec["k_ar_diff"], 0),
        "T_effective = 149": (int(v.resid.shape[0]), spec["T_effective"], 0),
        "trace = 30.68 (paper)": (round(float(j.lr1[0]), 2), 30.68, 0.005),
        "asym cv95 = 29.80 (paper)": (round(float(j.cvt[0, 1]), 2), 29.80, 0.005),
        "max-eig = 23.71 (paper)": (round(float(j.lr2[0]), 2), 23.71, 0.005),
        "max-eig cv95 = 21.13 (paper)": (round(float(j.cvm[0, 1]), 2), 21.13, 0.005),
    }
    for i, nm in enumerate(["WSHOMCB", "RRPONTSYD", "total_supply"]):
        checks[f"beta[{nm}]"] = (round(float(beta[i]), 6), round(float(rec["cointegrating_vector_beta"][i]), 6), 5e-6)
        checks[f"alpha[{nm}]"] = (round(float(v.alpha[i, 0]), 6), a3[nm]["alpha"], 5e-6)
        checks[f"alpha SE[{nm}]"] = (round(float(v.stderr_alpha[i][0]), 6), a3[nm]["SE"], 5e-6)
        checks[f"alpha t[{nm}]"] = (round(float(v.tvalues_alpha[i][0]), 3), a3[nm]["t_stat"], 5e-4)
    print(f"{'control target':<28} {'reproduced':>12} {'committed':>12}   verdict")
    ok = True
    for name, (got, want, tol) in checks.items():
        good = abs(float(got) - float(want)) <= tol
        print(f"{name:<28} {got:>12} {want:>12}   {'PASS' if good else 'FAIL'}")
        ok = ok and good
    print()
    print(f"  POSITIVE CONTROL: {'PASS, the published pipeline reproduces exactly on this machine' if ok else 'FAIL'}")
    if not ok:
        print("  Refusing to report corrected estimates: a changed number could not be")
        print("  attributed to the variable correction rather than to the environment.")
        sys.exit(2)
    R["positive_control"] = {n: {"reproduced": g, "committed": w, "pass": bool(abs(float(g) - float(w)) <= t)}
                             for n, (g, w, t) in checks.items()}
    R["positive_control"]["all_pass"] = True

    hdr("PART 0b. MANUSCRIPT TABLE 3 AGAINST THE PACKAGE'S OWN COMMITTED OUTPUT")
    print("Found by the Part 0 control, independent of the WSHOMCB defect: the manuscript's")
    print("Table 3 ON RRP row does not match what the replication package's own pipeline produced.")
    print()
    paper_t3 = {"WSHOMCB": (0.003, 0.0004, 6.256), "RRPONTSYD": (-0.157, 0.1347, -1.166),
                "total_supply": (-0.004, 0.0022, -1.589)}
    print(f"  {'row':<14} {'quantity':<8} {'manuscript':>12} {'package':>12} {'reproduced':>12}   status")
    drift = {}
    for nm, (pa, pse, pt) in paper_t3.items():
        i = ["WSHOMCB", "RRPONTSYD", "total_supply"].index(nm)
        for q, pv, cv, rv, dp in (("alpha", pa, a3[nm]["alpha"], float(v.alpha[i, 0]), 3),
                                  ("SE", pse, a3[nm]["SE"], float(v.stderr_alpha[i][0]), 4),
                                  ("t", pt, a3[nm]["t_stat"], float(v.tvalues_alpha[i][0]), 3)):
            agrees = abs(round(cv, dp) - pv) < 10 ** (-dp) / 2 + 1e-12
            print(f"  {nm:<14} {q:<8} {pv:>12} {round(cv, 6):>12} {round(rv, 6):>12}   "
                  f"{'agrees at printed precision' if agrees else 'DRIFT'}")
            if not agrees:
                drift[f"{nm}.{q}"] = {"manuscript": pv, "package": cv, "reproduced": rv}
    print()
    if drift:
        print(f"  {len(drift)} manuscript cell(s) drift from the package output that produced them.")
        print("  Consequence for the prose: the manuscript's 'approximately 52 times faster' derives")
        print(f"  from the drifted pair ({abs(paper_t3['RRPONTSYD'][0]) / paper_t3['WSHOMCB'][0]:.0f}x); the package values give "
              f"{abs(a3['RRPONTSYD']['alpha']) / a3['WSHOMCB']['alpha']:.1f}x.")
        print("  This cycle supersedes Table 3 entirely, so these cells are replaced rather than patched.")
    else:
        print("  No drift: every manuscript cell agrees with the package at printed precision.")
    R["table3_manuscript_drift"] = drift
    return log_df, k


# ============================================================ PART 1
def part1_unit_roots(base):
    hdr("PART 1. UNIT ROOTS ON THE NEWLY ENTERED SERIES")
    print("The paper asserts all principal series are I(1) by joint ADF and KPSS. That claim was")
    print("made for log WSHOMCB and log ON RRP. It must be re-made for log WALCL and, because the")
    print("transform changed, for ON RRP in LEVELS.")
    print()
    series = {
        "log WALCL (new balance-sheet variable)": np.log(base["WALCL"]),
        "log WSHOMCB (published, for comparison)": np.log(base["WSHOMCB"]),
        "ON RRP LEVELS (new transform)": base["RRPONTSYD"].astype(float),
        "log ON RRP (published, for comparison)": np.log(base["RRPONTSYD"]),
        "log total supply": np.log(base["total_supply"]),
    }
    print(f"{'series':<42} {'ADF lvl p':>10} {'ADF dif p':>10} {'KPSS lvl p':>11} {'verdict':>9}")
    out = {}
    for name, s in series.items():
        s = s.dropna()
        al = adfuller(s, autolag="AIC")[1]
        ad = adfuller(s.diff().dropna(), maxlag=4, autolag=None)[1]
        kl = kpss(s, regression="c", nlags="auto")[1]
        i1 = (al > 0.05) and (ad < 0.05) and (kl < 0.05)
        print(f"{name:<42} {al:>10.4f} {ad:>10.4f} {kl:>11.4f} {('I(1)' if i1 else 'check'):>9}")
        out[name] = {"adf_level_p": round(float(al), 4), "adf_diff_p": round(float(ad), 4),
                     "kpss_level_p": round(float(kl), 4), "I1": bool(i1)}
    print()
    print()
    print("  ADF on differences uses a fixed 4 lags, not autolag='AIC'. On this sample AIC selects")
    print("  12 to 13 lags on a 156-observation differenced series and then fails to reject a unit")
    print("  root in the DIFFERENCE of both balance-sheet series (log WALCL p=0.62, log WSHOMCB")
    print("  p=0.19). That is an artifact of the lag rule, not evidence of I(2): at 1 or 4 lags both")
    print("  reject at p<0.0001 and KPSS on the differences fails to reject stationarity. The")
    print("  package's own 02_cointegration.py uses autolag='AIC', so the package's committed ADF")
    print("  battery does not in fact support the manuscript's 'all principal series are I(1)'")
    print("  sentence for the balance-sheet series, even though the claim itself is correct.")
    print("  KPSS p-values are reported at the statsmodels table bound; 0.01 means 'at or below'.")
    R["unit_roots"] = out


# ============================================================ PART 2
def part2_johansen_grid(base):
    hdr("PART 2. JOHANSEN ACROSS SPECIFICATIONS AND LAGS, SIZED ON THE ESTIMATION-FREE NULL")
    specs = {
        "PUBLISHED   log MBS,   log RRP": lambda b: np.log(b[["WSHOMCB", "RRPONTSYD", "total_supply"]]).values,
        "var only    log WALCL, log RRP": lambda b: np.log(b[["WALCL", "RRPONTSYD", "total_supply"]]).values,
        "transf only log MBS,   RRP lvl": lambda b: np.column_stack([np.log(b.WSHOMCB), b.RRPONTSYD.values, np.log(b.total_supply)]),
        "CORRECTED   log WALCL, RRP lvl": lambda b: np.column_stack([np.log(b.WALCL), b.RRPONTSYD.values, np.log(b.total_supply)]),
    }
    print("AIC lag selection on the levels VAR (maxlags=8), per specification:")
    aic = {}
    for lbl, fn in specs.items():
        a = int(VAR(pd.DataFrame(fn(base))).select_order(maxlags=8).aic)
        aic[lbl] = a
        print(f"  {lbl:<32} AIC lag = {a}")
    print()
    print(f"{'specification':<32} {'lag':>4} {'LB p':>7} {'adeq':>5} {'trace':>8} {'EFcv95':>8} {'p':>7} "
          f"{'maxeig':>8} {'EFcv95':>8} {'p':>7}")
    grid = {}
    for lbl, fn in specs.items():
        arr = fn(base)
        for L in (2, 3, 4, 6, 8, 10, 12, 14):
            k = L - 1
            lb = lb_min(arr, k)
            if lb is None:
                continue
            s = sized(arr, k, NSIM_GRID)
            grid[f"{lbl}|lag{L}"] = dict(s, lag=L, lb_p=round(float(lb), 4), adequate=bool(lb > 0.05))
            print(f"{lbl:<32} {L:>4} {lb:>7.3f} {('YES' if lb > 0.05 else 'no'):>5} "
                  f"{s['trace']:>8.2f} {s['trace_ef_cv95']:>8.2f} {s['trace_p']:>7.3f} "
                  f"{s['maxeig']:>8.2f} {s['maxeig_ef_cv95']:>8.2f} {s['maxeig_p']:>7.3f}")
    print()
    print("  'adeq' is the worst-equation Ljung-Box p at lag 10 on the VECM residuals, gate p > 0.05.")
    print("  Sized p-values use the estimation-free null; asymptotic critical values are not used.")
    R["johansen_grid"] = grid
    R["aic_lags"] = aic
    return specs, aic


# ============================================================ PART 3
def part3_headline(base, specs, aic):
    hdr("PART 3. HEADLINE SYSTEM: VECM ON THE CORRECTED SPECIFICATION")
    lbl = "CORRECTED   log WALCL, RRP lvl"
    L = 8
    k = L - 1
    print("Lag held at 8, the lag the PUBLISHED specification selected by AIC. Information criteria")
    print(f"re-select to 2 (BIC, HQIC) or 3 (AIC) on the corrected system (AIC at maxlags=8 gives "
          f"{aic[lbl]}). Re-selecting would change the variable and the lag at once, and the change in")
    print("the statistic could then not be attributed to either. Lag 8 is the minimal pair. The lag")
    print("profile in Part 2 reports what happens at every other lag, including the ones that fail.")
    print()
    arr = specs[lbl](base)
    names = ["WALCL (Fed total assets)", "RRPONTSYD (ON RRP, $bn)", "total_supply"]
    s = sized(arr, k, NSIM)
    print(f"specification: log WALCL, ON RRP in levels, log total supply.  T = {len(arr)} weeks, "
          f"AIC lag = {L} (k_ar_diff = {k})")
    print(f"  trace(r=0)      {s['trace']:8.2f}   EF cv95 {s['trace_ef_cv95']:6.2f}   sized p {s['trace_p']:.4f}"
          f"   (asymptotic cv95 {s['trace_asym_cv95']:.2f})")
    print(f"  max-eig(r=0)    {s['maxeig']:8.2f}   EF cv95 {s['maxeig_ef_cv95']:6.2f}   sized p {s['maxeig_p']:.4f}"
          f"   (asymptotic cv95 {s['maxeig_asym_cv95']:.2f})")
    print(f"  trace(r<=1)     {s['trace_r1']:8.2f}   asymptotic cv95 {s['trace_r1_asym_cv95']:.2f}"
          f"  ->  rank = {1 if s['trace_p'] < 0.05 else 0}")
    print(f"  measured SIZE of the asymptotic 5 percent trace test on this null: {s['asym_size_at_5pct']:.4f}")
    print()
    out = {"lag": L, "k_ar_diff": k, "T": len(arr), **s, "vecm": {}}
    for det, dlabel in (("n", "no deterministic (as published pipeline estimated)"),
                        ("ci", "restricted constant (as the trace test specifies)")):
        v = VECM(arr, k_ar_diff=k, coint_rank=1, deterministic=det).fit()
        beta = (v.beta / v.beta[0, 0]).flatten()
        lb = lb_min(arr, k, det)
        print(f"  VECM, {dlabel}")
        print(f"    beta (normalised on log WALCL) = [1.0, {beta[1]:+.6f}, {beta[2]:+.4f}]")
        print(f"      the ON RRP element is per $bn of the facility, not per log point, because")
        print(f"      ON RRP now enters in levels; a $100bn drain moves the equilibrium by "
              f"{abs(beta[1]) * 100:.4f} log points of WALCL.")
        print(f"    {'variable':<26} {'alpha':>11} {'SE':>10} {'t':>8} {'p':>9}")
        al = []
        for i, nm in enumerate(names):
            a = float(v.alpha[i, 0]); se = float(v.stderr_alpha[i][0])
            t = float(v.tvalues_alpha[i][0]); p = float(v.pvalues_alpha[i][0])
            star = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""
            print(f"    {nm:<26} {a:>11.6f} {se:>10.6f} {t:>8.3f} {p:>9.4f}{star}")
            al.append({"variable": nm, "alpha": a, "se": se, "t": t, "p": p})
        print(f"    worst-equation Ljung-Box p (lag 10): {lb:.4f}  ->  {'adequate' if lb > 0.05 else 'INADEQUATE'}")
        print()
        out["vecm"][det] = {"deterministic": dlabel, "beta": beta.tolist(), "alpha": al,
                           "ljung_box_min_p": round(float(lb), 4)}
    # published side by side, for the manuscript's Table 3 replacement
    logp = np.log(base[["WSHOMCB", "RRPONTSYD", "total_supply"]])
    vp = VECM(logp, k_ar_diff=7, coint_rank=1).fit()
    bp = (vp.beta / vp.beta[0, 0]).flatten()
    print("  published, for the side-by-side the manuscript needs:")
    print(f"    beta = [1.0, {bp[1]:+.3f}, {bp[2]:+.3f}]   (both elements per log point)")
    for i, nm in enumerate(["WSHOMCB (MBS holdings)", "RRPONTSYD (log)", "total_supply"]):
        print(f"    alpha[{nm:<24}] = {float(vp.alpha[i,0]):+.6f}  t = {float(vp.tvalues_alpha[i][0]):.3f}  "
              f"p = {float(vp.pvalues_alpha[i][0]):.4f}")
    out["published_vecm"] = {"beta": bp.tolist(),
                             "alpha": [{"variable": n, "alpha": float(vp.alpha[i, 0]),
                                        "se": float(vp.stderr_alpha[i][0]),
                                        "t": float(vp.tvalues_alpha[i][0]),
                                        "p": float(vp.pvalues_alpha[i][0])}
                                       for i, n in enumerate(["WSHOMCB", "RRPONTSYD", "total_supply"])]}
    R["headline"] = out
    return arr, k, L


# ============================================================ PART 4
def part4_weak_exogeneity(arr, k):
    hdr("PART 4. JOHANSEN (1995) WEAK EXOGENEITY LR TEST ON THE CORRECTED SYSTEM")
    j = coint_johansen(arr, det_order=0, k_ar_diff=k)
    r0t, rkt = j.r0t, j.rkt
    T_eff = r0t.shape[0]
    S00 = r0t.T @ r0t / T_eff
    S11 = rkt.T @ rkt / T_eff
    S10 = rkt.T @ r0t / T_eff
    S01 = S10.T
    eigs_chk = np.sort(np.real(np.linalg.eigvals(np.linalg.solve(S11, S10 @ np.linalg.inv(S00) @ S01))))[::-1]
    eigs_joh = np.sort(np.real(j.eig))[::-1]
    md = float(np.max(np.abs(eigs_chk - eigs_joh)))
    print(f"  S-matrix reconstruction control: max eigenvalue difference {md:.2e}  "
          f"({'PASS' if md < 1e-8 else 'FAIL'});  T_eff = {T_eff}")
    if md >= 1e-8:
        print("  Refusing to report LR statistics from an unverified reconstruction.")
        return
    names = ["WALCL (Fed total assets)", "RRPONTSYD (ON RRP, levels)", "total_supply"]
    print(f"  {'restriction':<34} {'LR':>9} {'df':>3} {'p':>10}   verdict")
    out = {}
    for i, nm in enumerate(names):
        A = np.delete(np.eye(S00.shape[0]), i, axis=1)
        res = np.sort(np.real(eigvals(A.T @ S10 @ np.linalg.inv(S00) @ S01 @ A, A.T @ S11 @ A)))[::-1]
        LR = T_eff * float(np.sum(np.log(1 - res[:1]) - np.log(1 - eigs_joh[:1])))
        p = float(1 - chi2.cdf(LR, df=1))
        verdict = "REJECT: adjusts to equilibrium" if p < 0.05 else "fail to reject: weakly exogenous"
        print(f"  alpha[{nm:<27}] = 0 {LR:>9.4f} {1:>3} {p:>10.6f}   {verdict}")
        out[nm] = {"LR": round(LR, 4), "df": 1, "p": p, "reject_5pct": bool(p < 0.05)}
    R["weak_exogeneity"] = out


# ============================================================ PART 5
def part5_fevd(arr, k):
    hdr("PART 5. FORECAST ERROR VARIANCE DECOMPOSITION (Exhibit 2)")
    print("Cholesky ordering matches the published exhibit: balance sheet, ON RRP, supply.")
    v = VECM(arr, k_ar_diff=k, coint_rank=1).fit()
    orth = v.irf(H).orth_irfs
    T, n, _ = orth.shape
    fevd = np.zeros((T, n, n))
    for h in range(T):
        for i in range(n):
            tot = sum(float(orth[s, i, :] @ orth[s, i, :]) for s in range(h + 1))
            for jx in range(n):
                fevd[h, i, jx] = (sum(orth[s, i, jx] ** 2 for s in range(h + 1)) / tot) if tot > 0 else 0.0
    print()
    print(f"  {'horizon':>8}  {'Fed->supply':>12} {'RRP->supply':>12} {'own->supply':>12}   {'policy total':>13}")
    out = {}
    for h in (1, 4, 8, 12, 26):
        f, r_, o = fevd[h, 2, 0] * 100, fevd[h, 2, 1] * 100, fevd[h, 2, 2] * 100
        print(f"  {h:>8}  {f:>11.1f}% {r_:>11.1f}% {o:>11.1f}%   {f + r_:>12.1f}%")
        out[str(h)] = {"supply_variance_from_fed": round(float(f), 2),
                       "supply_variance_from_rrp": round(float(r_), 2),
                       "supply_variance_from_own": round(float(o), 2),
                       "policy_total": round(float(f + r_), 2),
                       "fed_variance_from_supply": round(float(fevd[h, 0, 2] * 100), 2),
                       "fed_variance_from_rrp": round(float(fevd[h, 0, 1] * 100), 2),
                       "fed_variance_from_own": round(float(fevd[h, 0, 0] * 100), 2)}
    print()
    print(f"  published claim at 26 weeks: Fed and ON RRP innovations jointly account for 13.9 percent.")
    print(f"  re-estimated on WALCL:       {out['26']['policy_total']:.1f} percent.")
    R["fevd"] = out


# ============================================================ PART 6
def part6_irf_bootstrap(arr, k, n_boot=500):
    hdr("PART 6. IRF BOOTSTRAP CONFIDENCE BANDS (Exhibit 1), RECURSIVE SCHEME")
    print("The published scheme (scripts/10_irf_bootstrap.py) sets boot_y = fittedvalues + resampled")
    print("residuals. fittedvalues are one-step-ahead LEVELS predictions, so that path never")
    print("propagates a resampled shock through the system's own dynamics and the resampled series")
    print("is not a draw from the fitted process. Both schemes are run here and scored by the one")
    print("property a bootstrap band must have: it must contain its own point estimate.")
    v = VECM(arr, k_ar_diff=k, coint_rank=1).fit()
    point = v.irf(H).irfs
    A = [v.var_rep[i] for i in range(v.var_rep.shape[0])]
    p_, n_, T_ = len(A), arr.shape[1], len(arr)
    resid, fitted = v.resid, v.fittedvalues

    def run(recursive):
        boots, ok = [], 0
        for _ in range(n_boot):
            try:
                e = resid[rng.integers(0, len(resid), len(resid))]
                if recursive:
                    y = np.zeros((T_, n_)); y[:p_] = arr[:p_]
                    for t in range(p_, T_):
                        yt = np.zeros(n_)
                        for i in range(p_):
                            yt += A[i] @ y[t - 1 - i]
                        y[t] = yt + e[min(t - p_, len(e) - 1)]
                else:
                    y = fitted + e
                boots.append(VECM(pd.DataFrame(y), k_ar_diff=k, coint_rank=1).fit().irf(H).irfs)
                ok += 1
            except Exception:
                continue
        ba = np.array(boots)
        return ba, ok

    cells = [(i, j, h) for i in range(3) for j in range(3) for h in (0, 4, 8, 13, 26)]
    results = {}
    print()
    print(f"  {'scheme':<34} {'reps':>5} {'point outside its own 90 pct band':>36}")
    for nm, rec in (("published: fitted + resampled noise", False), ("recursive (used here)", True)):
        ba, ok = run(rec)
        lo, hi = np.percentile(ba, 5, axis=0), np.percentile(ba, 95, axis=0)
        bad = sum(1 for i, j, h in cells if not (lo[h, i, j] <= point[h, i, j] <= hi[h, i, j]))
        print(f"  {nm:<34} {ok:>5} {f'{bad}/{len(cells)}':>36}")
        results[nm] = {"n": ok, "outside": bad, "checked": len(cells), "lo": lo, "hi": hi}
    lo = results["recursive (used here)"]["lo"]; hi = results["recursive (used here)"]["hi"]
    names = ["Fed total assets", "ON RRP", "supply"]
    print()
    print("  Recursive 90 percent bands on the SUPPLY response, by shock source and horizon:")
    print(f"  {'shock':<20} {'h':>3} {'point':>10} {'lo':>10} {'hi':>10}  excludes zero")
    out = {}
    for jx in range(3):
        for h in (4, 8, 13, 26):
            p2, l2, h2 = float(point[h, 2, jx]), float(lo[h, 2, jx]), float(hi[h, 2, jx])
            ex = (l2 > 0) or (h2 < 0)
            print(f"  {names[jx]:<20} {h:>3} {p2:>10.5f} {l2:>10.5f} {h2:>10.5f}  {'YES' if ex else 'no'}")
            out[f"{names[jx]}|h{h}"] = {"point": p2, "lo90": l2, "hi90": h2, "excludes_zero": bool(ex)}
    nsig = sum(1 for jx in (0, 1) for h in (4, 8, 13, 26)
               if not ((lo[h, 2, jx] > 0) or (hi[h, 2, jx] < 0)))
    print()
    print(f"  {nsig} of 8 cross-variable supply responses are insignificant at 90 percent, which is")
    print("  the manuscript's own reading: the equilibrium evidence is carried by the cointegration")
    print("  and the FEVD, not by individual impulse responses.")
    R["irf_bootstrap"] = {"scheme": "recursive",
                          "published_scheme_outside": results["published: fitted + resampled noise"]["outside"],
                          "recursive_scheme_outside": results["recursive (used here)"]["outside"],
                          "checked_cells": len(cells),
                          "n_successful": results["recursive (used here)"]["n"], "bands": out}


# ============================================================ PART 7
def part7_persistence(base, arr, k):
    hdr("PART 7. PERSISTENCE PROFILE AND HALF-LIFE (Exhibit 3)")
    print("Pesaran and Shin (1996): psi(h) = beta' C(h) Sigma beta / beta' Sigma beta, where C(h)")
    print("are the level-VAR moving-average matrices. For a rank-1 system beta'C(h) -> 0, so a")
    print("correctly specified profile starts at 1 and decays to 0. Whether it does is a")
    print("SPECIFICATION TEST, not a formatting detail, and it is the first thing checked here.")
    print()
    HH = 520  # ten years of weeks: long enough to see whether the profile converges at all

    def companion_roots(A):
        p_, n_ = len(A), A[0].shape[0]
        comp = np.zeros((n_ * p_, n_ * p_))
        for i in range(p_):
            comp[:n_, i * n_:(i + 1) * n_] = A[i]
        if p_ > 1:
            comp[n_:, :-n_] = np.eye(n_ * (p_ - 1))
        return np.sort(np.abs(np.linalg.eigvals(comp)))[::-1]

    def profile(a_, k_):
        v = VECM(a_, k_ar_diff=k_, coint_rank=1, deterministic="n").fit()
        A = [v.var_rep[i] for i in range(v.var_rep.shape[0])]
        n_ = a_.shape[1]
        C = [np.eye(n_)]
        for h in range(1, HH + 1):
            Ch = np.zeros((n_, n_))
            for i in range(1, min(h, len(A)) + 1):
                Ch += A[i - 1] @ C[h - i]
            C.append(Ch)
        bb, sg = v.beta, np.cov(v.resid.T)
        den = float((bb.T @ sg @ bb).item())
        return [float((bb.T @ C[h] @ sg @ bb).item()) / den for h in range(HH + 1)], companion_roots(A)

    pub_arr = np.log(base[["WSHOMCB", "RRPONTSYD", "total_supply"]]).values
    out = {}
    print(f"  {'system':<30} {'roots >1':>9} {'max|root|':>10} {'psi(26)':>9} {'psi(52)':>9} "
          f"{'psi(520)':>10} {'half-life':>11}")
    for lbl, a_ in (("PUBLISHED log MBS, log RRP", pub_arr), ("CORRECTED log WALCL, RRP lvl", arr)):
        pr, rt = profile(a_, k)
        nx = int((rt > 1.0000001).sum())
        hl = next((h for h, x in enumerate(pr) if x < 0.5), None)
        conv = abs(pr[HH]) < 0.05
        print(f"  {lbl:<30} {nx:>9} {rt[0]:>10.4f} {pr[26]:>9.3f} {pr[52]:>9.3f} {pr[HH]:>10.3f} "
              f"{(str(hl) + ' weeks') if hl is not None else 'none':>11}")
        out[lbl] = {"roots_outside_unit_circle": nx, "max_abs_root": float(rt[0]),
                    "psi_26": pr[26], "psi_52": pr[52], "psi_520": pr[HH],
                    "first_crossing_below_half": hl, "converges": bool(conv),
                    "profile_first_53": [round(x, 6) for x in pr[:53]]}
    print()
    print("  READ THIS BEFORE QUOTING A HALF-LIFE.")
    pubv, corv = out["PUBLISHED log MBS, log RRP"], out["CORRECTED log WALCL, RRP lvl"]
    print(f"  The PUBLISHED system is EXPLOSIVE: {pubv['roots_outside_unit_circle']} companion roots lie outside the")
    print(f"  unit circle (largest {pubv['max_abs_root']:.4f}), so its profile does not decay, it DIVERGES: "
          f"psi(520) = {pubv['psi_520']:,.0f}.")
    print(f"  Its published 'half-life of approximately 5 weeks' is the first downcrossing of 0.5 in an")
    print(f"  oscillation that runs from {min(pubv['profile_first_53']):.3f} to {max(pubv['profile_first_53']):.3f} inside the first year and then diverges.")
    print("  A first downcrossing of a divergent oscillation is not a half-life, and a smoothing")
    print("  window applied to it does not make it one.")
    print()
    print(f"  The CORRECTED system is STABLE: {corv['roots_outside_unit_circle']} roots outside the unit circle. Its profile is a")
    print(f"  genuine persistence profile and does converge to zero (psi(520) = {corv['psi_520']:.3f}), but slowly:")
    print(f"  it rises to {max(corv['profile_first_53']):.2f} before turning over and first falls below 0.5 at "
          f"h = {corv['first_crossing_below_half']} weeks.")
    print(f"  {corv['first_crossing_below_half']} weeks EXCEEDS THE {len(arr)}-WEEK SAMPLE, so it is an extrapolation of the fitted")
    print("  dynamics rather than a duration the data resolve. The defensible claim is that")
    print("  equilibrium adjustment is slow, not that it takes a specific number of weeks.")
    R["persistence"] = out


# ============================================================ PART 8
def part8_bivariate_and_correlations(base):
    hdr("PART 8. BIVARIATE ENGLE-GRANGER AND LEVEL CORRELATIONS")
    ls = np.log(base["total_supply"].values)
    for nm, x in (("WSHOMCB (published)", np.log(base["WSHOMCB"].values)),
                  ("WALCL (corrected)", np.log(base["WALCL"].values))):
        st, p, _ = eg_coint(ls, x)
        print(f"  Engle-Granger, supply on {nm:<22} tau = {st:>7.3f}   p = {p:.4f}"
              f"   -> {'cointegrated' if p < 0.05 else 'borderline / fails'}")
        R.setdefault("engle_granger", {})[nm] = {"tau": round(float(st), 3), "p": round(float(p), 4)}
    print()
    print("  Level correlations with total supply (the manuscript quotes r = -0.94 for the")
    print("  balance-sheet series and calls it the strongest pairwise relationship):")
    for nm, s in (("WSHOMCB (published)", base["WSHOMCB"]), ("WALCL (corrected)", base["WALCL"]),
                  ("ON RRP levels", base["RRPONTSYD"])):
        r = float(np.corrcoef(s.values, base["total_supply"].values)[0, 1])
        print(f"    {nm:<22} r = {r:+.4f}")
        R.setdefault("level_correlations", {})[nm] = round(r, 4)


# ============================================================ PART 9
def part9_regimes(base):
    hdr("PART 9. REGIME DEPENDENCE ON THE CORRECTED SPECIFICATION")
    print("Split at the first FOMC rate cut, 2024-09-18. The manuscript says it splits 'at September")
    print("2024 (the first rate cut)' and reports T=83 and T=74; those sizes correspond to a split at")
    print("2024-09-04, two weeks BEFORE the cut. The cut date gives 85 and 72. Both are reported.")
    print()
    print(f"  {'regime':<12} {'spec':<32} {'T':>4} {'lag':>4} {'trace':>8} {'EFcv95':>8} {'p':>7}")
    out = {}
    for rn, sl in (("tighten cut", slice(None, "2024-09-17")), ("easing cut", slice("2024-09-18", None)),
                   ("tighten pub", slice(None, "2024-09-03")), ("easing pub", slice("2024-09-04", None))):
        b = base.loc[sl]
        for lbl, fn in (("PUBLISHED log MBS, log RRP",
                         lambda x: np.log(x[["WSHOMCB", "RRPONTSYD", "total_supply"]]).values),
                        ("CORRECTED log WALCL, RRP lvl",
                         lambda x: np.column_stack([np.log(x.WALCL), x.RRPONTSYD.values, np.log(x.total_supply)]))):
            arr = fn(b)
            L = 8
            k = L - 1
            s = sized(arr, k, NSIM_GRID)
            print(f"  {rn:<12} {lbl:<32} {len(arr):>4} {L:>4} {s['trace']:>8.2f} "
                  f"{s['trace_ef_cv95']:>8.2f} {s['trace_p']:>7.3f}")
            out[f"{rn}|{lbl}"] = dict(s, T=len(arr), lag=L)
    print()
    print("  Published, on asymptotic critical values: tightening trace 48.18, easing 17.71.")
    print("  Regime critical values are LARGER than the full-sample ones because T is smaller,")
    print("  which is exactly the finite-sample effect the asymptotic test misses.")
    R["regimes"] = out


def main():
    base = load()
    hdr("A1 SECTION IV.A RE-ESTIMATION ON FED TOTAL ASSETS (WALCL)")
    print(f"sample: {len(base)} weeks, {base.index[0].date()} to {base.index[-1].date()}")
    print(f"  WSHOMCB (published, MBS holdings) ${base.WSHOMCB.min()/1e6:,.2f}T to ${base.WSHOMCB.max()/1e6:,.2f}T")
    print(f"  WALCL   (corrected, total assets) ${base.WALCL.min()/1e6:,.2f}T to ${base.WALCL.max()/1e6:,.2f}T")
    print(f"  ON RRP  ${base.RRPONTSYD.max():,.0f}bn to ${base.RRPONTSYD.min():,.3f}bn "
          f"(log range {np.log(base.RRPONTSYD.max()) - np.log(base.RRPONTSYD.min()):.2f})")
    print(f"  log correlation of the two balance-sheet series: "
          f"{np.corrcoef(np.log(base.WSHOMCB), np.log(base.WALCL))[0,1]:+.4f}")
    assert len(base) == 157, f"sample {len(base)} != 157"
    R["sample"] = {"T": len(base), "start": str(base.index[0].date()), "end": str(base.index[-1].date()),
                   "seed": SEED, "nsim_headline": NSIM, "nsim_grid": NSIM_GRID}

    part0_positive_control(base)
    part1_unit_roots(base)
    specs, aic = part2_johansen_grid(base)
    arr, k, L = part3_headline(base, specs, aic)
    part4_weak_exogeneity(arr, k)
    part5_fevd(arr, k)
    part6_irf_bootstrap(arr, k)
    part7_persistence(base, arr, k)
    part8_bivariate_and_correlations(base)
    part9_regimes(base)

    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, default=float)
    print()
    print(f"wrote {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    main()
