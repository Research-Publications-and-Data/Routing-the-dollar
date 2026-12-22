#!/usr/bin/env python3
"""A1 Exhibit 5, Exhibit 6 and Table 4 from one producer, on the series and the basket the paper prints.

OUTPUTS
  exhibit05.png  correlation matrix, ONE frequency for every pair: weekly observations as of each H.4.1
                 Wednesday, 2023-02-01 to 2026-01-28 (T = 157, the cointegration sample), daily series sampled on
                 that Wednesday (last value carried forward). Written only with --fig-dir DIR, into DIR.
  exhibit06.png  rolling 90-day and 180-day correlations on Fed mortgage-backed-securities holdings (WSHOMCB), the
                 series the figure plots, titled with that series. Written only with --fig-dir DIR.
  macro_correlations.json (package basket) or macro_correlations_B.json (corrected basket): every printed number,
                 plus Table 4 on WSHOMCB, securities held outright (WSHOSHO) and total assets (WALCL).

INPUT. The package's own data/processed/unified_extended_dataset.csv.

BASKETS. The paper prints Exhibit 5, Exhibit 6 and Table 4 on the corrected stablecoin basket (Section III.C), so run
this file under the wrapper beside it:
    python3 -I a1_v50_run_corrected.py B a1_v48_macro_correlations.py --basket B --fig-dir figures_B
  --basket package (default)  the package basket. CHECK 1 pins the Table 4 printed before the correction
                              (v43 to v47) on WSHOMCB; writes macro_correlations.json.
  --basket B                  under the wrapper, mode B. CHECK 1 pins the Table 4 the paper prints (all three
                              series); CHECK 2 requires the Exhibit 5 and Exhibit 6 values the paper prints. Writes
                              macro_correlations_B.json.
  --basket C                  under the wrapper, mode C: the Table 4 note's sensitivity with Coin Metrics USDT supply
                              before June 2020. CHECK 1 pins the note's pre-COVID row; CHECK 2 its "at most 0.006"
                              against macro_correlations_B.json, so run B first. Writes macro_correlations_C.json.
                              Mode C needs the Coin Metrics series (README.md, Inputs).
Figures are written only with --fig-dir DIR, so a re-run never replaces the committed figures by accident.
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))  # the package root
V50 = HERE  # corrected-basket outputs are written beside this script
FIG = None  # set from --fig-dir; None writes no figures
SRC = os.path.join(PKG, "data", "processed", "unified_extended_dataset.csv")
OUT = os.path.join(HERE, "macro_correlations.json")
BASKET = "package"
P0, P1 = "2023-02-01", "2026-01-31"
CUT = pd.Timestamp("2024-09-18")
SVB = pd.Timestamp("2023-03-10")
NAVY, LIGHT, GREEN, RED = "#1B2A4A", "#7FA7D4", "#2E8B3E", "#C0392B"
plt.rcParams.update({"font.family": "DejaVu Serif", "savefig.dpi": 300, "axes.spines.top": False,
                     "axes.spines.right": False})

VARS = [("total_supply", "Total supply"), ("USDT_mcap", "USDT"), ("USDC_mcap", "USDC"),
        ("DFF", "Fed funds rate"), ("SOFR", "SOFR"), ("DGS10", "10-year Treasury"),
        ("RRPONTSYD", "ON RRP"), ("WSHOSHO", "Securities held outright"),
        ("WALCL", "Fed total assets"), ("WSHOMCB", "Fed MBS holdings")]
TABLE4_PUBLISHED = {"Pre-COVID": -0.977, "COVID QE": 0.927, "Tightening": 0.039, "Easing": -0.984,
                    "Full sample": 0.576}
# The corrected-basket values the paper prints (v51 onward, the paper's Section IV.A.3, Table 4: MBS holdings,
# securities held outright, total assets). CHECK 1 under --basket B.
TABLE4_PAPER_B = {
    "WSHOMCB": {"Pre-COVID": -0.979, "COVID QE": 0.929, "Tightening": -0.034, "Easing": -0.984, "Full sample": 0.570},
    "WSHOSHO": {"Pre-COVID": -0.097, "COVID QE": 0.903, "Tightening": -0.026, "Easing": -0.977, "Full sample": 0.521},
    "WALCL": {"Pre-COVID": 0.522, "COVID QE": 0.878, "Tightening": -0.130, "Easing": -0.964, "Full sample": 0.468}}
# The Table 4 note: "Substituting the Coin Metrics series for USDT before June 2020 moves the pre-COVID row
# to -0.950, -0.446 and +0.198 and changes the COVID QE and full-sample rows by at most 0.006." CHECK 1 and
# CHECK 2 under --basket C.
TABLE4_NOTE_C = {"WSHOMCB": {"Pre-COVID": -0.950}, "WSHOSHO": {"Pre-COVID": -0.446}, "WALCL": {"Pre-COVID": 0.198}}
NOTE_C_MAX_CHANGE = 0.006
# What Section IV.A.2 and the Exhibit 5 and Exhibit 6 captions print on the corrected basket, at the printed
# precision (two decimals). CHECK 2 under --basket B.
EXHIBIT05_PAPER_B = {"DFF": -0.88, "SOFR": -0.86, "RRPONTSYD": -0.74, "WSHOSHO": -0.87, "WALCL": -0.87,
                     "WSHOMCB": -0.95}
EXHIBIT06_PAPER_B = {"r180_mean_after_cut": -0.94, "r180_mean_before_cut_since_2019": 0.29,
                     "r180_mean_before_cut_primary": 0.06, "full_sample_r": 0.57}
REGIMES = [("Pre-COVID", "2019-01-01", "2020-02-29"), ("COVID QE", "2020-03-01", "2022-03-31"),
           ("Tightening", "2022-04-01", "2024-08-31"), ("Easing", "2024-09-01", "2026-01-31"),
           ("Full sample", "2019-01-01", "2026-01-31")]
R = {}


def weekly_panel(u):
    """H.4.1 Wednesdays in the primary sample; daily series carried forward to that Wednesday."""
    cols = [c for c, _ in VARS]
    d = u[cols].ffill().loc[P0:P1]
    w = d[u.loc[P0:P1, "WSHOSHO"].notna()]
    if len(w) != 157 or w.isna().any().any():
        raise SystemExit(f"FATAL: weekly panel has {len(w)} rows and {int(w.isna().sum().sum())} gaps")
    return w


def exhibit05(w):
    c = w.corr()
    labels = [lab for _, lab in VARS]
    m = c.values
    if FIG is not None:
        fig, ax = plt.subplots(figsize=(11, 9.4))
        mask = np.triu(np.ones_like(m, dtype=bool), k=1)
        shown = np.where(mask, np.nan, m)
        im = ax.imshow(shown, cmap="RdBu_r", vmin=-1, vmax=1)
        for i in range(len(labels)):
            for j in range(i + 1):
                v = m[i, j]
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9.5,
                        color="white" if abs(v) > 0.6 else "black")
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=10)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=10)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title("Correlation Matrix: Macro Indicators and Stablecoin Supply\n"
                     "weekly observations as of each Wednesday, February 2023 to January 2026 (n = 157)",
                     fontsize=13, fontweight="bold", pad=14)
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.set_label("Pearson correlation (levels)", fontsize=10)
        fig.tight_layout()
        path = os.path.join(FIG, "exhibit05.png")
        fig.savefig(path, facecolor="white")
        plt.close(fig)
    supply = {lab: float(c.loc["total_supply", col]) for col, lab in VARS}
    print("Exhibit 5 (weekly, n = 157): correlation of total stablecoin supply with")
    for lab, v in supply.items():
        print(f"   {lab:<26} {v:+.3f}")
    R["exhibit05"] = {"n": int(len(w)), "first": str(w.index[0].date()), "last": str(w.index[-1].date()),
                      "supply_correlations": supply, "matrix": {a: {b: float(c.loc[a, b]) for b in c.columns}
                                                                 for a in c.index}}
    # Native-frequency figures the v47 text quoted, so the edit can say what changed and why.
    d = u_global.loc[P0:P1]
    native = {s: float(d[["total_supply", s]].dropna().corr().iloc[0, 1]) for s in ("WALCL", "WSHOMCB", "DFF", "SOFR")}
    print("   native-frequency, pairwise (the v47 text's basis): " +
          ", ".join(f"{k} {v:+.3f}" for k, v in native.items()))
    R["v47_text_basis_native_frequency"] = native


def table4(u):
    print("\nTable 4: regime correlations, weekly H.4.1 Wednesdays, January 2019 to January 2026")
    out = {}
    for ser in ("WSHOMCB", "WSHOSHO", "WALCL"):
        out[ser] = {}
        for name, a, b in REGIMES:
            s = u[["total_supply", ser]].loc[a:b].dropna()
            out[ser][name] = {"r": float(s.corr().iloc[0, 1]), "n": int(len(s))}
    if BASKET == "package":
        ok = all(round(out["WSHOMCB"][k]["r"], 3) == v for k, v in TABLE4_PUBLISHED.items())
        print(f"   CHECK 1: the published Table 4 reproduces to 3 decimals on WSHOMCB: {ok}")
        if not ok:
            raise SystemExit("FATAL: Table 4 does not reproduce on WSHOMCB; refusing to relabel")
    else:
        pins = TABLE4_PAPER_B if BASKET == "B" else TABLE4_NOTE_C
        miss = [f"{s} {k} {out[s][k]['r']:+.3f} (paper {v:+.3f})" for s, row in pins.items() for k, v in row.items()
                if round(out[s][k]["r"], 3) != v]
        ok = not miss
        what = ("the corrected-basket Table 4 the paper prints (Section IV.A.3) reproduces to 3 decimals on "
                "WSHOMCB, WSHOSHO and WALCL" if BASKET == "B" else
                "the Table 4 note's Coin Metrics pre-COVID row (-0.950, -0.446, +0.198) reproduces to 3 decimals")
        print(f"   CHECK 1: {what}: {ok}")
        if not ok:
            raise SystemExit(f"FATAL: {'; '.join(miss)}. Run this producer under "
                             f"a1_v50_run_corrected.py {BASKET} (beside this script) with --basket {BASKET}")
    print(f"   {'regime':<12} {'n':>4} {'MBS (WSHOMCB)':>15} {'SHO (WSHOSHO)':>15} {'total (WALCL)':>15}")
    for name, _, _ in REGIMES:
        print(f"   {name:<12} {out['WSHOMCB'][name]['n']:>4} {out['WSHOMCB'][name]['r']:>+15.3f} "
              f"{out['WSHOSHO'][name]['r']:>+15.3f} {out['WALCL'][name]['r']:>+15.3f}")
    pre = u.loc["2019-01-01":"2020-02-29"]
    lv = {s: (float(pre[s].dropna().iloc[0] / 1e6), float(pre[s].dropna().iloc[-1] / 1e6)) for s in ("WSHOMCB", "WSHOSHO", "WALCL")}
    wl = pre["WALCL"].dropna()
    print("   pre-COVID path ($ trillion, first and last H.4.1 week): " +
          ", ".join(f"{k} {a:.2f} to {b:.2f}" for k, (a, b) in lv.items()) +
          f"; WALCL low {wl.min()/1e6:.2f} on {wl.idxmin().date()}")
    R["table4"] = out
    R["table4_reproduces_published_on_WSHOMCB" if BASKET == "package" else "check1_table4_reproduces_paper"] = ok
    R["pre_covid_levels_tn"] = {k: list(v) for k, v in lv.items()}
    R["pre_covid_walcl_low"] = {"tn": float(wl.min() / 1e6), "date": str(wl.idxmin().date())}


def exhibit06(u):
    print("\nExhibit 6: rolling correlations on the series the published figure plots (WSHOMCB)")
    out = {}
    for ser in ("WSHOMCB", "WSHOSHO", "WALCL"):
        wk = u[["total_supply", ser]].resample("W-WED").last().dropna()
        r90 = wk.total_supply.rolling(90 // 7).corr(wk[ser])
        r180 = wk.total_supply.rolling(180 // 7).corr(wk[ser])
        full = float(wk.total_supply.corr(wk[ser]))
        before = float(r180.loc[P0:CUT - pd.Timedelta(days=1)].mean())
        before_2019 = float(r180.loc[:CUT - pd.Timedelta(days=1)].mean())
        after = float(r180.loc[CUT:].mean())
        out[ser] = {"full_sample_r": full, "r180_mean_before_cut_primary": before,
                    "r180_mean_before_cut_since_2019": before_2019, "r180_mean_after_cut": after}
        print(f"   {ser:<8} full-sample r {full:+.3f}; 180-day mean before the cut: since January 2019 "
              f"{before_2019:+.3f}, primary sample {before:+.3f}; after the cut {after:+.3f}")
        if ser == "WSHOMCB" and FIG is not None:
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.axvspan(CUT, wk.index[-1], color="#DFF5DF", alpha=0.6, label="Easing regime", lw=0)
            ax.plot(r90.index, r90, color=LIGHT, lw=1.2, ls="--", label="90-day window")
            ax.plot(r180.index, r180, color=NAVY, lw=2.2, label="180-day window")
            ax.axhline(full, color="gray", ls=":", lw=1.2, label=f"Full-sample r = {full:.2f}")
            ax.axhline(0, color="black", lw=0.7)
            ax.axvline(SVB, color=RED, ls="--", lw=1.1, alpha=0.8)
            ax.axvline(CUT, color=GREEN, ls="--", lw=1.1, alpha=0.8)
            ax.text(SVB, 1.13, "SVB", color=RED, ha="center", fontsize=10)
            ax.text(CUT, 1.13, "First rate cut", color=GREEN, ha="center", fontsize=10)
            ax.set_ylim(-1.1, 1.1)
            ax.set_ylabel("Pearson correlation")
            ax.set_title("Rolling-Window Correlations: Fed MBS Holdings (WSHOMCB) and Stablecoin Supply",
                         fontsize=13, fontweight="bold", pad=22)
            ax.legend(loc="upper right", fontsize=9.5, framealpha=0.9)
            fig.tight_layout()
            fig.savefig(os.path.join(FIG, "exhibit06.png"), facecolor="white")
            plt.close(fig)
    m = out["WSHOMCB"]
    if BASKET != "C":  # the v47 comparison holds on the package and B baskets (+0.29); under C the average is +0.30
        print("   v47 text: 'averaged -0.95 on the 180-day window after the September 2024 rate cut versus -0.29")
        print(f"   before it'. After reproduces at {m['r180_mean_after_cut']:+.2f}; no window before the cut gives -0.29,")
        print(f"   and the January 2019 to cut average is {m['r180_mean_before_cut_since_2019']:+.2f}, the same magnitude with")
        print("   the opposite sign.")
    R["exhibit06"] = out


def check2_paper_b():
    """--basket B: the Exhibit 5 and Exhibit 6 values the paper prints reproduce at their printed precision."""
    sup = R["exhibit05"]["matrix"]["total_supply"]
    e6 = R["exhibit06"]["WSHOMCB"]
    rows = [(f"Exhibit 5 {k}", sup[k], v) for k, v in EXHIBIT05_PAPER_B.items()]
    rows += [(f"Exhibit 6 WSHOMCB {k}", e6[k], v) for k, v in EXHIBIT06_PAPER_B.items()]
    miss = [f"{name} {got:+.2f} (paper {v:+.2f})" for name, got, v in rows if round(got, 2) != v]
    ok = not miss  # n = 157 is already enforced by weekly_panel
    print(f"\n   CHECK 2: the Exhibit 5 and Exhibit 6 values Section IV.A.2 and the two captions print reproduce at "
          f"two decimals (n = {R['exhibit05']['n']}): {ok}")
    print("   " + "; ".join(f"{name} {got:+.2f}" for name, got, _ in rows))
    if not ok:
        raise SystemExit(f"FATAL: {'; '.join(miss)}; the paper and this producer disagree")
    R["check2_paper_values_reproduce"] = ok


def check2_note_c():
    """--basket C: the note's 'changes the COVID QE and full-sample rows by at most 0.006' against basket B."""
    path = os.path.join(V50, "macro_correlations_B.json")
    if not os.path.exists(path):
        raise SystemExit(f"FATAL: {os.path.relpath(path, HERE)} is missing; run --basket B first")
    bj = json.load(open(path))
    if bj.get("basket") != "B" or bj.get("check1_table4_reproduces_paper") is not True \
            or bj.get("check2_paper_values_reproduce") is not True:
        raise SystemExit(f"FATAL: {os.path.relpath(path, HERE)} is not a passing --basket B run; run --basket B again")
    b = bj["table4"]
    ch = {f"{s} {k}": abs(R["table4"][s][k]["r"] - b[s][k]["r"]) for s in ("WSHOMCB", "WSHOSHO", "WALCL")
          for k in ("COVID QE", "Full sample")}
    worst = max(ch, key=ch.get)
    ok = ch[worst] <= NOTE_C_MAX_CHANGE  # the raw change, the strictest reading of "at most 0.006"
    print(f"\n   CHECK 2: the note's 'changes the COVID QE and full-sample rows by at most {NOTE_C_MAX_CHANGE}' "
          f"against {os.path.relpath(path, HERE)}: largest change {ch[worst]:.4f} ({worst}): {ok}")
    if not ok:
        raise SystemExit("FATAL: the Table 4 note's bound does not hold")
    R["check2_note_max_change_vs_B"] = {"largest": ch[worst], "at": worst, "changes": ch}


def main():
    global u_global, BASKET, FIG, OUT
    ap = argparse.ArgumentParser(description="A1 Exhibit 5, Exhibit 6 and Table 4 (see the module docstring)")
    ap.add_argument("--basket", choices=("package", "B", "C"), default="package")
    ap.add_argument("--fig-dir", help="write exhibit05.png and exhibit06.png here (default: no figures)")
    args = ap.parse_args()
    BASKET = args.basket
    FIG = os.path.abspath(args.fig_dir) if args.fig_dir else None
    if FIG is not None:
        os.makedirs(FIG, exist_ok=True)
    R.clear()  # each run starts empty, so a second main() in one process cannot inherit a first run's values
    OUT = os.path.join(HERE, "macro_correlations.json")
    if BASKET != "package":
        OUT = os.path.join(V50, f"macro_correlations_{BASKET}.json")
        R["basket"] = BASKET
    u = pd.read_csv(SRC, parse_dates=["date"]).set_index("date").sort_index()
    u_global = u
    print("=" * 100)
    print("A1: EXHIBIT 5, EXHIBIT 6 AND TABLE 4")
    print("=" * 100)
    if BASKET != "package":
        print(f"basket {BASKET}: {'the corrected basket of Section III.C' if BASKET == 'B' else 'the corrected basket with Coin Metrics USDT before June 2020 (the Table 4 note)'}; "
              f"matplotlib {matplotlib.__version__}, pandas {pd.__version__}, numpy {np.__version__}")
    w = weekly_panel(u)
    exhibit05(w)
    table4(u)
    exhibit06(u)
    if BASKET == "B":
        check2_paper_b()
    elif BASKET == "C":
        check2_note_c()
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2)
    if FIG is not None:
        print(f"\nwrote {os.path.relpath(OUT, HERE)}, " + ", ".join(
            os.path.relpath(os.path.join(FIG, f), PKG) for f in ("exhibit05.png", "exhibit06.png")))
    else:
        print(f"\nwrote {os.path.relpath(OUT, HERE)}; figures not written (pass --fig-dir to render Exhibits 5 and 6)")


if __name__ == "__main__":
    main()
