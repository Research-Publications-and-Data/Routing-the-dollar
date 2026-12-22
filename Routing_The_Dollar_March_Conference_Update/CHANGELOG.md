# CHANGELOG: Gateway Registry and Paper Revisions

## Gateway Registry

- Expanded from 12 addresses / 12 entities to 51 addresses / 19 entities
- Added: PayPal (Tier 1, CLII 0.88), BitGo (Tier 1, CLII 0.80), Robinhood (Tier 2, CLII 0.75), Bybit (Tier 2, CLII 0.40), Uniswap Universal Router (Tier 3, CLII 0.15), 1inch (Tier 3, CLII 0.18), Compound V3 (Tier 3, CLII 0.18)
- Replaced Tornado Cash primary address with 1inch AggregationRouterV5 in final analysis (OFAC sanctions predate sample)
- Multi-address mapping: Coinbase (8 addresses), Binance (7), Kraken (4), etc.

## Econometrics

- Johansen cointegration confirmed at rank = 1 (trace = 30.68, cv95 = 29.80)
- Fixed stale Johansen rank = 3 claim from v24 (was an AIC-selected lag issue)
- Added VECM weak exogeneity tests: rejected for all three variables
- Added yield spread mechanism: T-bill vs. Aave V3 USDC rate (Granger F = 11.30, p = 0.001)
- Added placebo tests: 0 of 5 lag specifications significant for Bitcoin or Ethereum
- Added cross-stablecoin cointegration (USDT vs USDC vs DAI)
- Added FEVD decomposition
- Added bootstrap IRF confidence intervals (1,000 replications)

## Multi-Chain

- Added Tron analysis: 27.9% of global volume, zero Tier 1 presence
- Added Solana analysis: USDC-dominant, exchange-heavy routing
- Added Base analysis: Coinbase dominance in L2 gateway
- 4-chain coverage: Ethereum, Tron, Solana, Base

## CLII

- 5-dimension architecture: License (25%), Reserve Transparency (20%), Freeze/Blacklist (20%), Compliance Infrastructure (20%), Geographic/Sanctions (15%)
- No-freeze robustness: zero tier changes when freeze dimension removed
- PCA validation: first principal component explains 68% of variance
- Continuous CLII robustness: results hold with continuous scores (no tier cutoffs)

## SVB Analysis

- Recalculated with expanded 19-entity registry
- Weekend-adjusted metrics (SVB crisis spanned a weekend)
- Added placebo analysis: 50 random windows, SVB response 4.2 sigma outlier

## Data Quality

- Internal transfer detection: Binance 18.3% internal (adjusted in net metrics)
- Selection bias analysis: top-500 unlabeled addresses, size distribution checks
- Jackknife LOO stability: all 19 entities individually removable without sign change

## Paper Text

- Title updated: "Routing the Dollar: Gateway Infrastructure, Monetary Policy Transmission, and the Dollar's International Functions in Digital Markets"
- Abstract rewritten to reflect three-contribution structure
- Section IV.A compressed to focus on yield-spread mechanism
- Hedged overclaims throughout (Johansen rank, coverage framing, causal language)
- Added Appendix J: eurodollar analogy development
- 32 exhibit caption edits for accuracy
- 27 exhibit images replaced with v2 versions

## Yield-Spread Reproducibility

- build_exhibit4_data.py builds Exhibit 4 from the ten-token package basket (Section III.C), the same total_supply column the cointegration tests use, in weekly percent change over the 155 weeks from 2023-02-15 to 2026-01-28. It had used the 18-token stablecoin_supply_extended series in log change, which gave lag-1 F = 10.36 where the manuscript prints 11.30; the verification line it printed (mean spread -0.24, r = -0.47, n = 155) now holds. The DefiLlama pool id in its header is corrected, and the script no longer requires a /home/user/Claude/handoff directory (set ROUTING_HANDOFF_DIR to mirror the figures there).
- exhibit4_yield_spread_weekly.csv and exhibit4_spread_growth.csv are regenerated and now hold the same 155 weeks.
- Added data/raw/compound_v3_usdc_daily.csv (DefiLlama yields API, Compound V3 USDC on Ethereum, base lending rate). The manifest already listed a Compound V3 USDC rate; no file shipped.
- 17_yield_spread_robustness.py now reproduces what the revised manuscript prints: Aave lag-1 F = 11.30, reverse lag-2 F = 9.40, Compound lag-1 F = 8.61 (p = 0.004), correlation of the two spreads 0.76. The Compound values earlier versions of the paper printed (F = 17.70, Aave on the same window F = 14.42, r = 0.84) were not reproducible from any Compound series and are replaced in the revised manuscript. The March conference version shipped in this folder (Routing_the_Dollar_March_Conference_Update.docx and .pdf, paper_v25.md) is the earlier text and still prints them, and media/exhibit13_yield_spread.png still plots the earlier 18-token series; regenerate it with build_exhibit4_data.py to plot the ten-token series.
- verify_claims.py checks those F values (within 0.05), not only p < 0.01.

## Section IV.A Producers

- New folder section_iv_a/ carries the scripts behind the numbers Section IV.A prints after its re-estimation on
  securities held outright under a conditional null: the corrected-basket wrapper (a1_v50_run_corrected.py) with the
  DefiLlama TrueUSD series it reads, the weak-exogeneity and Table 3 run, ON RRP in logs versus levels, the four-variable
  systems, the specification grid, the block bootstrap, the regenerated exhibits' diagnostics, the deterministic-order
  designs, the total-assets re-estimations, the balance-sheet kurtosis and the yield-spread robustness statistics. Each
  script's JSON output and run log ship beside it; section_iv_a/README.md maps each output to what the section prints.
- scripts/a1_conditional_null.py's output (a1_conditional_null.json) and run log now ship beside it.
- 17_yield_spread_robustness.py also writes the correlation of the two spreads it prints (r = 0.76) to
  data/processed/yield_spread_correlation.json; its CSV is unchanged.

## Supplement

- The supplement's robustness table printed the Gregory-Hansen 5 percent critical value as -5.96, which is in no cell
  of Gregory and Hansen (1996), Table 1. For the C/S model with two regressors (m = 2) the 5 percent value is -5.50, and
  the table now prints it, in both copies of Routing_the_Dollar_Supplement_March_Conference_Update.docx (paper/ and this
  folder) and in scripts/build_supplement.py, which writes it. ADF* = -4.28 does not reach even the 10 percent value
  (-5.23), so the test still does not reject. paper_v25.md, the March conference text kept as a record, still prints
  -5.96.

## Script Portability

- Fourteen scripts read their inputs from, or wrote copies of their outputs to, /home/user/Claude, the folder they
  were written in, which exists on no reader's machine, so each stopped before computing anything:
  12_international_clii_mapping.py, phase2_phase3_compute.py, phase4_robustness.py, phase4b_robustness.py,
  regen_clii_csv.py, regen_exhibit10_usecase.py, regen_exhibit31.py, regen_exhibit40.py, regen_exhibit4_tbill_defi.py,
  regen_exhibit4_title.py, regen_exhibits.py, regen_exhibits_17_19.py, regen_exhibits_20_21_22_30_34.py and
  regen_exhibits_28_25_6_9.py. Each now finds the package from its own location and reads and writes the package's
  data/ and media/ folders. A second copy of a figure or CSV goes under ROUTING_HANDOFF_DIR only when that variable is
  set, as build_exhibit4_data.py already does. No computation changes.
- Run from scripts/ (Python 3.11, numpy 2.4.6, pandas 3.0.5, scipy 1.17.1, statsmodels 0.15.0, matplotlib 3.10.9),
  twelve of the fourteen now finish, and the eight CSV files they write are byte-identical to the ones the package
  ships. phase4_robustness.py and phase4b_robustness.py still stop at their first task. Seven of their nine tasks read
  the variant A tier shares (tier1_A_share), while data/processed/exhibit_C1_gateway_shares_daily_upgraded.csv ships
  variant B only (tier1_B_share), or the earlier ten-gateway volumes in data/raw/dune_gateway_volume.csv, which the
  package does not ship. The other two, phase4_robustness.py's trivariate extension (C3) and phase4b_robustness.py's
  cointegration stability (C3b), run when called on their own.
- phase2_phase3_compute.py and regen_exhibit31.py pass tick_labels= to boxplot, as regen_exhibits_20_21_22_30_34.py
  already does. matplotlib removed the labels= keyword in 3.11, so on a current install these two stopped with a
  TypeError. requirements.txt now asks for matplotlib>=3.9, the first release with tick_labels=, which
  regen_exhibits_20_21_22_30_34.py already needed. Under matplotlib 3.10.9 both write the same bytes as before, and
  under 3.11.1 both finish.

## CLII Dimension Scores

- The manuscript scores CLII on the dimension scores of its Table B2. Four tables in the package did not carry them:
  phase4b_robustness.py and vecm_clii_verification.py held an earlier calibration (18 of 19 entities differ, and DeFi
  reserve transparency is 0.80 to 0.95 where Table B2 has 0.15 to 0.25), and phase2_phase3_compute.py and
  regen_clii_csv.py held Robinhood as (0.75, 0.50, 0.85, 0.90, 0.75) where Table B2 has (0.90, 0.55, 0.65, 0.85,
  0.75). All four now hold Table B2.
- data/processed/clii_nofreeze_robustness.csv and media/exhibit_clii_nofreeze_robustness.png are regenerated.
  Without the freeze dimension Robinhood now moves from 0.75 to 0.7719, into Tier 1, the one tier change the
  manuscript reports (the CSV had read 0.725 and no change), and the figure, which had plotted earlier scores still,
  now plots the CSV.
- data/processed/clii_pca_results.json is regenerated. The first principal component explains 90.2 percent of the
  variance and orders the entities as the equal-weight CLII does (Spearman 1.00, and 0.998 against the baseline
  weights), as the manuscript prints. It had read 75.2 percent and 0.995. clii_pca_results.md keeps the earlier run
  as a record, under a note.
- requirements.txt lists scikit-learn, which vecm_clii_verification.py imports, and networkx, which
  25_gateway_network_exhibit.py imports.
- media/exhibit_clii_weight_grid.png is not regenerated: phase4b_robustness.py's weight-grid task reads
  data/raw/dune_gateway_volume.csv, which the package does not ship (Script Portability, above).

## Phase 4 Script Inputs

- data/raw/dune_gateway_volume.csv now ships. It is the output of queries/dune/query_b_gateway_volume.sql, daily USDC
  and USDT volume through the original 12 gateway addresses (10 of them carry volume), 9,508 rows from 2023-02-01 to
  2026-02-12, recovered from the working copy phase4_robustness.py and phase4b_robustness.py were written in. It agrees
  with data/raw/dune_eth_daily_expanded_v2.csv, a separate pull: where an address is its entity's only address in the
  expanded registry (Uniswap V3, Curve 3pool, Aave V3 and Tornado Cash), the two files give the same volume on all
  4,780 day and token rows, and no address carries more volume than its expanded entity on any day.
- With it, phase4_robustness.py's continuous-CLII robustness (C4) redraws media/exhibit_clii_continuous.png, which no
  other script draws, with no pixel off by more than 2/255 (matplotlib 3.10.9). It gives the pooled r of -0.34, the
  quartile means of 6.27x (Q1) to 0.61x (Q4) and the volume falsification r of -0.12 (p = 0.65) that paper_v25.md
  prints for Exhibit C4. phase4b_robustness.py's weight grid (C7) redrew media/exhibit_clii_weight_grid.png the same
  way on the scripts as they stood before the CLII Dimension Scores change above, moving only Robinhood, as
  paper_v25.md says for Exhibit C7. On Table B2's dimension scores C7 now rescales three DeFi entities back to the
  composites in its CLII_SCORES, which are the registry's (1inch and Curve 3pool 0.12 where Table B2 has 0.18), so
  media/exhibit_clii_weight_grid.png is left as it stands until those composites are corrected.
- phase4_robustness.py's day-of-week baseline (C5) and stress placebo (C2) and phase4b_robustness.py's event-time
  alignment (C2b) read a variant A Tier 1 share from a pre-release exhibit file in that working copy. Its values are
  placeholders, not measurements: its variant A share is its variant B share plus exactly 0.05 on every one of its
  1,096 days, and it is uncorrelated with every measured Tier 1 share series in the package (|r| below 0.02). That
  file is not shipped. The three tasks now read tier1_B_share of
  data/processed/exhibit_C1_gateway_shares_daily_upgraded.csv, the measured series 08c_build_exhibit_intermediates.py
  builds from data/raw/exhibit_A_gateway_transfers.csv, and drop the +00:00 that file stamps on each day. On it C5
  gives weekday and weekend means of 44.8 and 30.9 percent, the 13.9 pp gap paper_v25.md prints for Exhibit C9, C2 an
  SVB swing of 44.9 pp at the 96th percentile with 2 of 50 placebo windows above it, and C2b puts the SVB path below
  the placebo band on 2 days, falling from 62.5 percent on 10 March 2023 to 13.2 percent on 12 March.
- phase4b_robustness.py's cointegration stability (C3b) writes data/processed/cointegration_stability_phase4b.json.
  data/processed/cointegration_stability.json is a1_regenerate_cointegration_stability.py's, on the decided series,
  and C3b would otherwise write over it now that the script runs to its end.
- Run from scripts/ (Python 3.11, numpy 2.4.6, pandas 3.0.5, scipy 1.17.1, statsmodels 0.15.0, matplotlib 3.10.9 or
  3.11.1), both scripts finish. The other figures they draw (exhibit_coverage_sensitivity.png,
  exhibit_placebo_t1_share.png, exhibit_trivariate_robustness.png, exhibit_cointegration_stability.png,
  exhibit_event_time_alignment.png and exhibit_jackknife_stability.png) are their own versions. The shipped ones are
  drawn by regen_exhibits_20_21_22_30_34.py and phase4_regen_exhibits.py, which reproduce them exactly.

## Gateway Registry Module

- config/gateway_registry.py now ships. Twelve scripts import it and stopped at that import:
  20_multichain_gateway_queries.py, 20b_retry_failed_queries.py, 20c_smart_retry.py, 20d_final_retry.py,
  20e_eth_tier2_batches.py, 20f_solana_expansion.py, 20g_solana_remaining.py, 21_crosschain_unification.py,
  22d_registry_update_and_requery.py, 22f_merge_and_validate.py, 29_expanded_gateway_analysis.py and
  30_integrate_kraken_okx.py. The module, recovered from the working copy the scripts were written in, is the
  multi-chain address registry (Etherscan and Arkham labels) the Dune queries were built from.
- data/raw/dune_eth_expanded_gateway.csv and data/raw/dune_eth_tier2_gateway.csv now ship, from the same working copy.
  With them 21_crosschain_unification.py rewrites data/processed/multichain_entity_volumes.csv byte for byte. Without
  them, once the module ships, it falls back to data/raw/dune_gateway_volume.csv and writes a 17-entity table over the
  shipped 23-entity one, which phase4_robustness.py's continuous-CLII task reads.
- 29_expanded_gateway_analysis.py writes its registry and volume summary as gateway_registry_expanded_29.csv and
  gateway_volume_summary_29.csv. data/processed/gateway_registry_expanded.csv (the registry of record, which
  verify_claims.py and 33_recompute_metrics_v2.py read) and data/processed/gateway_volume_summary.csv (the Table 2
  source) are a later pass's, in another layout and with other values, and this script would otherwise replace them.
- Run from scripts/ (network blocked, no API keys): 21, 22f, 29, 33_recompute_metrics_v2.py and verify_claims.py finish,
  and every file they write is new or equal to the shipped one. Seven of the Dune query scripts stop at their own
  "Set DUNE_API_KEY" check, 20f_solana_expansion.py stops at its first Dune request, and 30_integrate_kraken_okx.py
  stops on data/raw/dune_kraken_okx_discovery.csv, which 29's Dune step writes.

## CLII Composites

- Four producers computed with CLII composites other than the manuscript's Table B2 (the Table 2a scores).
  phase4_robustness.py and phase4b_robustness.py (CLII_SCORES) and regen_exhibits.py (regen_c6) held the gateway
  registry's composites for Aave V3, 1inch and Curve 3pool (0.18, 0.12 and 0.12, where Table B2 has 0.20, 0.18 and
  0.18). 38_phase1_net_computations.py held seven older scores (Kraken 0.42, Bybit 0.38, Robinhood 0.38, Uniswap V3
  and Uniswap Universal Router 0.12, Compound V3 0.15 and Aave V3 0.10, where Table B2 has 0.58, 0.40, 0.75, 0.15,
  0.18 and 0.20). All four now hold Table B2's composites.
- C4 (media/exhibit_clii_continuous.png) is now drawn by scripts/clii_retention_exhibit19.py, the manuscript's
  Exhibit 19 producer run on the package's own data (data/raw/dune_eth_daily_expanded_v2.csv,
  data/processed/gateway_registry_expanded.csv and data/processed/svb_retention_v2.json), 12 gateways per episode,
  on Table B2's composites. Its printed output is the manuscript producer's, line for line: SVB r = -0.38 (p = 0.23,
  n = 12), BUSD r = -0.41 (p = 0.19, n = 12), pooled r = -0.30 (p = 0.15, n = 24), pooled log retention on CLII with
  episode effects -0.95 (HC3 p = 0.030), and CLII against log gateway volume r = -0.07 (p = 0.78, 17 entities). It
  also writes data/processed/clii_retention.json.
- phase4_robustness.py's own C4 task (the ten-gateway file, SVB n = 8, BUSD n = 6) now writes
  media/exhibit_clii_continuous_tengateway.png, so running it no longer replaces C4. On Table B2's composites its
  pooled r is -0.30 (p = 0.29, n = 14), where the registry's gave -0.34.
- C7 (media/exhibit_clii_weight_grid.png) is redrawn on Table B2's composites. Its findings are unchanged: 18 of 19
  entities keep their tier under all five weightings, and Robinhood moves from Tier 2 to Tier 1 under the
  license-heavy and compliance-heavy weights (the manuscript's Exhibit 22).
- paper_v25.md and the March supplement are not edited: the current manuscript supersedes them. They still print
  C4's March numbers (pooled r = -0.34 and a monotonic quartile gradient, from the ten-gateway file) and C8's 0/19
  tier changes, where C8's figure, redrawn on Table B2's dimension scores, shows 1/19 (Robinhood).

## Paper of Record

- The package's paper is now v51 in its 20 December 2026 revision, the version SSRN serves for abstract 6267698.
  ../paper/ carries its PDF and DOCX and the markdown source both were rendered from, byte for byte, with the 28
  figures that source embeds; ../paper/README.md gives their SHA-256. The repository README's author line, abstract
  and citation follow that version.
- The March 2026 conference text retires from main: its PDF and DOCX (in ../paper/ and in this folder), the markdown
  it was written in (paper_v25.md), its online supplement (both copies) and scripts/build_supplement.py, which built
  that supplement from paper_v25.md. All of them stay at the v42-conference and v43-post-conference tags, the releases
  the paper's data statement links.
- The March text's Exhibit C2 figures (in paper_v25.md and the supplement: an SVB swing of 23.3 pp above all 50
  placebo windows, whose largest swing was 21.9 pp and mean 13.4 pp) are withdrawn. They reproduce exactly from the
  placeholder variant A Tier 1 share described under Phase 4 Script Inputs, not from measured data. On the measured
  daily Tier 1 share the SVB episode does not exceed every placebo window: regen_exhibits.py's C2 (seven-day windows)
  gives a swing of 44.9 pp at the 96th percentile, with 2 of 50 windows above it, and the paper's Exhibit 23 (15-day
  windows, phase2_phase3_compute.py, data/processed/placebo_swing_stats.csv) a swing of 51.8 pp at the 94th
  percentile.
- scripts/regen_exhibits_20_21_22_30_34.py no longer carries fix_exhibit22, which drew the C2 figure from a hardcoded
  SVB trajectory and 50 seeded random traces rescaled until their mean swing was 13.4 pp and none reached 23.3 pp.
  scripts/phase4_regen_exhibits.py no longer writes media/exhibit_placebo_t1_share.png as a text card printing the
  withdrawn figures.
- media/exhibit_placebo_t1_share.png is now regen_exhibits.py's C2, drawn from the measured expanded-registry daily
  Tier 1 share, and data/processed/placebo_analysis.json, which the same run writes, ships beside it with the numbers
  the figure prints. Its swing annotation now ends left of the SVB line, and its legend moves to the middle of the
  right edge, so neither covers the other. phase4_robustness.py's C2, the same test on the variant B series with the
  same results, writes media/exhibit_placebo_t1_share_phase4.png and data/processed/placebo_analysis_phase4.json, so
  running it no longer replaces the shipped figure or its numbers.
- scripts/audit_replication_package.py checks for the v51 paper files in ../paper/ in place of the March ones.

## Producers for the Paper's Figures, Appendix D and Table G1

- section_iv_a/figures_B/ is committed: the paper's Exhibits 1, 2, 3 and 20 (a1_regenerate_exhibits.py on the
  corrected basket) and Exhibits 5 and 6 (a1_v48_macro_correlations.py), each matching the paper's figure with no
  pixel off by more than 2/255 (matplotlib 3.10.9). .gitignore now keeps only section_iv_a/figures/, the
  package-basket render, out.
- section_iv_a/a1_v48_macro_correlations.py draws Exhibit 5 and Exhibit 6 and computes Table 4 from one producer. Under
  a1_v50_run_corrected.py B its two checks require the values the paper prints (Table 4 on all three balance-sheet
  series to three decimals; Exhibit 5 and Exhibit 6 to two), and on the package basket its control reproduces the
  Table 4 printed before the basket correction. Both runs ship with their JSON.
- section_iv_a/a1_quadrivariate_lag_sweep.py gives Appendix D's crypto-cycle controls across lags 6, 8, 10 and 12,
  counting only cells with adequate residuals, on the corrected basket: with log Bitcoin p = 0.006, 0.080, 0.077 and
  0.279, with log Ethereum p = 0.235, 0.416, 0.116 and 0.276, and Exhibit 20's systems across the same lags.
  section_iv_a/a1_btc_boundary_settle.py settles the two Bitcoin cells at lags 8 and 10 on the package basket with
  12,000 draws under two seeds each (about 0.055, as Appendix D prints).
- New folder section_iv_c/: a1_v48_multichain_shares.py, the source of Table G1 and of the multi-chain tier shares in
  Sections IV.C and V (its checks first prove that the Tron and Solana Tier 3 volumes are allocations of an Artemis
  aggregate and that the original registries reproduce the figures printed before the refresh), with the two Dune
  captures of May 22, 2026 it needs; and a1_exhibit13_3panel_figure_generator.py, which draws Exhibit 13 to match the
  paper's figure. Both read the package's own data otherwise.
- The Table 4 note's figures have producers too. section_iv_a/a1_v50_run_corrected.py gains mode C (USDT before June
  2020 taken from Coin Metrics community supply on the Omni, Ethereum and Tron layers), under which
  a1_v48_macro_correlations.py --basket C reproduces the note's pre-COVID row (-0.950, -0.446 and +0.198), and
  section_iv_a/a1_v50_usdt_coverage.py reproduces its coverage figures (about 1, 67 and 90 percent). Coin Metrics
  community data is offered under Coin Metrics' own terms, so the series are not redistributed here:
  section_iv_a/README.md gives the community API request that fetches them, and both runs' outputs ship.

## Table C1's FRED Rows

- data/raw/DGS2_fred_source.csv ships the two-year Treasury yield over the primary sample, as FRED's public CSV export
  returns it (749 observations). The paper's Data Sources section and its Table C1 list DGS2, and no file in this folder
  carried it. No result in the paper uses it.
- scripts/a1_fred_frequency_and_counts.py gives the table's first three FRED rows, the eight macro series: FRED's own
  frequency label, and the primary-sample count (1,096 for DFF, 749 for DGS2 and DGS10, 748 for SOFR and RRPONTSYD, and
  157 for WSHOSHO, WALCL and WSHOMCB). It also checks the DGS2 file against FRED's API: no observation differs.
- scripts/a1_extended_sample_composition.py gives the other three from data/raw/fred_all_series.csv. The extended sample
  holds 9 series and 9,354 rows, of which 2,588 are calendar-daily, 5,547 business-daily, 1,110 weekly and 109 monthly.
  The deposit rows hold 157 weekly observations for each H.8 series, and 35 and 0 monthly for the H.6 ones.
- Both write their JSON to data/processed/, and both ship.
