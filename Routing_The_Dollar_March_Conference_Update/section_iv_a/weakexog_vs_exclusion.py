#!/usr/bin/env python3
"""Weak exogeneity (alpha_i = 0) versus long-run exclusion (beta_i = 0): which test is the paper's 'weak exogeneity' LR?

Inputs:
  PKG  = the package root, Routing_The_Dollar_March_Conference_Update (default: this folder's parent)
  WEB  = the folder holding WSHOSHO.csv, FRED securities held outright (default: this folder)
Usage: python3 -I weakexog_vs_exclusion.py [<PKG_dir> <WSHOSHO_dir> <out_json>]   (default out: weak_exogeneity.json here)
Section IV.A prints the corrected-basket run (Table 3, the weak-exogeneity LR tests and the headline trace 46.01):
  python3 -I a1_v50_run_corrected.py B weakexog_vs_exclusion.py .. . weak_exogeneity_B.json

Three LR tests per variable i, each against the unrestricted rank-1 Johansen model built from the
SAME S matrices statsmodels' coint_johansen produces (so the unrestricted eigenvalue is the one the
trace statistic uses):

  (1) PACKAGE ROUTINE, reproduced verbatim from scripts/15_weak_exogeneity.py:
        |lambda A'S11A - A'S10 S00^-1 S01 A| = 0, A = I with column i deleted.
      A multiplies the LEVELS side (S11, S10), so this restricts beta = A phi, i.e. beta_i = 0.
      That is Johansen (1995) Theorem 7.2, the LONG-RUN EXCLUSION test.
  (2) LONG-RUN EXCLUSION, computed independently by numerical ML (cross-check of (1)).
  (3) WEAK EXOGENEITY alpha_i = 0, Johansen (1995) Theorem 8.1 / Johansen and Juselius (1990):
        alpha = A psi, B = A_perp = e_i. Partial out B'R0:
        S_aa.b = A'S00A - A'S00B (B'S00B)^-1 B'S00A
        S_a1.b = A'S01  - A'S00B (B'S00B)^-1 B'S01
        S_11.b = S11    - S10B  (B'S00B)^-1 B'S01
        |lambda S_11.b - S_1a.b S_aa.b^-1 S_a1.b| = 0
        LR = T sum_{j<=r} ln((1-lambda*_j)/(1-lambda_j)) ~ chi2(r * (p-m)) = chi2(1)
  (4) WEAK EXOGENEITY by numerical ML (cross-check of (3)).
"""
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.linalg import eigh, eigvals
from scipy.optimize import minimize
from scipy.stats import chi2
from statsmodels.tsa.vector_ar.vecm import VECM, coint_johansen

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
_ARGS = sys.argv[1:4]
PKG = _ARGS[0] if len(_ARGS) > 0 else os.path.dirname(HERE)
WEB = _ARGS[1] if len(_ARGS) > 1 else HERE
OUT = _ARGS[2] if len(_ARGS) > 2 else os.path.join(HERE, "weak_exogeneity.json")


def load(bs):
    """Mirror of 15_weak_exogeneity.load_data / a1_conditional_null.load, plus WSHOSHO join
    exactly as a1_aggregate_block_bootstrap.py does it."""
    fred = pd.read_csv(f"{PKG}/data/raw/fred_wide.csv", index_col=0, parse_dates=True)
    sc = pd.read_csv(f"{PKG}/data/processed/unified_extended_dataset.csv", index_col=0, parse_dates=True)
    m = fred[["WSHOMCB", "RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    m["RRPONTSYD"] = m["RRPONTSYD"].ffill()
    b = m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
    if bs == "WSHOSHO":
        sho = pd.read_csv(f"{WEB}/WSHOSHO.csv", index_col=0, parse_dates=True)
        b = b.join(sho[["WSHOSHO"]].resample("W-WED").last().ffill(), how="left")
        assert int(b.WSHOSHO.isna().sum()) == 0
    df = np.log(b[[bs, "RRPONTSYD", "total_supply"]])
    return df


def smats(j):
    r0, r1 = j.r0t, j.rkt
    T = r0.shape[0]
    return r0.T @ r0 / T, r1.T @ r0 / T, r1.T @ r1 / T, T


def unres_eigs(S00, S10, S11):
    S01 = S10.T
    return np.sort(np.real(eigvals(S10 @ np.linalg.solve(S00, S01), S11)))[::-1]


def pkg_routine(S00, S10, S11, T, lam1, i):
    p = S00.shape[0]
    A = np.delete(np.eye(p), i, axis=1)
    res = np.sort(np.real(eigvals(A.T @ S10 @ np.linalg.inv(S00) @ S10.T @ A, A.T @ S11 @ A)))[::-1]
    return T * (np.log(1 - res[0]) - np.log(1 - lam1)), res[0]


def weak_exog(S00, S10, S11, T, lam1, i):
    p = S00.shape[0]
    S01 = S10.T
    A = np.delete(np.eye(p), i, axis=1)
    B = np.eye(p)[:, [i]]
    Sbb_inv = np.linalg.inv(B.T @ S00 @ B)
    Saa_b = A.T @ S00 @ A - A.T @ S00 @ B @ Sbb_inv @ B.T @ S00 @ A
    Sa1_b = A.T @ S01 - A.T @ S00 @ B @ Sbb_inv @ B.T @ S01
    S11_b = S11 - S10 @ B @ Sbb_inv @ B.T @ S01
    M = Sa1_b.T @ np.linalg.solve(Saa_b, Sa1_b)
    res = np.sort(np.real(eigvals(M, S11_b)))[::-1]
    # Johansen (1995) eq. (8.6): LR uses the conditional eigenvalue. The ratio form below is the
    # standard -2lnQ = T sum ln(1-lam*) - T sum ln(1-lam) for the rank-r problem.
    return T * (np.log(1 - res[0]) - np.log(1 - lam1)), res[0]


def negll(Sigma, T):
    sign, ld = np.linalg.slogdet(Sigma)
    return 0.5 * T * ld if sign > 0 else 1e12


def sigma(S00, S10, S11, a, b):
    a = a.reshape(-1, 1); b = b.reshape(-1, 1)
    S01 = S10.T
    return S00 - a @ b.T @ S10 - S01 @ b @ a.T + a @ b.T @ S11 @ b @ a.T


def ml(S00, S10, S11, T, restrict=None, i=None, starts=8, seed=0):
    """Concentrated Gaussian ML for rank 1, alpha concentrated out analytically given beta,
    beta searched numerically (multi-start Nelder-Mead). Independent of the eigenvalue routes.
    restrict: None, 'alpha' (alpha_i = 0) or 'beta' (beta_i = 0). Returns T/2 ln|Sigma_hat|."""
    p = S00.shape[0]
    S01 = S10.T
    rng = np.random.default_rng(seed)
    norm = 0 if not (restrict == "beta" and i == 0) else 1
    free = [k for k in range(p) if k != norm and not (restrict == "beta" and k == i)]

    def beta_of(th):
        b = np.zeros(p); b[norm] = 1.0; b[free] = th
        return b.reshape(-1, 1)

    def f(th):
        b = beta_of(th)
        if restrict != "alpha":
            Sig = S00 - S01 @ b @ np.linalg.inv(b.T @ S11 @ b) @ b.T @ S10
            return negll(Sig, T)
        # alpha_i = 0: x_i equation has no EC term; factor density as f(x_i) f(x_a | x_i)
        a_idx = [k for k in range(p) if k != i]
        s_ii = S00[i, i]
        # regressors for the conditional block: [R0_i, beta'R1]; build second moments
        Z = np.zeros((2, 2)); Z[0, 0] = s_ii; Z[0, 1] = Z[1, 0] = (S01[i] @ b).item()
        Z[1, 1] = (b.T @ S11 @ b).item()
        Y_Z = np.column_stack([S00[a_idx, i], (S01[a_idx] @ b).ravel()])
        Sig_a = S00[np.ix_(a_idx, a_idx)] - Y_Z @ np.linalg.solve(Z, Y_Z.T)
        sgn, ld = np.linalg.slogdet(Sig_a)
        return 0.5 * T * (ld + np.log(s_ii)) if sgn > 0 else 1e12

    best = None
    for _ in range(starts):
        x0 = rng.normal(scale=3.0, size=len(free))
        r = minimize(f, x0, method="Nelder-Mead", options={"xatol": 1e-12, "fatol": 1e-13, "maxiter": 20000})
        if best is None or r.fun < best.fun:
            best = r
    return best.fun, None, beta_of(best.x).ravel()


def run(bs, det, k_ar_diff, do_ml):
    df = load(bs)
    j = coint_johansen(df.values, det_order=det, k_ar_diff=k_ar_diff)
    S00, S10, S11, T = smats(j)
    lam = unres_eigs(S00, S10, S11)
    ctrl = float(np.max(np.abs(lam - np.sort(np.real(j.eig))[::-1])))
    assert ctrl < 1e-8, ctrl
    # ML cross-check of the unrestricted max: -T/2 ln|S00| - T/2 ln(1-lam1) closed form
    ll_unr_closed = 0.5 * T * (np.linalg.slogdet(S00)[1] + np.log(1 - lam[0]))
    ll_unr_num = ml(S00, S10, S11, T)[0] if do_ml else float("nan")
    rows = {}
    for i, nm in enumerate(df.columns):
        lr_pkg, lam_pkg = pkg_routine(S00, S10, S11, T, lam[0], i)
        lr_we, lam_we = weak_exog(S00, S10, S11, T, lam[0], i)
        if do_ml:
            nl_b, _, _ = ml(S00, S10, S11, T, "beta", i)
            nl_a, a_r, b_r = ml(S00, S10, S11, T, "alpha", i)
            lr_b_ml = 2 * (nl_b - ll_unr_closed)
            lr_a_ml = 2 * (nl_a - ll_unr_closed)
        else:
            lr_b_ml = lr_a_ml = float("nan")
        rows[nm] = {
            "package_routine_LR": float(lr_pkg), "package_routine_p": float(chi2.sf(lr_pkg, 1)),
            "exclusion_beta_ML_LR": float(lr_b_ml), "exclusion_beta_ML_p": float(chi2.sf(lr_b_ml, 1)),
            "weakexog_alpha_LR": float(lr_we), "weakexog_alpha_p": float(chi2.sf(lr_we, 1)),
            "weakexog_alpha_ML_LR": float(lr_a_ml), "weakexog_alpha_ML_p": float(chi2.sf(lr_a_ml, 1)),
            "restricted_eig_pkg": float(lam_pkg), "restricted_eig_weakexog": float(lam_we),
        }
    return {"system": bs, "det_order": det, "k_ar_diff": k_ar_diff, "T_levels": len(df), "T_eff": T,
            "lambda1": float(lam[0]), "trace_r0": float(j.lr1[0]), "eig_control_maxdiff": ctrl,
            "unrestricted_ll_closed_minus_numeric": float(ll_unr_closed - ll_unr_num),
            "sample": [str(df.index[0].date()), str(df.index[-1].date())], "tests": rows}


def vecm_alpha(bs, k_ar_diff, det="n"):
    df = load(bs)
    v = VECM(df.values, k_ar_diff=k_ar_diff, coint_rank=1, deterministic=det).fit()
    b = (v.beta / v.beta[0, 0]).flatten()
    return {"system": bs, "deterministic": det, "beta": b.tolist(),
            "alpha": {nm: {"alpha": float(v.alpha[i, 0]), "se": float(v.stderr_alpha[i][0]),
                           "t": float(v.tvalues_alpha[i][0]), "p": float(v.pvalues_alpha[i][0])}
                      for i, nm in enumerate(df.columns)}}


if __name__ == "__main__":
    R = {"runs": [], "vecm": []}
    for bs in ("WSHOMCB", "WSHOSHO"):
        for det in (0, -1):
            for k in ((7, 9, 11) if det == 0 else (7,)):
                r = run(bs, det, k, do_ml=(k == 7))
                R["runs"].append(r)
                print(f"\n== {bs} det_order={det} lag={k+1} T_eff={r['T_eff']} trace={r['trace_r0']:.2f} "
                      f"lam1={r['lambda1']:.6f} eigctrl={r['eig_control_maxdiff']:.1e} "
                      f"ll(closed-num)={r['unrestricted_ll_closed_minus_numeric']:.2e}")
                print(f"  {'variable':<14}{'pkgLR':>9}{'p':>9}{'beta0 ML':>10}{'p':>9}"
                      f"{'alpha0 LR':>11}{'p':>9}{'alpha0 ML':>11}{'p':>9}")
                for nm, t in r["tests"].items():
                    print(f"  {nm:<14}{t['package_routine_LR']:>9.4f}{t['package_routine_p']:>9.4g}"
                          f"{t['exclusion_beta_ML_LR']:>10.4f}{t['exclusion_beta_ML_p']:>9.4g}"
                          f"{t['weakexog_alpha_LR']:>11.4f}{t['weakexog_alpha_p']:>9.4g}"
                          f"{t['weakexog_alpha_ML_LR']:>11.4f}{t['weakexog_alpha_ML_p']:>9.4g}")
    for bs in ("WSHOMCB", "WSHOSHO"):
        for det in ("n", "ci"):
            v = vecm_alpha(bs, 7, det)
            R["vecm"].append(v)
            print(f"\nVECM {bs} det={det} lag 8 beta={np.round(v['beta'],4).tolist()}")
            for nm, a in v["alpha"].items():
                print(f"  alpha[{nm:<13}] {a['alpha']:+.6f} se {a['se']:.6f} t {a['t']:+.3f} p {a['p']:.4f}")
    json.dump(R, open(OUT, "w"), indent=1)
    print("\nwrote", OUT)
