# section_iv_c: the producers of the multi-chain tier shares and of Exhibit 13

The paper's Section IV.C (control layer dynamics), Section V and Appendix G print the tier shares of the Tron and
Solana gateway layers on the registries refreshed on May 22, 2026, and Section IV.C.2 prints Exhibit 13, the SVB
crisis in three panels. This folder carries their producers, the two Dune captures the refreshed registries need beyond
the package's own data, and each run's output.

## Run

```
cd section_iv_c
python3 a1_v48_multichain_shares.py               # writes multichain_shares.json
python3 a1_exhibit13_3panel_figure_generator.py   # writes figures/exhibit13.png
```

Each `*_run.txt` is the run's stdout and stderr with `EXIT=` appended. The runs committed here used Python 3.11,
numpy 2.4.6, pandas 3.0.5 and matplotlib 3.10.9; figures/exhibit13.png matches the paper's Exhibit 13 with no pixel off
by more than 2/255.

## What each output owns

| Output | Producer | The paper prints |
|---|---|---|
| `multichain_shares.json` | `a1_v48_multichain_shares.py` | Table G1: Tron's measured gateway volume of $3,002 billion all Tier 2 (Binance $1,750 billion, Tether $481 billion, Bybit $372 billion, OKX $279 billion, Gate $120 billion), and the SunSwap and JustLend allocations of $836 billion, 22 percent of $3,838 billion if counted; Solana's Tier 1 share of 18 percent with Circle's proxy volume; the allocation note (5 percent of $16.7 trillion of Artemis-measured Tron volume); the original registry's 58 percent Tier 3; the Ethereum tier shares (43.5, 53.4 and 3.1 percent); the entity HHI pooled across Ethereum, Solana and Tron (about 2,500; 2,502 here) against 2,430 for Ethereum alone |
| `figures/exhibit13.png` | `a1_exhibit13_3panel_figure_generator.py` | Exhibit 13, whose middle panel shows the USDC redemption of about $5.1 billion over March 10 to 15, 2023 |

`a1_v48_multichain_shares.py` first proves that the Tron and Solana Tier 3 volumes in the package are allocations of
an Artemis aggregate, not measurements (check A), and that the original registries reproduce the figures printed
before the refresh (checks B and C: $1,434 billion, 58.3 and 41.7 percent; Solana 11 percent), before it prints the
refreshed shares.

## Inputs in this folder

- `data/dune_2026-05-22_panel_bc/05_solana_cex_volume_expanded_2023-02_to_2026-01.json`: Dune query 7561298, monthly
  Solana gateway volume by exchange, February 2023 to January 2026, captured May 22, 2026.
- `data/dune_2026-05-22_panel_bc/06_tron_top20_volume_2023-02_to_2026-01.json`: Dune query 7561304, the 20 USDT-Tron
  wallets with the most transfer volume over the same window, captured May 22, 2026.

The other inputs are the package's own `data/raw/` files: `dune_tron_gateway.csv`, `dune_solana_gateway.csv`,
`artemis_tron_categories.csv`, `artemis_sol_categories.csv`, `dune_eth_daily_expanded_v2.csv` and
`../data/processed/exhibit_B_funding_stress_daily_upgraded.csv`.
