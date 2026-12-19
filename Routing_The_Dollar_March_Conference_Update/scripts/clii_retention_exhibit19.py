#!/usr/bin/env python3
"""CLII and stress-window flow retention: the computation of the paper's Exhibit 19, and the package's C4 figure.

Ported 2026-12-19 from the program's producer of the paper's Exhibit 19 (a1_v48_retention.py); only its paths
changed: it reads the package's own data and writes media/exhibit_clii_continuous.png and
data/processed/clii_retention.json. The text below is the producer's own.


WHY THIS EXISTS. Three surfaces disagreed. The text printed SVB r = -0.34 and BUSD r = -0.47 ("stronger
for BUSD"); the committed producer (regime_and_crypto_control/a1_busd_retention_and_pooling.py, run log
busd_pooling_run.txt) gives SVB -0.4193 and BUSD -0.3939 and says the paper's BUSD windows are in no
committed file; the Exhibit 19 image printed SVB -0.45 (p 0.267) and BUSD -0.23 (p 0.659), values whose
p-values imply about 8 and 6 points, an older and smaller data vintage than its caption's "n = 12
gateways per episode". This file makes the text, the image and the producer agree by generating all three
from the committed daily entity file.

CLII VECTOR. The paper prints one index (Table 2a; Table B2's dimension scores reproduce it exactly), and
the replication package calls those values authoritative (scripts/regen_clii_csv.py, "Authoritative
composites from v42 docx Table 2a"). The gateway registry file the earlier producer read carries different
Tier 3 values (Curve 3pool 0.12 and 1inch 0.12 where the paper prints 0.18; Aave V3 0.18 against 0.20).
This file uses the printed index throughout and reports the registry-file variant beside it, so the
sensitivity to that discrepancy is measured rather than asserted.

POSITIVE CONTROL. Before anything else, the retention series and the registry-file CLII must reproduce the
committed producer's SVB r = -0.4193 and BUSD r = -0.3939 to four decimals, and the recomputed SVB series
must match the committed svb_retention_v2.json on at least 11 of 12 entities within 2 percent.

WINDOWS. SVB: stress 2023-03-09 to 03-15 against 2023-02-09 to 03-08 (the committed file's windows).
BUSD: stress 2023-02-13 to 02-19 (the NYDFS announcement plus seven days, SVB's stress length) against
2023-02-01 to 02-12, every pre-announcement day the entity file holds. The windows behind the earlier
BUSD figure (r = -0.47) are in no committed file, so that figure cannot be reproduced and is not used.

INPUTS. <repo>/data/raw/dune_eth_daily_expanded_v2.csv, <repo>/data/processed/gateway_registry_expanded.csv,
<repo>/data/processed/svb_retention_v2.json (data/PROVENANCE.md at the repository root).

Run from scripts/: python clii_retention_exhibit19.py   (writes media/exhibit_clii_continuous.png and
data/processed/clii_retention.json)
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir))   # the package root
OUT = os.path.join(REPO, "data", "processed", "clii_retention.json")
NAVY, GOLD, GREY = "#1B2A4A", "#C9962E", "#8A8A8A"
plt.rcParams.update({"font.family": "DejaVu Serif", "savefig.dpi": 300, "axes.spines.top": False,
                     "axes.spines.right": False})

# Table 2a / Table B2 composites as printed (Table B2 dimension scores reproduce each to two decimals).
CLII_PRINTED = {"Circle": 0.92, "Paxos": 0.88, "PayPal": 0.88, "Coinbase": 0.85, "Gemini": 0.82, "BitGo": 0.80,
                "Robinhood": 0.75, "Kraken": 0.58, "Tether": 0.45, "OKX": 0.40, "Bybit": 0.40, "Binance": 0.38,
                "Aave V3": 0.20, "Curve 3pool": 0.18, "1inch": 0.18, "Compound V3": 0.18, "Uniswap V3": 0.15,
                "Uniswap Universal Router": 0.15, "Tornado Cash": 0.02}
SVB_W = (("2023-03-09", "2023-03-15"), ("2023-02-09", "2023-03-08"))
SVB_CLEAN_W = (("2023-03-09", "2023-03-15"), ("2023-02-20", "2023-03-08"))
BUSD_W = (("2023-02-13", "2023-02-19"), ("2023-02-01", "2023-02-12"))
R = {}


def load():
    d = pd.read_csv(os.path.join(REPO, "data", "raw", "dune_eth_daily_expanded_v2.csv"))
    d["day"] = pd.to_datetime(d.day.str.replace(" UTC", "", regex=False), utc=True).dt.tz_localize(None)
    daily = d.groupby(["entity", "day"], as_index=False).volume_usd.sum()
    reg = pd.read_csv(os.path.join(REPO, "data", "processed", "gateway_registry_expanded.csv"))
    svb = json.load(open(os.path.join(REPO, "data", "processed", "svb_retention_v2.json")))
    return d, daily, reg.groupby("entity").clii.first().to_dict(), svb["retention_by_entity"]


def retention(daily, w):
    (s0, s1), (n0, n1) = w
    out = {}
    for ent, g in daily.groupby("entity"):
        g = g.set_index("day").volume_usd
        sv, nv = g.loc[s0:s1], g.loc[n0:n1]
        if len(nv) and nv.mean() > 0:
            out[ent] = float(sv.mean() / nv.mean())
    return out


def frame(ret, clii, keep):
    df = pd.DataFrame([(e, ret[e], clii[e]) for e in keep if e in ret], columns=["entity", "retention", "clii"])
    return df


def corr_block(df):
    pr = stats.pearsonr(df.clii, df.retention)
    sr = stats.spearmanr(df.clii, df.retention)
    lr = stats.pearsonr(df.clii, np.log(df.retention))
    return {"n": int(len(df)), "pearson": float(pr[0]), "pearson_p": float(pr[1]), "spearman": float(sr[0]),
            "spearman_p": float(sr[1]), "pearson_log": float(lr[0]), "pearson_log_p": float(lr[1])}


def pooled(svb_df, busd_df):
    pool = pd.concat([svb_df.assign(ep=0), busd_df.assign(ep=1)], ignore_index=True)
    X = sm.add_constant(pool[["clii", "ep"]])
    m = sm.OLS(np.log(pool.retention), X).fit(cov_type="HC3")
    return {"n": int(m.nobs), "coef": float(m.params["clii"]), "t": float(m.tvalues["clii"]),
            "p": float(m.pvalues["clii"]), "r2": float(m.rsquared)}


def groups(df, k):
    """Entities ordered by CLII (ties broken by retention ascending, the conservative order), cut into k groups."""
    s = df.sort_values(["clii", "retention"], ascending=[True, True]).reset_index(drop=True)
    labels = np.repeat(np.arange(k), int(np.ceil(len(s) / k)))[:len(s)]
    return [float(s.retention[labels == i].mean()) for i in range(k)], \
           [[f"{e} {c:.2f}" for e, c in zip(s.entity[labels == i], s.clii[labels == i])] for i in range(k)]


def main():
    d, daily, clii_reg, target = load()
    keep = list(target)
    print("=" * 100)
    print("A1 v48 ITEM 3: CLII AND STRESS-WINDOW RETENTION (text, Exhibit 19 and producer from one file)")
    print("=" * 100)

    svb = retention(daily, SVB_W)
    matched = sum(abs(svb[e] - target[e]["retention"]) / target[e]["retention"] < 0.02 for e in keep if e in svb)
    c_svb = corr_block(frame(svb, clii_reg, keep))
    c_busd = corr_block(frame(retention(daily, BUSD_W), clii_reg, keep))
    ok = matched >= 11 and round(c_svb["pearson"], 4) == -0.4193 and round(c_busd["pearson"], 4) == -0.3939
    print(f"POSITIVE CONTROL (registry-file CLII): SVB matches committed series on {matched}/12 within 2 percent; "
          f"SVB r {c_svb['pearson']:+.4f} (committed -0.4193), BUSD r {c_busd['pearson']:+.4f} (committed -0.3939): "
          f"{'PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit("FATAL: positive control failed; no figure or statistic is reported")
    R["positive_control"] = {"svb_matched_of_12": int(matched), "svb_r": c_svb["pearson"], "busd_r": c_busd["pearson"]}

    busd = retention(daily, BUSD_W)
    svb_clean = retention(daily, SVB_CLEAN_W)
    diffs = {e: (CLII_PRINTED[e], clii_reg.get(e)) for e in keep if abs(CLII_PRINTED[e] - clii_reg.get(e, -1)) > 1e-9}
    print(f"\nCLII vectors differ for these SVB-set entities (printed, registry file): {diffs}")
    R["clii_differences_in_set"] = diffs

    for name, clii in (("printed", CLII_PRINTED), ("registry_file", clii_reg)):
        sd, bd, cd = frame(svb, clii, keep), frame(busd, clii, keep), frame(svb_clean, clii, keep)
        res = {"svb": corr_block(sd), "svb_drop_circle": corr_block(sd[sd.entity != "Circle"]),
               "svb_clean_baseline": corr_block(cd), "busd": corr_block(bd), "pooled_log_fe": pooled(sd, bd),
               "pooled_raw": corr_block(pd.concat([sd, bd]))}
        q, qmem = groups(sd, 4)
        t, tmem = groups(sd, 3)
        res.update(svb_quartile_means=q, svb_quartile_members=qmem, svb_tercile_means=t, svb_tercile_members=tmem)
        signs = [res[k][s] for k in ("svb", "busd", "svb_clean_baseline") for s in ("pearson", "spearman", "pearson_log")]
        res["all_episode_estimates_negative"] = bool(all(x < 0 for x in signs))
        R[name] = res
        print(f"\n[{name} CLII]")
        for k in ("svb", "svb_drop_circle", "svb_clean_baseline", "busd", "pooled_raw"):
            c = res[k]
            print(f"   {k:<20} n={c['n']:>2}  pearson {c['pearson']:+.4f} (p {c['pearson_p']:.3f})  spearman "
                  f"{c['spearman']:+.4f} (p {c['spearman_p']:.3f})  pearson(log) {c['pearson_log']:+.4f} (p {c['pearson_log_p']:.3f})")
        p = res["pooled_log_fe"]
        print(f"   pooled log retention on CLII, episode FE, HC3: coef {p['coef']:+.3f}, t {p['t']:+.2f}, p {p['p']:.3f}, n {p['n']}")
        print(f"   SVB quartile means (low to high CLII): " + ", ".join(f"{x:.2f}x" for x in q) + f"  {qmem}")
        print(f"   SVB tercile means: " + ", ".join(f"{x:.2f}x" for x in t))
        print(f"   all nine episode estimates negative: {res['all_episode_estimates_negative']}")

    # CLII versus gateway volume (the falsification panel): every registry entity with positive volume.
    vol = d.groupby("entity").volume_usd.sum()
    vol = vol[vol > 0]
    fz = pd.DataFrame({"clii": [CLII_PRINTED[e] for e in vol.index], "log10_B": np.log10(vol.values / 1e9)}, index=vol.index)
    fr = stats.pearsonr(fz.clii, fz.log10_B)
    fr_reg = stats.pearsonr([clii_reg[e] for e in vol.index], fz.log10_B)
    print(f"\nCLII versus log10 full-sample volume, {len(fz)} entities: r {fr[0]:+.3f} (p {fr[1]:.2f}); "
          f"registry-file CLII r {fr_reg[0]:+.3f} (p {fr_reg[1]:.2f}). Earlier text: r = -0.12, p = 0.65.")
    R["volume_falsification"] = {"n": int(len(fz)), "r": float(fr[0]), "p": float(fr[1]),
                                 "r_registry_file": float(fr_reg[0]), "p_registry_file": float(fr_reg[1])}

    # Exhibit 19, on the printed index.
    P = R["printed"]
    sd, bd = frame(svb, CLII_PRINTED, keep), frame(busd, CLII_PRINTED, keep)
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.6), gridspec_kw={"width_ratios": [1.15, 1.0, 0.95]})
    ax = axs[0]
    for df, col, mk, lab, key in ((sd, NAVY, "o", "SVB, March 2023", "svb"), (bd, GOLD, "^", "BUSD, February 2023", "busd")):
        ax.scatter(df.clii, df.retention, color=col, marker=mk, s=55, zorder=3,
                   label=f"{lab} (n = {len(df)}; r = {P[key]['pearson']:+.2f}, log r = {P[key]['pearson_log']:+.2f})")
        b1, b0 = np.polyfit(df.clii, np.log(df.retention), 1)
        xs = np.linspace(0, 1, 50)
        ax.plot(xs, np.exp(b0 + b1 * xs), color=col, ls="--", lw=1.2)
    ax.set_yscale("log")
    ax.axhline(1, color=GREY, lw=0.8)
    ax.set_xlim(-0.02, 1.0)
    ax.set_xlabel("CLII score")
    ax.set_ylabel("Retention ratio, stress / baseline (log scale)")
    ax.set_title("A. CLII versus stress-window retention", fontweight="bold", fontsize=11)
    ax.legend(fontsize=8, loc="upper right", framealpha=0.9)
    pl = P["pooled_log_fe"]
    ax.text(0.02, 0.03, f"Pooled, log retention on CLII with episode effects:\ncoefficient {pl['coef']:+.2f}, "
            f"t = {pl['t']:+.2f}, p = {pl['p']:.3f}, n = {pl['n']}", transform=ax.transAxes, fontsize=8,
            bbox=dict(boxstyle="round", fc="white", ec=GREY))
    ax = axs[1]
    ax.scatter(fz.clii, fz.log10_B, color=NAVY, s=45, zorder=3)
    b1, b0 = np.polyfit(fz.clii, fz.log10_B, 1)
    ax.plot([0, 1], [b0, b0 + b1], color="#C0392B", ls="--", lw=1.2)
    ax.set_xlabel("CLII score")
    ax.set_ylabel("log10 full-sample volume ($ billion)")
    ax.set_title("B. CLII versus gateway volume (falsification)", fontweight="bold", fontsize=11)
    ax.text(0.97, 0.97, f"r = {fr[0]:+.2f}, p = {fr[1]:.2f}, n = {len(fz)}\nCLII does not predict volume",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, bbox=dict(boxstyle="round", fc="white", ec=GREY))
    ax = axs[2]
    q, t = P["svb_quartile_means"], P["svb_tercile_means"]
    xs = list(range(3)) + [x + 4 for x in range(4)]
    ax.bar(xs[:3], t, color=NAVY, width=0.75)
    ax.bar(xs[3:], q, color="#3A5F8F", width=0.75)
    for x, v in zip(xs, t + q):
        ax.text(x, v + 0.12, f"{v:.2f}x", ha="center", fontsize=8.5)
    ax.set_xticks(xs)
    ax.set_xticklabels(["Low", "Mid", "High", "Q1 (low)", "Q2", "Q3", "Q4 (high)"], rotation=30, ha="right", fontsize=9)
    ax.set_ylabel("Mean SVB retention ratio")
    ax.set_title("C. SVB retention by CLII group", fontweight="bold", fontsize=11)
    ax.text(1, max(t + q) * 1.08, "Terciles", ha="center", fontsize=9, color=NAVY, fontweight="bold")
    ax.text(5.5, max(t + q) * 1.08, "Quartiles", ha="center", fontsize=9, color="#3A5F8F", fontweight="bold")
    ax.set_ylim(0, max(t + q) * 1.18)
    fig.tight_layout()
    fig.savefig(os.path.join(REPO, "media", "exhibit_clii_continuous.png"), facecolor="white")
    plt.close(fig)

    with open(OUT, "w") as f:
        json.dump(R, f, indent=2)
    print(f"\nwrote {os.path.relpath(OUT, REPO)} and media/exhibit_clii_continuous.png")


if __name__ == "__main__":
    main()
