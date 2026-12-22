# Routing the Dollar: Replication Package

Replication package for "Routing the Dollar: Gateway Infrastructure, Monetary Policy Transmission, and the Dollar's International Functions in Digital Markets," first prepared for the Fifth Conference on the International Roles of the U.S. Dollar, Federal Reserve Board & Federal Reserve Bank of New York. The paper (v51, SSRN abstract 6267698) is in [`../paper/`](../paper/).

## Repository Structure

```
Routing_The_Dollar_March_Conference_Update/
├── config/
│   └── settings.py                      # Chart style, Dune API key
├── scripts/                             # Numbered Python pipeline (70+ scripts)
├── section_iv_a/                        # Producers of the numbers Section IV.A prints (see its README.md)
├── section_iv_c/                        # Producers of the multi-chain tier shares and Exhibit 13 (see its README.md)
├── queries/
│   └── dune/                            # 29 Dune Analytics SQL queries
├── data/
│   ├── raw/                             # Source data (FRED, Dune, Artemis, CoinGecko, DefiLlama)
│   ├── processed/                       # Computed intermediates backing paper claims
│   └── exhibits/                        # Generated chart PNGs and PDFs
├── media/                               # Exhibit PNGs the scripts write
├── requirements.txt
└── .gitignore
```

## Data Sources

| Source | Data | Access |
|--------|------|--------|
| FRED | Fed balance sheet, ON RRP, rates, deposits | Free API key ([fred.stlouisfed.org](https://fred.stlouisfed.org/docs/api/api_key.html)) |
| Dune Analytics | On-chain USDC/USDT volumes (Ethereum, Tron, Solana, Base) | Free tier or Pro; SQL in `queries/dune/` |
| DefiLlama | Stablecoin market capitalization time series | Free, no key |
| CoinGecko | Exchange volume shares, depeg price data | Free tier or Pro |
| Artemis | Application-level stablecoin categorization | API key required |
| Nansen | Entity labels and counterparty flows | Commercial license; see `data/raw/NANSEN_NOTICE.md` |
| NY Fed | ON RRP counterparty data | Public API |

## Key Data Files

| File | Description |
|------|-------------|
| `data/raw/dune_eth_daily_expanded_v2.csv` | Daily USDC+USDT gateway volumes, 51 addresses, 19 entities, Feb 2023–Jan 2026 |
| `data/raw/dune_eth_expanded_gateway_v2.csv` | Monthly gateway volumes by entity and token |
| `data/raw/dune_eth_expanded_gateway.csv` | Monthly USDC+USDT volumes by entity and token, the earlier 35-address expanded registry; read by `21_crosschain_unification.py` and `29_expanded_gateway_analysis.py` |
| `data/raw/dune_eth_tier2_gateway.csv` | Monthly Ethereum Tier 2 gateway volumes by entity and token; read by `21_crosschain_unification.py` |
| `data/raw/dune_gateway_volume.csv` | Daily USDC+USDT volumes through the original 12 gateway addresses (`queries/dune/query_b_gateway_volume.sql`; 10 carry volume), February 2023 to February 2026; read by `phase4_robustness.py` and `phase4b_robustness.py` |
| `data/raw/fred_all_series.csv` | 10 FRED series: Fed assets, ON RRP, SOFR, DFF, DGS10, deposits |
| `data/raw/stablecoin_supply_extended.csv` | Daily stablecoin market caps (2019–2026) |
| `data/processed/unified_extended_dataset.csv` | Merged FRED + stablecoin supply (weekly) |
| `data/processed/exhibit_C1_gateway_shares_daily_upgraded.csv` | Daily tier shares (source for Exhibit C1) |
| `data/processed/exhibit_C2_concentration_daily_upgraded.csv` | Daily HHI by entity and tier |
| `data/processed/gateway_volume_summary_v2.csv` | Aggregate gateway statistics (Table 2 source) |
| `data/processed/clii_nofreeze_robustness.csv` | CLII scores with/without freeze dimension |
| `data/processed/vecm_reconciliation.json` | VECM coefficients and Johansen test results |
| `data/processed/fomc_events.csv` | FOMC event study: supply changes at t+1,3,5,10 |
| `data/processed/placebo_swing_stats.csv` | SVB placebo test (50 windows) |
| `data/processed/placebo_analysis.json` | SVB stress placebo on the expanded registry's daily Tier 1 share (seven-day windows): the numbers `media/exhibit_placebo_t1_share.png` prints; written by `regen_exhibits.py` |
| `data/raw/dtwexbgs_weekly.csv` | FRED DTWEXBGS trade-weighted dollar index (weekly) |
| `data/raw/vixcls_weekly.csv` | FRED VIXCLS closing VIX (weekly) |
| `data/raw/DGS2_fred_source.csv` | FRED DGS2, the two-year Treasury yield over the primary sample (FRED's public CSV export, 749 observations). The paper lists it as a source, and no result uses it |
| `data/processed/a1_fred_frequency_and_counts.json` | The paper's Table C1, first three FRED rows: FRED's frequency label and the primary-sample count of the eight macro series; written by `a1_fred_frequency_and_counts.py` |
| `data/processed/a1_extended_sample_composition.json` | Table C1's other three FRED rows, the extended sample and the two deposit rows, rebuilt from `fred_all_series.csv`; written by `a1_extended_sample_composition.py` |
| `data/processed/quadrivariate_robustness.csv` | Johansen trace stats for baseline, +DTWEXBGS, +VIX |
| `data/processed/quadrivariate_alpha.csv` | VECM alpha coefficients for quadrivariate systems |
| `data/processed/quadrivariate_unit_roots.csv` | ADF unit root tests on all 5 series |
| `data/processed/yield_spread_robustness.csv` | Granger F-stats at lags 1–4, both directions, for the Aave V3 and Compound V3 spreads |
| `data/raw/compound_v3_usdc_daily.csv` | Daily Compound V3 USDC (Ethereum) rates from the DefiLlama yields API: apy, apy_base and supply_rate (the base lending rate, used for the Compound spread), February 2023 to February 2026 |

## Reproduction

### Prerequisites

```bash
pip install -r requirements.txt
```

Set API keys in environment or `config/settings.py` as needed:
- `FRED_API_KEY` (required for FRED pulls)
- `DUNE_API_KEY` (required for Dune query execution; alternatively run SQL in Dune UI)
- Nansen API key (commercial; see `data/raw/NANSEN_NOTICE.md`)

### Pipeline

Scripts are numbered for sequential execution. Core pipeline:

```bash
cd scripts

# Sprint 1: Critical path
python 01_fred_pull.py              # Pull FRED data
python 03_extended_sample.py        # Extended stablecoin supply (DefiLlama/CoinGecko)
python 02_cointegration.py          # Johansen cointegration, VECM, IRFs

# Sprint 2: Data expansion
python 04_rolling_corr.py           # Rolling correlations (extended sample)
python 05_fomc_event_study.py       # FOMC event study
python 06_onrrp_decomposition.py    # ON RRP counterparty decomposition
python 07_deposit_displacement.py   # Deposit displacement analysis
python 08a_dune_queries.py          # Execute Dune queries (needs API key)
python 08b_coverage_ratio.py        # Gateway coverage ratio

# Sprint 2b: Expanded gateway analysis
python 29_expanded_gateway_analysis.py  # 51-address, 19-entity analysis
python 32_dune_daily_expanded.py        # Daily expanded volumes
python 33_recompute_metrics_v2.py       # HHI, tier shares, SVB metrics

# Sprint 3: Validation
python 09_depeg_data.py             # Depeg data for CLII validation
python 10_clii_validation.py        # CLII empirical validation
python 10_irf_bootstrap.py          # Bootstrap IRF confidence intervals
python 11_usecase_decomposition.py  # Use-case decomposition

# Sprint 4: Robustness
python 13_placebo_cointegration.py  # Placebo cointegration tests
python 14_cross_stablecoin_cointegration.py  # Cross-stablecoin tests
python 15_weak_exogeneity.py        # Johansen weak exogeneity
python phase2_phase3_compute.py     # CLII robustness (no-freeze, PCA)

# Sprint 5: Quadrivariate + yield-spread robustness
python 16_quadrivariate_robustness.py      # DTWEXBGS + VIX quadrivariate Johansen
python build_exhibit4_data.py              # Exhibit 4 weekly series: ten-token basket, percent change, 155 weeks
python 17_yield_spread_robustness.py       # Yield-spread Granger causality, Aave V3 and Compound V3 spreads

# Section IV.A and Appendix D producers (conditional null, corrected basket, Exhibits 1, 2, 3, 5, 6 and 20):
# see section_iv_a/README.md for every command. Section IV.C and Appendix G (Table G1, Exhibit 13): section_iv_c/README.md
python a1_conditional_null.py              # mortgage-backed-securities sub-portfolio under the conditional null

# Table C1's FRED rows (both read FRED_API_KEY from the environment; the second runs its counts without it)
python a1_fred_frequency_and_counts.py    # the eight macro series: frequency and primary-sample count
python a1_extended_sample_composition.py  # the extended-sample and deposit rows, from data/raw/fred_all_series.csv

# Verification
python verify_claims.py             # Verify paper statistics
python audit_replication_package.py # Structural audit

# Exhibits
python regen_exhibits.py            # Regenerate all paper exhibits
python clii_retention_exhibit19.py  # C4: CLII and stress-window retention (the manuscript's Exhibit 19)
```

### Dune SQL Queries

All 29 Dune Analytics SQL queries are stored in `queries/dune/`. Key queries:

| Query | Purpose |
|-------|---------|
| `phase1_eth_expanded_gateway.sql` | Main query: 51 addresses, 19 entities, daily volumes |
| `phase1_eth_total_volume.sql` | Total Ethereum USDC+USDT volume (denominator) |
| `phase2_tron_gateway.sql` | Tron USDT gateway volumes |
| `phase3_solana_gateway.sql` | Solana USDC+USDT gateway volumes |
| `phase4_base_gateway.sql` | Base USDC gateway volumes |
| `internal_transfers.sql` | Internal transfer detection (Binance 18.3%) |
| `bilateral_flows.sql` | Bilateral flow double-counting check |

### Nansen Data

Raw Nansen entity labels are not redistributable. See `data/raw/NANSEN_NOTICE.md` for details. The collection script (`scripts/nansen_collector_v4.py`) documents the methodology.

## CLII Scores

The Compliance-Linked Infrastructure Index (CLII) scores in this package use the paper's Table 2a as the single source of truth. The 5-dimension architecture is: License (25%), Reserve Transparency (20%), Freeze/Blacklist Capability (20%), Compliance Infrastructure (20%), Geographic/Sanctions Restrictions (15%).

Tier cutoffs: Tier 1 > 0.75 (strict), Tier 2 >= 0.30, Tier 3 < 0.30.

## Version History

| Version | Changes |
|---------|---------|
| v24 | Pre-review draft |
| v25 | Hedged overclaims, fixed Johansen rank=3, added CLII no-freeze robustness, recalculated SVB weekend metrics with expanded registry |
| v41 | Full paper revision: 19 entities (51 addresses), multi-chain data, expanded econometrics |
| v42 | Supplement sync: fixed 3 stale CLII values, added Robinhood to Table B2, verified all 11 references resolve |
| v43 | Appendix K CLARITY reference updated to Senate substitute; ON RRP bridging clause added; static TOC removed; repeating table headers on all tables; image alt text added |
| v51 | The paper of record (SSRN abstract 6267698) replaces the March conference text in `../paper/`; the March text and its supplement stay at the v42-conference and v43-post-conference tags (CHANGELOG.md, Paper of Record) |
