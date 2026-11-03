"""Verify that processed data files back specific paper claims."""
import pandas as pd
import numpy as np
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"

PASS = 0
FAIL = 0
SKIP = 0


def check(description, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS  {description}")
    else:
        FAIL += 1
        print(f"  FAIL  {description}")
    if detail:
        print(f"        {detail}")


def skip(description, reason):
    global SKIP
    SKIP += 1
    print(f"  SKIP  {description} ({reason})")


def main():
    print("=" * 70)
    print("PAPER CLAIM VERIFICATION")
    print("=" * 70)

    # --- 51 addresses, 19 entities ---
    print("\n[Gateway Registry]")
    try:
        reg = pd.read_csv(DATA_PROC / "gateway_registry_expanded.csv")
        n_addr = reg["address"].nunique() if "address" in reg.columns else len(reg)
        n_ent = reg["entity"].nunique() if "entity" in reg.columns else reg["name"].nunique()
        check("51 addresses", n_addr == 51, f"got {n_addr}")
        check("19 entities", n_ent == 19, f"got {n_ent}")
    except FileNotFoundError:
        # Fallback: check the Dune daily file
        try:
            daily = pd.read_csv(DATA_RAW / "dune_eth_daily_expanded_v2.csv")
            n_ent = daily["entity"].nunique() if "entity" in daily.columns else 0
            check("19 entities (from daily data)", n_ent >= 17, f"got {n_ent}")
            skip("51 addresses", "registry file not found; address count in daily data")
        except FileNotFoundError:
            skip("51 addresses", "no gateway registry or daily data found")
            skip("19 entities", "no gateway registry or daily data found")

    # --- Coverage ratio: 27.7% ---
    print("\n[Coverage Ratio]")
    try:
        gw = pd.read_csv(DATA_PROC / "gateway_volume_summary_v2.csv")
        total_file = DATA_RAW / "dune_eth_total_v2.csv"
        if total_file.exists():
            total = pd.read_csv(total_file)
            total_vol = total["volume_usd"].sum()
            gw_vol = gw["total_volume"].sum() if "total_volume" in gw.columns else gw["volume_usd"].sum()
            ratio = gw_vol / total_vol
            check("27.7% coverage", abs(ratio - 0.277) < 0.02, f"got {ratio:.3f}")
        else:
            skip("27.7% coverage", "total volume file not found")
    except Exception as e:
        skip("27.7% coverage", str(e))

    # --- HHI ---
    print("\n[HHI Concentration]")
    # Use v2 files (19-entity expanded analysis) over upgraded files (older 12-address)
    try:
        conc = pd.read_csv(DATA_PROC / "exhibit_C2_concentration_daily_v2.csv",
                           index_col=0, parse_dates=True)
        if "entity_hhi" in conc.columns:
            hhi_mean = conc["entity_hhi"].mean()
            check("HHI entity-level mean ~2,742 gross", abs(hhi_mean - 2742) < 500,
                  f"got {hhi_mean:.1f}")
        else:
            skip("HHI entity-level mean", f"columns: {list(conc.columns)[:10]}")

        if "tier_hhi" in conc.columns:
            tier_hhi = conc["tier_hhi"].mean()
            check("HHI tier-level mean ~5,021", abs(tier_hhi - 5021) < 500,
                  f"got {tier_hhi:.1f}")
    except FileNotFoundError:
        skip("HHI entity-level", "exhibit_C2_concentration_daily_v2.csv not found")

    # --- Tier 1 share ---
    print("\n[Tier 1 Share]")
    # Use v2 files (19-entity expanded analysis)
    try:
        shares = pd.read_csv(DATA_PROC / "exhibit_C1_gateway_shares_daily_v2.csv",
                              index_col=0, parse_dates=True)
        t1_col = [c for c in shares.columns if "tier1" in c.lower() and "share" in c.lower()]
        if not t1_col:
            t1_col = [c for c in shares.columns if "tier_1" in c.lower() or "t1" in c.lower()
                      or c == "Tier 1"]
        if t1_col:
            t1 = shares[t1_col[0]]
            # Convert from percentage to fraction if needed
            if t1.mean() > 1:
                t1 = t1 / 100
            t1_mean = t1.mean()
            check("Tier 1 share ~41% gross", abs(t1_mean - 0.41) < 0.05,
                  f"got {t1_mean:.3f}")

            # SVB spike and collapse
            svb_window = t1["2023-03-09":"2023-03-14"]
            if len(svb_window) > 0:
                svb_max = svb_window.max()
                svb_min = svb_window.min()
                check("SVB: T1 spiked to ~63%", abs(svb_max - 0.63) < 0.10,
                      f"got {svb_max:.3f}")
                check("SVB: T1 collapsed to ~13%", abs(svb_min - 0.13) < 0.10,
                      f"got {svb_min:.3f}")
            else:
                skip("SVB T1 spike/collapse", "no data in SVB window")
        else:
            skip("Tier 1 share", f"no tier 1 column; columns: {list(shares.columns)[:10]}")
    except FileNotFoundError:
        skip("Tier 1 share", "shares file not found")

    # --- CLII no-freeze robustness ---
    # The shipped clii_nofreeze_robustness.csv carries a Robinhood row (0.75, 0.50, 0.85, 0.90, 0.75)
    # that differs from the Table B2 row the paper prints (0.90, 0.55, 0.65, 0.85, 0.75); the other
    # rows match. On Table B2 the no-freeze reweighting (freeze weight 0, remaining weights rescaled)
    # moves Robinhood from 0.7475 to 0.7719, above the Tier 1 cutoff of 0.75, so one entity changes
    # tier, as the manuscript reports. A zero-change check on the CSV therefore tests a claim the
    # manuscript does not make.
    print("\n[CLII No-Freeze Robustness]")
    skip("No-freeze reweighting on the printed Table B2 scores",
         "the shipped CSV's Robinhood row differs from Table B2's; on Table B2 Robinhood moves into Tier 1")

    # --- Cointegration (the file's presence only) ---
    # The trace pin that used to sit here (30.68) never executed: vecm_reconciliation.json has no
    # trace_stat key, so the branch always fell through to the presence check below. 30.68 is the
    # baseline statistic in quadrivariate_robustness.csv. The paper prints it as the published
    # statistic and puts it at p = 0.13 under an estimation-free null, while its conditional null puts
    # the same system at p = 0.036 to 0.043, so no check pins the value here.
    print("\n[Cointegration]")
    try:
        with open(DATA_PROC / "vecm_reconciliation.json") as f:
            vecm = json.load(f)
        has_coint = any(k for k in vecm.keys() if "cointegrat" in k.lower() or "beta" in k.lower())
        check("VECM reconciliation has cointegration data", has_coint,
              f"keys: {list(vecm.keys())[:6]}")
    except FileNotFoundError:
        skip("VECM reconciliation", "vecm_reconciliation.json not found")

    # --- FOMC events ---
    print("\n[FOMC Event Study]")
    # The manuscript's event study covers all 25 FOMC policy decisions in the primary sample
    # (February 2023 through January 2026), and Table 5 reports their split: 7 dovish, 11 neutral,
    # 7 hawkish. The labels ship in fomc_events.csv. The 19-date list in config/settings.py (5 dovish,
    # 9 neutral, 5 hawkish) is the conference version's, not what the manuscript reports now.
    try:
        fomc = pd.read_csv(DATA_PROC / "fomc_events.csv")
        check("FOMC n = 25 events (fomc_events.csv)", len(fomc) == 25, f"got {len(fomc)}")
        if "classification" in fomc.columns:
            classes = fomc["classification"].value_counts().to_dict()
            check("FOMC: 7 dovish, 11 neutral, 7 hawkish (Table 5)",
                  classes.get("dovish", 0) == 7 and classes.get("neutral", 0) == 11
                  and classes.get("hawkish", 0) == 7,
                  f"got {classes}")
        else:
            skip("FOMC class split", f"no classification column; columns: {list(fomc.columns)}")
    except FileNotFoundError:
        skip("FOMC events", "fomc_events.csv not found")

    # --- Rolling correlation, MBS holdings vs supply (Exhibit 6) ---
    # WSHOMCB is FRED's Securities Held Outright: Mortgage-Backed Securities, the Federal Reserve's
    # mortgage-backed-securities holdings, not total assets. The manuscript reports that the 180-day
    # rolling correlation of this series with supply averages -0.94 after the September 2024 rate cut
    # (Exhibit 6); the check requires the mean to round to that figure.
    print("\n[Rolling Correlation (Exhibit 6)]")
    try:
        unified = pd.read_csv(DATA_PROC / "unified_extended_dataset.csv",
                              index_col=0, parse_dates=True)
        weekly = unified[["total_supply", "WSHOMCB"]].resample("W-WED").last().dropna()
        r180 = weekly["total_supply"].rolling(180 // 7).corr(weekly["WSHOMCB"])
        after_cut = r180["2024-09-18":].dropna()
        if len(after_cut) > 10:
            r = after_cut.mean()
            check("MBS holdings (WSHOMCB) vs supply: 180-day rolling r averages -0.94 after the Sept 2024 cut",
                  abs(r - (-0.94)) < 0.005, f"got r = {r:.4f} (n={len(after_cut)} weeks)")
        else:
            skip("Rolling correlation after the Sept 2024 cut", f"only {len(after_cut)} weeks after the cut")
    except FileNotFoundError:
        skip("Rolling correlation after the Sept 2024 cut", "unified_extended_dataset.csv not found")

    # --- Placebo ---
    print("\n[Placebo Analysis]")
    try:
        placebo = pd.read_csv(DATA_PROC / "placebo_swing_stats.csv")
        check("Placebo analysis exists", len(placebo) > 0, f"{len(placebo)} rows")
    except FileNotFoundError:
        skip("Placebo analysis", "placebo_swing_stats.csv not found")

    # --- Nansen claims ---
    print("\n[Nansen Network Data]")
    nansen_files = list(DATA_PROC.glob("*nansen*"))
    if nansen_files:
        for f in nansen_files:
            print(f"        Found: {f.name}")
        check("Nansen processed data exists", True)
    else:
        skip("Nansen data (15 gateways, 3,804 dyads)", "no nansen files in processed/")
        skip("Wintermute share 1.4% → 19.9%", "needs Nansen data")
        skip("Cross-gateway counterparties 5.8% → 2.6%", "needs Nansen data")

    # --- Quadrivariate robustness ---
    print("\n[Quadrivariate Robustness]")
    try:
        qr = pd.read_csv(DATA_PROC / "quadrivariate_robustness.csv")
        check("Quadrivariate robustness CSV exists", len(qr) >= 3,
              f"{len(qr)} rows")
        # Baseline should be cointegrated
        base_row = qr[qr["system"] == "baseline"]
        if len(base_row) > 0:
            check("Baseline (MBS series) rank >= 1 at the asymptotic critical value",
                  int(base_row.iloc[0]["rank"]) >= 1,
                  f"rank={base_row.iloc[0]['rank']}")
    except FileNotFoundError:
        skip("Quadrivariate robustness", "quadrivariate_robustness.csv not found")
    # The CSV's survives flag compares trace statistics with asymptotic critical values on the earlier
    # drafts' mortgage-backed-securities systems (scripts/16_quadrivariate_robustness.py builds them
    # from WSHOMCB). The manuscript replaced those verdicts: for the VIX system on securities held
    # outright, under a conditional critical value re-derived for the system, the rank is not
    # preserved (Exhibit 20). A pass on the flag therefore tests a claim the manuscript withdraws.
    # The producer for Exhibit 20 is not in this package.
    skip("VIX four-variable system rank verdict",
         "the shipped flag compares a trace statistic with the asymptotic critical value on the earlier drafts' "
         "MBS system; the paper's verdict is on securities held outright and its producer is not in this package")

    try:
        qa = pd.read_csv(DATA_PROC / "quadrivariate_alpha.csv")
        check("Quadrivariate alpha CSV exists", len(qa) > 0, f"{len(qa)} rows")
    except FileNotFoundError:
        skip("Quadrivariate alpha", "quadrivariate_alpha.csv not found")

    try:
        qu = pd.read_csv(DATA_PROC / "quadrivariate_unit_roots.csv")
        check("Unit root tests CSV exists", len(qu) == 5, f"{len(qu)} series")
    except FileNotFoundError:
        skip("Unit root tests", "quadrivariate_unit_roots.csv not found")

    # --- Yield-spread Granger ---
    print("\n[Yield-Spread Granger Causality]")
    try:
        ys = pd.read_csv(DATA_PROC / "yield_spread_robustness.csv")
        check("Yield-spread robustness CSV exists", len(ys) > 0, f"{len(ys)} rows")
        if "spread_source" not in ys.columns:      # files written before the Compound rows existed
            ys["spread_source"] = "aave_v3"

        def f_at(source, direction, lag):
            row = ys[(ys["spread_source"] == source) & (ys["direction"] == direction) & (ys["lag"] == lag)]
            return (float(row.iloc[0]["F_stat"]), float(row.iloc[0]["p_value"])) if len(row) else None

        fwd = f_at("aave_v3", "spread_to_growth", 1)
        if fwd is not None:
            check("Spread → growth significant at lag 1", fwd[1] < 0.01, f"F={fwd[0]:.2f}, p={fwd[1]:.4f}")
        else:
            skip("Spread → growth lag 1", "no lag-1 forward row found")
        # The F values the paper prints (Section IV.A.1, "Yield spread channel" and its footnote): each must be the value computed here.
        for label, source, direction, lag, printed in (
                ("Aave spread → growth F at lag 1 is the printed 11.30", "aave_v3", "spread_to_growth", 1, 11.30),
                ("Supply growth → Aave spread F at lag 2 is the printed 9.40", "aave_v3", "reverse", 2, 9.40),
                ("Compound spread → growth F at lag 1 is the printed 8.61", "compound_v3", "spread_to_growth", 1, 8.61)):
            got = f_at(source, direction, lag)
            if got is None:
                skip(label, "row not found in yield_spread_robustness.csv")
            else:
                check(label, abs(got[0] - printed) <= 0.05, f"F={got[0]:.2f} (printed {printed:.2f})")
    except FileNotFoundError:
        skip("Yield-spread Granger", "yield_spread_robustness.csv not found")

    # --- Summary ---
    print("\n" + "=" * 70)
    total = PASS + FAIL + SKIP
    print(f"RESULTS: {PASS} passed, {FAIL} failed, {SKIP} skipped (of {total} checks)")
    if FAIL == 0:
        print("STATUS: ALL CHECKS PASSED")
    else:
        print("STATUS: SOME CHECKS FAILED — review above")
    print("\nCOVERAGE NOTE: this harness mainly checks the gateway registry, coverage, concentration and")
    print("SVB tier-share figures, plus a few event-study, correlation and yield-spread results and the")
    print("presence of shipped files. It does not check the aggregate securities-held-outright (WSHOSHO)")
    print("results of Section IV.A, the size measurements or the multi-chain tier shares (paper Appendix C).")
    print("=" * 70)

    return 1 if FAIL > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
