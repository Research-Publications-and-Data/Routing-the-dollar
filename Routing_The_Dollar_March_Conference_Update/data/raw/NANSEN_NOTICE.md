# Nansen Data Licensing Notice

This replication package uses blockchain counterparty data collected via [Nansen](https://www.nansen.ai/) under a commercial API license. `scripts/nansen_collector_v4.py` calls three Nansen endpoints: `profiler/address/counterparties`, `profiler/address/related-wallets`, and `profiler/address/current-balance`. Under Nansen's Data Redistribution Guidelines, the first two are in the ATTRIBUTION-REQUIRED tier (redistribution permitted with clear attribution to Nansen); the third has no redistribution restriction. None of the three is the PROHIBITED `address/labels` endpoint.

## What is included

- **`data/processed/gateway_network_expanded.csv`**: 1,092 gateway-to-counterparty interaction rows across 15 gateways and 1,006 distinct counterparty addresses, with volume, interaction-count, and transfer-count fields for every row. This is the raw counterparties/related-wallets extract, redistributed with attribution per the Guidelines' attribution-required tier.
- **Real Nansen entity labels** for counterparties the manuscript itself names: Wintermute, Binance, OKX, Coinbase, Circle, Kraken, BingX, Coins.ph, Gate.io, Tether, Uniswap, Curve, Bybit, Crypto.com, Bitfinex, Gemini, KuCoin, Cumberland, Jump Trading, Galaxy Digital, B2C2, HTX, and Aave.
- **Entity-class labels** (`issuer`, `exchange`, `market maker`, `contract`, or `individual`) for every other counterparty with a Nansen-supplied label, replacing Nansen's brand-specific attribution with the coarse category. `individual` covers retail-wallet behavioural or social tags (e.g. Nansen's own "High Balance"/"Millionaire" wallet-archetype labels, ENS names, Farcaster handles) that are not an institutional entity in any of the other four senses.
- **Aggregated gateway-level statistics** in `data/processed/` derived from the above.

## What is NOT included

- **Raw Nansen brand-specific entity labels** for any counterparty the manuscript does not itself name by real name. These are replaced by entity class in the committed CSV (see above); the underlying label-to-address mapping beyond what is listed here is not redistributed.
- **The monthly dyad-panel aggregates** (the 15-gateway, 35-month, 3,804-dyad counterparty panel behind Table 5's concentration figures) are not committed in this package and require a Nansen subscription to reproduce.

## How to reproduce

1. Obtain a Nansen API key at https://www.nansen.ai/
2. Run `scripts/nansen_collector_v4.py` with your API key to collect the raw counterparty and related-wallets data
3. The pipeline scripts aggregate the raw data into the processed statistics used in the paper

## Specific paper claims backed by Nansen data

- 15 gateways, 35 months, 3,804 dyads (Section 4.3): the dyad-panel aggregate itself is not committed (see above); reproducing it requires a Nansen subscription.
- Wintermute market-maker share: 1.4% to 19.9% (Table 5): same as above.
- Cross-gateway counterparty decline: 5.8% to 2.6% (Table 5): same as above.
- Network topology exhibits (Exhibits 14 to 16).

## Revision 2026-09-20

HTX was added to the named-counterparty list above and four HTX labels in
`data/processed/gateway_network_expanded.csv` were restored from entity class to their real Nansen
labels. The manuscript names HTX seven times, including its own row in the Table 2a gateway
universe, so the rule stated above always covered it; the omission was in this list, and the
redaction pass reduced four of the five HTX rows as a result. The fifth survived only because its
label also contained "Binance", which was on the list, so the matching was by substring rather than
by entity. No other label changed and no reported figure is affected.

## Attribution

Nansen. "Blockchain Analytics Platform." https://www.nansen.ai/. Data redistributed under Nansen's Data Redistribution Guidelines (attribution-required tier). Accessed 2023 to 2026.
