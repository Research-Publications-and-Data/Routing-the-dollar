#!/usr/bin/env python3
"""A1 multi-chain tier shares on the refreshed (May 22, 2026) Tron and Solana gateway registries, for the figures
Sections IV.C and V and Appendix G print.

THE TIER 3 FINDING THESE CHECKS RE-DERIVE. The Tron Tier 3 volumes (SunSwap 27 billion, JustLend 09 billion) are
not measurements: in the package they carry data_source = artemis_attributed and n_transfers = 0, and every monthly
value equals 3.75 and 1.25 percent of Artemis-measured total Tron stablecoin transfer volume (scripts/
22e_tier3_defi_attribution.py assumes a 5 percent DeFi share of all Tron volume and splits it 75/25). Check A proves
the attribution from the data itself rather than from reading that script. The paper says so (Table 2a note).

CHECKS, in order; each positive control must pass before the figures that depend on it print.
  A  synthetic-attribution test for Tron and Solana Tier 3 (ratio to the Artemis aggregate).
  B  positive control: the ORIGINAL Tron registry reproduces Table G1 (,434B total, 58.3 / 41.7).
  C  positive control: the ORIGINAL Solana registry reproduces the 11 percent Tier 1 share.
  D  refreshed Tron and Solana shares; Ethereum Tier 3 total; entity-level HHI, Ethereum-only and pooled across the
     three chains on measured volumes (synthetic Tier 3 excluded).

INPUTS
  data/dune_2026-05-22_panel_bc/05_*.json, 06_*.json   beside this script: Dune queries 7561298 (Solana CEX gateway
                                                       volume) and 7561304 (top-20 USDT-Tron wallets), May 22, 2026
  ../data/raw/dune_tron_gateway.csv, dune_solana_gateway.csv, artemis_tron_categories.csv,
    artemis_sol_categories.csv, dune_eth_daily_expanded_v2.csv        the package's own files
The Circle Solana volume is the paper's documented balance-weighted proxy (4.8 billion, Appendix G); no query
measured it, and it is reported with and without.

Run: python3 a1_v48_multichain_shares.py     (writes multichain_shares.json beside this file)
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir))  # the package root
PKG = os.path.join(REPO, "data", "raw")  # the package's own Tron, Solana and Artemis files
DUNE = os.path.join(HERE, "data", "dune_2026-05-22_panel_bc")
OUT = os.path.join(HERE, "multichain_shares.json")
CIRCLE_SOLANA_PROXY_B = 24.8          # Appendix G: balance-weighted proxy, not a measurement
R = {}


def fail(msg):
    raise SystemExit("FATAL: " + msg)


def month_index(s):
    return pd.to_datetime(s.astype(str).str[:10])


def check_synthetic():
    print("A. Is each Tier 3 volume a measurement or an allocation of an aggregate?")
    out = {}
    tron = pd.read_csv(os.path.join(PKG, "dune_tron_gateway.csv"))
    art_t = pd.read_csv(os.path.join(PKG, "artemis_tron_categories.csv"), index_col=0, parse_dates=True)["tron"]
    sol = pd.read_csv(os.path.join(PKG, "dune_solana_gateway.csv"))
    art_s = pd.read_csv(os.path.join(PKG, "artemis_sol_categories.csv"), index_col=0, parse_dates=True)
    cases = [("Tron", tron, art_t, {"SunSwap": 0.0375, "JustLend": 0.0125})]
    if "defi_sol" in art_s.columns:
        cases.append(("Solana", sol, art_s["defi_sol"], {"Jupiter": 0.60, "Raydium": 0.25, "Orca": 0.15}))
    for chain, df, agg, shares in cases:
        for ent, share in shares.items():
            g = df[df.entity == ent].copy()
            g.index = month_index(g.month)
            ratio = (g.volume_usd / agg.reindex(g.index)).dropna()
            dev = float((ratio - share).abs().max())
            srcs = sorted(g.data_source.fillna("(blank)").unique())
            ntx = int(g.n_transfers.sum())
            synthetic = dev < 1e-9 and ntx == 0
            out[f"{chain}|{ent}"] = {"months": int(len(ratio)), "share_of_aggregate": share,
                                     "max_abs_deviation": dev, "n_transfers": ntx, "data_source": srcs,
                                     "total_B": float(g.volume_usd.sum() / 1e9), "synthetic": synthetic}
            print(f"   {chain:<7}{ent:<9} total ${g.volume_usd.sum()/1e9:8.1f}B  = {share:.4f} x Artemis aggregate in "
                  f"{len(ratio)} of {len(ratio)} months (max dev {dev:.1e}); n_transfers {ntx}; source {srcs}"
                  f"  -> {'ALLOCATION, NOT A MEASUREMENT' if synthetic else 'not shown to be synthetic'}")
    for ent in ("Binance", "Tether"):
        g = tron[tron.entity == ent]
        print(f"   Tron   {ent:<9} total ${g.volume_usd.sum()/1e9:8.1f}B  n_transfers {int(g.n_transfers.sum()):,}  "
              f"source {sorted(g.data_source.fillna('(blank)').unique())}  -> measured transfer volume")
    R["A_synthetic_check"] = out
    if not (out["Tron|SunSwap"]["synthetic"] and out["Tron|JustLend"]["synthetic"]):
        fail("the Tron Tier 3 attribution test did not reproduce; refusing to reclassify")
    print(f"   Artemis total Tron stablecoin transfer volume, Feb 2023 to Jan 2026: ${art_t.sum()/1e9:,.1f}B; "
          f"5 percent of it is ${art_t.sum()*0.05/1e9:,.1f}B (= SunSwap + JustLend).")
    R["A_artemis_tron_total_B"] = float(art_t.sum() / 1e9)
    return tron


def tron_shares(tron):
    print("\nB. Tron, ORIGINAL 10-address registry (positive control against Table G1)")
    v = tron.groupby("entity").volume_usd.sum() / 1e9
    t2 = float(v.get("Binance", 0) + v.get("Tether", 0) + v.get("Bybit", 0))
    t3 = float(v.get("SunSwap", 0) + v.get("JustLend", 0))
    tot = t2 + t3
    print(f"   Tier 2 ${t2:,.1f}B ({t2/tot:.1%})  Tier 3 ${t3:,.1f}B ({t3/tot:.1%})  total ${tot:,.1f}B")
    ok = round(tot) == 1434 and round(100 * t3 / tot, 1) == 58.3 and round(100 * t2 / tot, 1) == 41.7
    print(f"   reproduces Table G1 ($1,434B; 58.3 / 41.7): {ok}")
    if not ok:
        fail("original Tron registry does not reproduce Table G1")
    R["B_tron_original"] = {"tier2_B": t2, "tier3_B_synthetic": t3, "total_B": tot,
                            "tier3_share": t3 / tot, "tier2_share": t2 / tot, "reproduces_table_g1": ok}

    print("\n   Tron, REFRESHED 16-address registry (Dune 7561304, May 22, 2026; Table 2a Panel C)")
    q = json.load(open(os.path.join(DUNE, "06_tron_top20_volume_2023-02_to_2026-01.json")))
    w = {r["wallet"][:6]: r["gross_volume_usd_b"] for r in q["rows"]}
    ref = {"Binance": w["TDqSqu"] + w["TWd4Wr"], "Bybit": w["TU4vEr"], "OKX": w["TLaGjw"], "Gate": w["TBA6Cy"],
           "Tether": float(v["Tether"]), "Kraken": 0.0, "HTX": 0.0}
    if abs(w["TWd4Wr"] - float(v["Binance"])) > 0.01:
        fail("the refreshed TWd4Wr volume does not equal the original Binance figure it should")
    t2r = sum(ref.values())
    meas_t1 = 0.0
    with_synth = t2r + t3
    print("   " + ", ".join(f"{k} ${x:,.1f}B" for k, x in ref.items()))
    print(f"   measured gateway volume ${t2r:,.1f}B: Tier 1 {meas_t1:.0%}, Tier 2 {1:.0%}; Tier 3 not measured")
    print(f"   if the synthetic Tier 3 ${t3:,.1f}B were counted: Tier 2 {t2r/with_synth:.1%}, Tier 3 {t3/with_synth:.1%} "
          f"of ${with_synth:,.1f}B")
    print(f"   Tether row = original 2-address aggregate; TKHuVq alone in the refresh is ${w['TKHuVq']:,.1f}B "
          f"(Tier 3 share with that row instead: {t3/(t2r - ref['Tether'] + w['TKHuVq'] + t3):.1%})")
    tops = {r["wallet"]: r["gross_volume_usd_b"] for r in q["rows"]}
    print(f"   neither Tier 3 contract appears in the top-20 USDT-Tron transfer-volume capture (rank 20 = "
          f"${min(tops.values()):,.1f}B); whether that query covered contract addresses is not recorded.")
    R["D_tron_refreshed"] = {"entities_B": ref, "measured_total_B": t2r, "tier1_share_measured": 0.0,
                             "tier2_share_measured": 1.0, "tier3_B_synthetic": t3,
                             "tier2_share_if_synthetic_counted": t2r / with_synth,
                             "tier3_share_if_synthetic_counted": t3 / with_synth,
                             "tether_tkhuvq_only_B": w["TKHuVq"], "top20_min_B": min(tops.values())}
    return ref


def solana_shares():
    print("\nC. Solana, ORIGINAL 14-entity registry (positive control against the 11 percent Tier 1 share)")
    sol = pd.read_csv(os.path.join(PKG, "dune_solana_gateway.csv"))
    sv = sol.groupby("entity").volume_usd.sum() / 1e9
    q = json.load(open(os.path.join(DUNE, "05_solana_cex_volume_expanded_2023-02_to_2026-01.json")))
    orig = {r["entity"]: r.get("a1_panel_b_original_vol_b") for r in q["rows"]}
    orig_t2 = {k: x for k, x in orig.items() if x is not None and k != "Coinbase"}
    orig_t2["Binance"] = float(sv["Binance"])
    orig_t2["Tether"] = float(sv["Tether"])
    t1o = float(sv["Coinbase"]) + CIRCLE_SOLANA_PROXY_B
    t2o = sum(orig_t2.values())
    s1o = t1o / (t1o + t2o)
    print(f"   Tier 1 ${t1o:,.1f}B (Coinbase {sv['Coinbase']:.1f} observed + Circle {CIRCLE_SOLANA_PROXY_B} proxy); "
          f"Tier 2 ${t2o:,.1f}B; Tier 1 share {s1o:.1%}; T1 + T2 = ${t1o+t2o:,.1f}B (v25: $447B)")
    ok = round(100 * s1o) == 11 and abs((t1o + t2o) - 447) < 1.5
    print(f"   reproduces 11 percent and $447B: {ok}")
    if not ok:
        fail("original Solana registry does not reproduce the 11 percent Tier 1 share")
    R["C_solana_original"] = {"tier1_B": t1o, "tier2_B": t2o, "tier1_share": s1o, "reproduces": ok}

    print("\n   Solana, REFRESHED 19-entity registry (Dune 7561298, May 22, 2026; Table 2a Panel B)")
    panel_b_t2 = ["Binance", "Crypto.com", "Kraken", "Bybit", "OKX", "Bitfinex", "Gate.io", "KuCoin", "MEXC",
                  "Bitget", "Backpack", "HTX", "Ceffu"]
    vol = {r["entity"]: r["gross_volume_usd_b"] for r in q["rows"]}
    t2 = {k: vol[k] for k in panel_b_t2}
    t2["Tether"] = float(sv["Tether"])
    coinbase = vol["Coinbase"]
    t1 = coinbase + CIRCLE_SOLANA_PROXY_B
    s1 = t1 / (t1 + sum(t2.values()))
    s1_nocircle = coinbase / (coinbase + sum(t2.values()))
    print(f"   Tier 1 ${t1:,.1f}B (Coinbase {coinbase:.1f} observed + Circle {CIRCLE_SOLANA_PROXY_B} proxy); "
          f"Tier 2 ${sum(t2.values()):,.1f}B ({len(t2)} entities, Binance {vol['Binance']:.1f})")
    print(f"   Tier 1 share {s1:.1%}; Tier 2 {1-s1:.1%}; without Circle's proxy volume: Tier 1 {s1_nocircle:.1%}")
    R["D_solana_refreshed"] = {"tier1_B": t1, "coinbase_B": coinbase, "circle_proxy_B": CIRCLE_SOLANA_PROXY_B,
                               "tier2_B": sum(t2.values()), "tier2_entities_B": t2, "tier1_share": s1,
                               "tier2_share": 1 - s1, "tier1_share_without_circle_proxy": s1_nocircle}
    return t2, coinbase


def ethereum():
    print("\nD. Ethereum (51-address registry; unchanged by the refresh)")
    d = pd.read_csv(os.path.join(REPO, "data", "raw", "dune_eth_daily_expanded_v2.csv"))
    v = d.groupby(["entity", "tier"]).volume_usd.sum().reset_index()
    v["B"] = v.volume_usd / 1e9
    tiers = v.groupby("tier").B.sum()
    tot = tiers.sum()
    print(f"   total ${tot:,.1f}B; volume-weighted tier shares T1 {tiers[1]/tot:.1%}, T2 {tiers[2]/tot:.1%}, "
          f"T3 {tiers[3]/tot:.1%} (manuscript: 43.5 / 53.4 / 3.1)")
    print(f"   Tier 3 total ${tiers[3]:,.1f}B (the v47 sentence compared SunSwap with an Ethereum Tier 3 total of $310B)")
    R["D_ethereum"] = {"total_B": float(tot), "tier_B": {int(k): float(x) for k, x in tiers.items()},
                       "tier_shares_volume_weighted": {int(k): float(x / tot) for k, x in tiers.items()}}
    return {r.entity: r.B for r in v.itertuples()}


def hhi(vols):
    s = pd.Series(vols, dtype=float)
    s = s[s > 0] / s[s > 0].sum()
    return float((s ** 2).sum() * 1e4)


def main():
    print("=" * 104)
    print("A1: MULTI-CHAIN TIER SHARES ON THE REFRESHED REGISTRIES")
    print("=" * 104)
    tron = check_synthetic()
    tron_ref = tron_shares(tron)
    sol_t2, coinbase_sol = solana_shares()
    eth = ethereum()

    print("\n   Entity-level HHI on full-sample gross volume, measured gateway volume only")
    alias = {"Gate.io": "Gate", "Uniswap Universal Router": "Uniswap", "Uniswap V3": "Uniswap"}
    pooled = {}
    for src in (eth, {**sol_t2, "Coinbase": coinbase_sol, "Circle": CIRCLE_SOLANA_PROXY_B}, tron_ref):
        for k, x in src.items():
            k = alias.get(k, k)
            pooled[k] = pooled.get(k, 0.0) + float(x)
    no_circle_proxy = dict(pooled)
    no_circle_proxy["Circle"] -= CIRCLE_SOLANA_PROXY_B
    h_eth, h_pool, h_pool_nc = hhi(eth), hhi(pooled), hhi(no_circle_proxy)
    top = sorted(pooled.items(), key=lambda kv: -kv[1])[:5]
    print(f"   Ethereum only: {h_eth:,.0f}")
    print(f"   pooled across Ethereum, Solana and Tron: {h_pool:,.0f} ({h_pool_nc:,.0f} without Circle's Solana proxy)")
    print("   largest pooled entities: " + ", ".join(f"{k} ${x:,.0f}B ({x/sum(pooled.values()):.1%})" for k, x in top))
    print("   Both sit above the 1,800 threshold of the 2023 Merger Guidelines. The manuscript's cross-chain figure")
    print("   of about 2,538 has no producer and does not reproduce from the package's own multichain entity file.")
    R["D_hhi"] = {"ethereum_only": h_eth, "pooled_three_chains": h_pool, "pooled_without_circle_proxy": h_pool_nc,
                  "pooled_total_B": sum(pooled.values()), "pooled_entities_B": pooled}

    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, default=float)
    print(f"\nwrote {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    main()
