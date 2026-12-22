# section_iv_a: the producers of the numbers Section IV.A prints

The paper's Section IV.A (the balance-sheet cointegration result, its robustness, and the yield-spread channel) was
re-estimated after this package was first published: on securities held outright, under a conditional null whose size
is 0.05 by construction, and, where Section III.C says so, on the corrected stablecoin basket. This folder carries the
scripts that produce those numbers, the inputs they need beyond the package's own data, and each run's output, so every
number the section prints can be regenerated from the package.

Each script reads the package's own `data/raw/fred_wide.csv` and `data/processed/unified_extended_dataset.csv`, plus the
caches in this folder. Each `*_run.txt` is the run's stdout and stderr with `EXIT=` appended; each `.json` is the record
a replication audit can read.

## The corrected basket

The package's stablecoin dataset maps DefiLlama id 3 (TerraUSD) to `DAI_mcap` and id 5 (Dai) to `TUSD_mcap`, and omits
TrueUSD (id 7). Section III.C discloses this. The package's main pipeline stays on that committed basket.
`a1_v50_run_corrected.py B <script>` runs a script with the basket corrected in memory (Dai as DAI, TrueUSD as TUSD from
`data/defillama_stablecoin7_trueusd_2026-10-19.json`, TerraUSD excluded) and names its output `*_B.json`.
`a1_v50_run_corrected.py orig <script>` changes nothing.

## Run

```
cd section_iv_a
python3 robustness_variants.py                                                # package basket
python3 a1_balance_sheet_kurtosis.py
python3 a1_walcl_core_reestimation.py
python3 a1_walcl_robustness_reestimation.py
python3 a1_money_market_granger.py
python3 a1_gregory_hansen.py
python3 a1_null_calibration.py --draws 200                                    # also the default 15-draw screen
python3 -I a1_v50_run_corrected.py B weakexog_vs_exclusion.py .. . weak_exogeneity_B.json   # corrected basket
python3 -I a1_v50_run_corrected.py B a1_v48_onrrp_levels_null.py --basket B
python3 -I a1_v50_run_corrected.py B a1_quadrivariate_conditional_null.py
python3 -I a1_v50_run_corrected.py B a1_regenerate_exhibits.py                # after the line above: it reads its JSON
python3 -I a1_v50_run_corrected.py B a1_multiverse_specification_grid.py
python3 -I a1_v50_run_corrected.py B a1_verify_aggregate_block_bootstrap.py
python3 -I a1_v50_run_corrected.py B a1_det_order_draw_designs.py
python3 -I a1_v50_run_corrected.py B a1_v48_macro_correlations.py --basket B --fig-dir figures_B   # Exhibits 5, 6, Table 4
python3 a1_v48_macro_correlations.py                                         # package basket (control)
python3 -I a1_v50_run_corrected.py B a1_quadrivariate_lag_sweep.py           # Appendix D, about 20 minutes
python3 a1_btc_boundary_settle.py                                            # Appendix D, earlier basket
python3 -I a1_v50_run_corrected.py C a1_v48_macro_correlations.py --basket C  # Table 4 note (Coin Metrics series)
python3 -I a1_v50_usdt_coverage.py                                         # Table 4 note (Coin Metrics series)
cd ../scripts && python3 a1_conditional_null.py && python3 17_yield_spread_robustness.py
```

The Monte Carlo scripts fix their seeds. The runs committed here (Python 3, numpy 2.4.3, scipy 1.17.1, pandas 3.0.1,
statsmodels 0.14.6) reproduce every p-value and every printed statistic of the original research runs; trace statistics
and critical values in the JSON differ from those runs only in the last floating-point digits (1e-12 or smaller,
relative), and the numerical-control columns (`eigctrl`, `ll(closed-num)`, a reconstruction difference near 1e-15) vary
with the BLAS build in the same way.

## What each output owns

| Output | Producer | Section IV.A prints |
|---|---|---|
| `weak_exogeneity_B.json` | `weakexog_vs_exclusion.py`, corrected basket | Table 3 (alpha, SE, t and p by variable; beta[supply] -0.621); the alpha = 0 LR tests on securities held outright (LR 15.13, 0.11, 0.14; p 0.74, 0.71, and p >= 0.32 at lags 10 and 12 and with no deterministic term); the headline trace 46.01 |
| `onrrp_levels_null_B.json` | `a1_v48_onrrp_levels_null.py --basket B` | ON RRP in levels (trace 44.77, p 0.087 at the headline lag; 0.033, 0.044, 0.0005, 0.031 across lags); the log lag grid (0.031, 0.008, 0.082, 0.110); the regime split on securities held outright (0.031, 0.048, interval 0.039 to 0.057) |
| `a1_quadrivariate_conditional_null_B.json` | `a1_quadrivariate_conditional_null.py`, corrected basket | Exhibit 20 under the conditional null: SOFR 0.012, federal funds 0.017, dollar index 0.035, VIX 0.061, 10-year yield 0.058 |
| `a1_multiverse_B.json` | `a1_multiverse_specification_grid.py`, corrected basket | the specification grid's measured sizes (up to 1.000); total assets 0.15, securities held outright 0.025, Treasuries 0.011 |
| `a1_verify_aggregate_block_bootstrap_B.json` | `a1_verify_aggregate_block_bootstrap.py`, corrected basket | the aggregate under the block bootstrap (0.032, interval 0.027 to 0.036), i.i.d. 0.027, Gaussian 0.032 |
| `a1_regenerated_exhibits_B.json` | `a1_regenerate_exhibits.py`, corrected basket | the headline system's largest companion root (1.0048); its figures are `figures_B/exhibit01.png`, `exhibit02.png`, `exhibit03.png` and `exhibit20.png`, the paper's Exhibits 1, 2, 3 and 20 |
| `a1_det_order_draw_designs_B.json` | `a1_det_order_draw_designs.py`, corrected basket | no deterministic term, p 0.06 to 0.42 across draw designs; linear trend, p 0.15 |
| `a1_walcl_reestimation.json` | `a1_walcl_core_reestimation.py`, package basket | the bivariate Engle-Granger tests (tau -2.92, p 0.13; tau -1.12, p 0.88) and the mortgage-backed-securities system's largest companion root (1.0228). Read its retraction note: its sized p-values on WALCL and ON RRP levels systems are void, and the section prints none of them |
| `a1_walcl_robustness.json` | `a1_walcl_robustness_reestimation.py`, package basket | the March 2023 weekly jump in total assets (0.297 trillion); the same retraction note applies |
| `a1_balance_sheet_kurtosis.json` | `a1_balance_sheet_kurtosis.py` | excess kurtosis of weekly log changes: total assets 41.6, securities held outright 0.02 |
| `a1_money_market_granger.json` | `a1_money_market_granger.py` | the money-market Granger tests: ON RRP to supply at lag 2 (F 3.91, p 0.022), supply to ON RRP at lag 5 (F 4.13, p 0.002), on weekly first differences of the daily series |
| `a1_gregory_hansen.json` | `a1_gregory_hansen.py` | the Gregory-Hansen break test, C/S model, ADF* -4.28 (critical values are tabulated in Gregory and Hansen 1996 by model and number of regressors, here 2) |
| `a1_null_calibration_200draws.json` | `a1_null_calibration.py --draws 200` | the simulate-all-three null's measured size on the ON RRP levels cells (up to 1.00), and its calibration on every other cell |
| `yield_spread_variants.json` | `robustness_variants.py` | the growth regression (coefficient -0.164, t -4.96, interaction p 0.84) and the spread's ADF (p 0.053 on 156 weeks, 0.049 on 155) |
| `../scripts/a1_conditional_null.json` | `../scripts/a1_conditional_null.py`, package basket | the mortgage-backed-securities sub-portfolio: validity check 0.038, placebos 0.36 and 0.39, seeds and lags 0.036 to 0.043, block design 0.058, regime split 0.051 and 0.049 |
| `../data/processed/yield_spread_correlation.json` | `../scripts/17_yield_spread_robustness.py` | the correlation of the Aave and Compound spreads (r = 0.76) |
| `macro_correlations_B.json` | `a1_v48_macro_correlations.py --basket B --fig-dir figures_B`, corrected basket | Exhibit 5 (supply against the fed funds rate -0.88, SOFR -0.86, ON RRP -0.74, securities held outright -0.87, total assets -0.87, MBS -0.95), Exhibit 6 (the 180-day window's mean -0.94 after the first cut) and Table 4 by regime on all three balance-sheet series; its figures are `figures_B/exhibit05.png` and `exhibit06.png`, the paper's Exhibits 5 and 6 |
| `macro_correlations.json` | `a1_v48_macro_correlations.py`, package basket | the control: the Table 4 printed before the basket correction reproduces on WSHOMCB |
| `a1_quadrivariate_lag_sweep_B.json` | `a1_quadrivariate_lag_sweep.py`, corrected basket | Appendix D's crypto-cycle controls across lags 6, 8, 10 and 12 with the adequacy filter (log Bitcoin p 0.006, 0.080, 0.077, 0.279; log Ethereum 0.235, 0.416, 0.116, 0.276), and Exhibit 20's systems across the same lags |
| `a1_btc_boundary_settle_run.txt` | `a1_btc_boundary_settle.py`, package basket | Appendix D's two boundary cells on the earlier basket: log Bitcoin at lags 8 and 10, about 0.055 on 12,000 draws under two seeds each |
| `macro_correlations_C.json` | `a1_v48_macro_correlations.py --basket C`, under mode C | the Table 4 note: with Coin Metrics USDT supply before June 2020 the pre-COVID row moves to -0.950, -0.446 and +0.198, and the COVID QE and full-sample rows change by at most 0.006 |
| `usdt_coverage.json` | `a1_v50_usdt_coverage.py` | the Table 4 note's coverage: about 1 percent of Tether's issued supply in January 2019, about 67 percent at the end of 2019, roughly 90 percent or more from May 2020 |

## Inputs in this folder

- `data/defillama_stablecoin7_trueusd_2026-10-19.json`: a byte copy of
  https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=7 (TrueUSD), retrieved 2026-10-19.
- `WSHOSHO.csv`, `TREAST.csv`, `walcl_fred.csv`, `dtwexbgs_fred.csv`, `vixcls_fred.csv`: FRED series (securities held
  outright, Treasuries held outright, total assets, the broad dollar index, the VIX).
- `btc_eth_weekly.csv`: the same file as `../scripts/btc_eth_weekly.csv`.
- `data/coinmetrics_usdt_{omni,eth,trx}_2026-10-19.json` are NOT shipped: Coin Metrics community data is offered
  under Coin Metrics' own terms, so the package does not redistribute it. Mode C of the wrapper and
  `a1_v50_usdt_coverage.py` need them. Fetch each layer from the Coin Metrics community API v4 and save the response
  body under that name in `data/`, for example
  `https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=usdt_omni&metrics=CapMrktCurUSD,SplyCur&frequency=1d&start_time=2019-01-01&end_time=2021-01-01&page_size=10000`
  (and the same with usdt_eth and usdt_trx). The committed runs read the copies retrieved 2026-10-19 (SHA-256 prefixes:
  usdt_omni 494c3131c820, usdt_eth 49517cfd0f0e, usdt_trx d888450af671).
