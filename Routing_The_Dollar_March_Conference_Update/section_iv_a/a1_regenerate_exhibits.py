#!/usr/bin/env python3
"""Regenerate Exhibits 1, 2, 3 and 20 on the specification the manuscript actually reports.

WHY. Those four figures still rendered the WSHOMCB-era computation under captions describing the
securities-held-outright re-estimation. A caption that describes a different computation than the
image above it reads as corroboration, which is the same failure mode as a variable mislabelling:
an accurate label attached to a number produced for something else.

WHAT CHANGES IN EACH
  Exhibit 1   IRF bands from a RECURSIVE bootstrap. The scheme in scripts/10_irf_bootstrap.py adds
              resampled residuals to one-step-ahead fitted LEVELS, which never propagates a shock
              through the dynamics; its own committed cache puts the point estimate outside its
              band in 20 of 45 cells. The recursive scheme gives 0 of 45.
  Exhibit 2   FEVD on the securities-held-outright system.
  Exhibit 3   NOT a half-life figure. The headline system carries companion roots OUTSIDE the unit
              circle at lag 8, so its persistence profile decays and then diverges, and its first
              downcrossing of one half is not a half-life. The figure now shows the profile out to
              a ten-year horizon with the divergence visible, and annotates the root count, so the
              exhibit documents the instability instead of hiding it behind a truncated x-axis.
  Exhibit 20  Trace against a CONDITIONAL critical value re-derived per system, replacing a bar
              chart read against a single asymptotic 47.85.

Inputs are the package's own data files plus the caches committed beside this script, so every
figure is reproducible from committed data. Figures go to figures/ beside this script (figures_B/ on
the corrected basket); a1_regenerated_exhibits.json holds the diagnostics. Section IV.A prints the
corrected-basket run (the headline system's largest companion root, 1.0048), which reads the
corrected-basket run of a1_quadrivariate_conditional_null.py:
    python3 -I a1_v50_run_corrected.py B a1_quadrivariate_conditional_null.py
    python3 -I a1_v50_run_corrected.py B a1_regenerate_exhibits.py
"""
import io, json, os, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.vector_ar.vecm import VECM, coint_johansen

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = "_B" if os.environ.get("A1_BASKET") == "B" else ""  # set by a1_v50_run_corrected.py
FIG = os.path.join(HERE, f"figures{SFX}")
os.makedirs(FIG, exist_ok=True)
SEED = 20260826
NS = 2000
H = 26
rng = np.random.default_rng(SEED)
NAV, ACC, MUT = "#1f3864", "#c00000", "#8c8c8c"


PKG = os.path.dirname(HERE)


def pkg(p):
    """A package data file, read from this package (its parent folder)."""
    return os.path.join(PKG, p)



def load():
    fred = pd.read_csv(pkg("data/raw/fred_wide.csv"), index_col=0, parse_dates=True)
    sc = pd.read_csv(pkg("data/processed/unified_extended_dataset.csv"), index_col=0, parse_dates=True)
    m = fred[["WSHOMCB", "RRPONTSYD", "SOFR", "DFF", "DGS10"]].join(
        pd.DataFrame(sc["total_supply"]), how="inner").dropna(subset=["WSHOMCB"])
    for c in ("RRPONTSYD", "SOFR", "DFF", "DGS10"):
        m[c] = m[c].ffill()
    b = m.resample("W-WED").last().dropna(subset=["WSHOMCB", "RRPONTSYD", "total_supply"])["2023-02-01":"2026-01-31"]
    for fn, col in (("WSHOSHO.csv", "WSHOSHO"), ("dtwexbgs_fred.csv", "DTWEXBGS"), ("vixcls_fred.csv", "VIXCLS")):
        d = pd.read_csv(os.path.join(HERE, fn), parse_dates=["observation_date"]).set_index("observation_date")[col]
        b[col] = pd.to_numeric(d, errors="coerce").resample("W-WED").last().ffill().reindex(b.index)
    ce = pd.read_csv(os.path.join(HERE, "btc_eth_weekly.csv"), index_col=0, parse_dates=True)
    for c in ("BTC", "ETH"):
        b[c] = ce[c].resample("W-WED").last().ffill().reindex(b.index)
    return b.dropna()


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(alpha=.25, lw=.6)
    ax.tick_params(labelsize=8)


def roots(A):
    p, n = len(A), A[0].shape[0]
    c = np.zeros((n * p, n * p))
    for i in range(p):
        c[:n, i * n:(i + 1) * n] = A[i]
    if p > 1:
        c[n:, :-n] = np.eye(n * (p - 1))
    return np.sort(np.abs(np.linalg.eigvals(c)))[::-1]


def main():
    b = load()
    arr = np.log(b[["WSHOSHO", "RRPONTSYD", "total_supply"]].values)
    k = 7
    v = VECM(arr, k_ar_diff=k, coint_rank=1, deterministic="n").fit()
    A = [v.var_rep[i] for i in range(v.var_rep.shape[0])]
    rt = roots(A)
    n_out = int((rt > 1.0000001).sum())
    names = ["Fed securities held outright", "ON RRP", "Stablecoin supply"]
    diag = {"roots_outside_unit_circle": n_out, "max_abs_root": float(rt[0]), "T": len(b)}
    print(f"headline system: T={len(b)}, lag 8, roots outside unit circle = {n_out}, max |root| = {rt[0]:.4f}")

    # ---------------- Exhibit 1: recursive-bootstrap IRF
    point = v.irf(H).irfs
    resid = v.resid
    T_, n_, p_ = len(arr), 3, len(A)
    boots = []
    for _ in range(500):
        try:
            e = resid[rng.integers(0, len(resid), len(resid))]
            y = np.zeros((T_, n_)); y[:p_] = arr[:p_]
            for t in range(p_, T_):
                yt = np.zeros(n_)
                for i in range(p_):
                    yt += A[i] @ y[t - 1 - i]
                y[t] = yt + e[min(t - p_, len(e) - 1)]
            boots.append(VECM(pd.DataFrame(y), k_ar_diff=k, coint_rank=1).fit().irf(H).irfs)
        except Exception:
            continue
    ba = np.array(boots)
    lo, hi = np.percentile(ba, 5, axis=0), np.percentile(ba, 95, axis=0)
    outside = sum(1 for i in range(3) for j in range(3) for h in (0, 4, 8, 13, 26)
                  if not (lo[h, i, j] <= point[h, i, j] <= hi[h, i, j]))
    diag["irf_point_outside_own_band"] = f"{outside}/45"
    print(f"exhibit 1: {len(ba)} recursive replications; point outside its own band {outside}/45")
    fig, axes = plt.subplots(3, 3, figsize=(11, 8.5))
    x = np.arange(H + 1)
    for i in range(3):
        for j in range(3):
            ax = axes[i, j]
            ax.fill_between(x, lo[:, i, j], hi[:, i, j], color=NAV, alpha=.16, lw=0)
            ax.plot(x, point[:, i, j], color=NAV, lw=1.7)
            ax.axhline(0, color=MUT, lw=.7, ls="--")
            ax.set_title(f"{names[j]} shock to {names[i]}" if i != j else f"{names[i]} (own shock)", fontsize=8)
            if i == 2: ax.set_xlabel("weeks", fontsize=8)
            style(ax)
    fig.suptitle("Exhibit 1. Impulse responses with 90 percent recursive-bootstrap bands, lag 8",
                 fontsize=11, fontweight="bold")
    fig.text(.5, .012, f"Recursive scheme: resampled residuals propagated through the estimated dynamics "
                       f"({len(ba)} replications). Point estimate lies inside its own band in "
                       f"{45-outside} of 45 checked cells.", ha="center", fontsize=7.6, color=MUT)
    fig.tight_layout(rect=[0, .04, 1, .95]); fig.savefig(f"{FIG}/exhibit01.png", dpi=200); plt.close(fig)

    # ---------------- Exhibit 2: FEVD
    orth = v.irf(H).orth_irfs
    T2, n2, _ = orth.shape
    fev = np.zeros((T2, n2, n2))
    for h in range(T2):
        for i in range(n2):
            tot = sum(float(orth[s, i, :] @ orth[s, i, :]) for s in range(h + 1))
            for j in range(n2):
                fev[h, i, j] = (sum(orth[s, i, j] ** 2 for s in range(h + 1)) / tot) if tot > 0 else 0
    pol = (fev[:, 2, 0] + fev[:, 2, 1]) * 100
    diag["fevd_policy_share_26w"] = round(float(pol[26]), 2)
    print(f"exhibit 2: policy share at 26 weeks = {pol[26]:.1f} percent")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.stackplot(np.arange(H + 1), fev[:, 2, 0] * 100, fev[:, 2, 1] * 100, fev[:, 2, 2] * 100,
                 colors=[NAV, ACC, "#d9d9d9"],
                 labels=["Fed securities held outright", "ON RRP", "own innovations"])
    ax.set_xlim(0, H); ax.set_ylim(0, 100)
    ax.set_xlabel("weeks", fontsize=9); ax.set_ylabel("share of supply forecast-error variance (percent)", fontsize=9)
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_title(f"Exhibit 2. Forecast error variance decomposition of stablecoin supply\n"
                 f"policy innovations account for {pol[26]:.1f} percent at 26 weeks", fontsize=10, fontweight="bold")
    style(ax); fig.tight_layout(); fig.savefig(f"{FIG}/exhibit02.png", dpi=200); plt.close(fig)

    # ---------------- Exhibit 3: persistence profile, divergence visible
    HH = 520
    C = [np.eye(3)]
    for h in range(1, HH + 1):
        Ch = np.zeros((3, 3))
        for i in range(1, min(h, len(A)) + 1):
            Ch += A[i - 1] @ C[h - i]
        C.append(Ch)
    bb, sg = v.beta, np.cov(v.resid.T)
    den = float((bb.T @ sg @ bb).item())
    prof = np.array([float((bb.T @ C[h] @ sg @ bb).item()) / den for h in range(HH + 1)])
    diag["persistence_psi_52"] = round(float(prof[52]), 4)
    diag["persistence_psi_520"] = round(float(prof[HH]), 4)
    print(f"exhibit 3: psi(52)={prof[52]:.3f}, psi(520)={prof[HH]:.3f}")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    a1.plot(np.arange(105), prof[:105], color=NAV, lw=1.8)
    a1.axhline(.5, color=MUT, lw=.8, ls=":"); a1.axhline(0, color=MUT, lw=.7)
    a1.set_title("first two years", fontsize=9); a1.set_xlabel("weeks", fontsize=8)
    a1.set_ylabel("profile", fontsize=8); style(a1)
    a2.plot(np.arange(HH + 1), prof, color=ACC, lw=1.5)
    a2.axhline(.5, color=MUT, lw=.8, ls=":"); a2.axhline(0, color=MUT, lw=.7)
    a2.set_title("ten-year horizon: the profile diverges", fontsize=9); a2.set_xlabel("weeks", fontsize=8)
    style(a2)
    fig.suptitle("Exhibit 3. Persistence profile of the cointegrating equilibrium, reported as a diagnostic",
                 fontsize=11, fontweight="bold")
    fig.text(.5, .045, f"The estimated system carries {n_out} companion roots outside the unit circle at lag 8 "
                       f"(largest {rt[0]:.4f}), so the profile decays and then diverges.",
             ha="center", fontsize=8, color=MUT)
    fig.text(.5, .012, "No half-life is claimed: the first downcrossing of one half is not a half-life "
                       "for a divergent profile.", ha="center", fontsize=8, color=MUT)
    fig.tight_layout(rect=[0, .09, 1, .93]); fig.savefig(f"{FIG}/exhibit03.png", dpi=200); plt.close(fig)

    # ---------------- Exhibit 20: conditional critical values
    q = json.load(open(os.path.join(HERE, f"a1_quadrivariate_conditional_null{SFX}.json")))
    order = [("baseline", "baseline trivariate"), ("exhibit20|SOFR", "+ SOFR"), ("exhibit20|DFF", "+ fed funds rate"),
             ("exhibit20|DTWEXBGS", "+ broad dollar index"), ("exhibit20|VIXCLS", "+ VIX"),
             ("exhibit20|DGS10", "+ 10-year yield"), ("appendixD|BTC", "+ log Bitcoin"), ("appendixD|ETH", "+ log Ethereum")]
    labs = [l for kk, l in order if kk in q]
    tr = [q[kk]["trace"] for kk, _ in order if kk in q]
    cvc = [q[kk]["cv95_conditional"] for kk, _ in order if kk in q]
    pv = [q[kk]["p"] for kk, _ in order if kk in q]
    y = np.arange(len(labs))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.hlines(y, np.minimum(tr, cvc), np.maximum(tr, cvc), color="#d9d9d9", lw=6, zorder=1)
    ax.scatter(cvc, y, color=MUT, s=46, zorder=3, label="conditional 5 percent critical value")
    ax.scatter(tr, y, color=[NAV if p < .05 else ACC for p in pv], s=70, zorder=4, label="trace statistic")
    ax.axvline(47.85, color=ACC, lw=.9, ls="--", alpha=.7)
    ax.text(47.85, -0.62, " asymptotic cv95 = 47.85,\n used by earlier drafts",
            fontsize=7.5, color=ACC, va="center", ha="left")
    for i, p in enumerate(pv):
        ax.text(max(tr[i], cvc[i]) + 1.2, i, f"p = {p:.3f}", va="center", fontsize=8,
                color=NAV if p < .05 else ACC)
    ax.set_yticks(y); ax.set_yticklabels(labs, fontsize=8.5)
    ax.set_ylim(len(labs) - 0.4, -1.05)
    ax.set_xlabel("Johansen trace statistic", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    ax.set_title("Exhibit 20. Cointegration robustness with a critical value re-derived per system",
                 fontsize=10.5, fontweight="bold")
    ax.set_xlim(left=min(min(tr), min(cvc)) - 6, right=max(max(tr), max(cvc)) + 14)
    style(ax)
    fig.text(.5, .012, "Every system clears the single asymptotic critical value that earlier drafts used. "
                       "The trace statistic grows with system dimension and that yardstick did not.",
             ha="center", fontsize=7.6, color=MUT)
    fig.tight_layout(rect=[0, .08, 1, 1]); fig.savefig(f"{FIG}/exhibit20.png", dpi=200); plt.close(fig)

    json.dump(diag, open(os.path.join(HERE, f"a1_regenerated_exhibits{SFX}.json"), "w"), indent=2)
    print("wrote exhibit01.png, exhibit02.png, exhibit03.png, exhibit20.png")


if __name__ == "__main__":
    main()
