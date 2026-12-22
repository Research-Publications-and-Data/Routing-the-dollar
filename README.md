# Routing the Dollar

**Gateway Infrastructure, Monetary Policy Transmission, and the Dollar's International Functions in Digital Markets**

Zach Zukowski, Tokenization Systems ([www.Tokenization.Systems](https://www.tokenization.systems))

Prepared for the [Fifth Conference on the International Roles of the U.S. Dollar](https://www.newyorkfed.org/research/conference/2026/international-roles-us-dollar), Board of Governors of the Federal Reserve System and Federal Reserve Bank of New York, June 2026.

---

## Paper (v51, SSRN version of record)

The current version is v51 in its 20 December 2026 revision, the version SSRN serves for [abstract 6267698](https://ssrn.com/abstract=6267698).

- [Paper (PDF)](paper/Routing_the_Dollar_v51_2026-12-20_r7.pdf)
- [Paper (DOCX)](paper/Routing_the_Dollar_v51_2026-12-20_r7.docx)
- [Markdown source, with its figures](paper/Routing_the_Dollar_v51_2026-12-20_r7.md)

The March 2026 conference version, its online supplement and the replication package as it then stood remain at the [`v42-conference`](https://github.com/Research-Publications-and-Data/Routing-the-dollar/tree/v42-conference) and [`v43-post-conference`](https://github.com/Research-Publications-and-Data/Routing-the-dollar/tree/v43-post-conference) tags. See [`paper/README.md`](paper/README.md).

## Replication Package

Code, queries, data, and reproduction instructions are in [`Routing_The_Dollar_March_Conference_Update/`](Routing_The_Dollar_March_Conference_Update/).

Data covers four chains (Ethereum, Tron, Solana, Base), 19 gateway entities (51 addresses), February 2023 through January 2026. Sources: FRED, Dune Analytics, DefiLlama, CoinGecko, Artemis, Nansen, NY Fed.

## Abstract

Dollar stablecoins extend the dollar’s exchange, store-of-value, and funding functions into blockchain markets, largely outside the Federal Reserve’s standard supervisory and reporting perimeter, though not necessarily outside all federal or state oversight. We argue the policy-relevant unit of analysis is not the token but the gateway (the issuer, exchange, or protocol that routes stablecoin value) because the same dollar token inherits different compliance, monetary, and safe-haven properties depending on which gateway processes it.

Using daily Ethereum gateway transfer volumes (19 entities, 51 addresses, 27.7 percent of USDC/USDT value), monthly counterparty networks (15 gateways, 35 months, 3,804 unique dyads), and stress-episode windows around the Silicon Valley Bank (SVB) crisis and the Binance USD (BUSD) regulatory action, we report three descriptive findings.

First, stablecoin supply co-moves with Fed balance-sheet variables in a regime-dependent way, and a Treasury bill minus on-chain lending-rate spread provides mechanism-consistent opportunity-cost evidence. We test the long-run relation under a conditional randomization null whose size is 0.05 by construction, and the choice of null is not a technical footnote here: crossing two analyst choices (the balance-sheet series and the null distribution) across two lag orders gives 32 specifications of the same statistic on the same data, of which 25 reject. The flips are not arbitrary. Cells whose measured size falls outside 0.02 to 0.10 reject 12 times in 13, against 13 in 19 for correctly sized cells, so mis-sized inference is biased toward the answer that flatters an author; asymptotic critical values have measured size ranging from 0.025 to 1.000 across the same grid, so their validity here cannot be known without measuring it. Under the conditional null, stablecoin supply cointegrates with the Federal Reserve’s securities held outright and ON RRP at two of the four lag orders with adequate residuals (trace 46.01 against a critical value of 43.3 at lag 8, p = 0.025), while Bitcoin (p = 0.81) and Ethereum (p = 0.58) do not, so the relationship is dollar-specific. The result does not hold on Fed *total* assets, for a measurable reason: total assets include lending facilities that peaked at $354 billion in March 2023, giving the series an excess kurtosis of 41.6 against 0.02 for securities held outright, and against so dynamic a regressor an unrelated random walk routinely out-scores the real dependent series. The paper’s balance-sheet variable is therefore the Federal Reserve’s securities portfolio, the programmatic object that quantitative tightening runs off, rather than balance-sheet size.

Second, that co-movement distributes unevenly across the gateway layer: institutional gateways (both regulated and offshore) share the aggregate inverse relationship with the Federal Reserve’s mortgage-backed-securities holdings while permissionless protocols trend in the opposite direction, and the routing network is concentrating; volume doubled over three years while unique counterparties declined 25 percent and cross-gateway counterparties fell from 5.8 to 2.6 percent.

Third, within the dollar-pegged settlement instruments we observe, stress behavior is gateway-contingent: gateway transfer volume routes across gateways within dollar-pegged stablecoins, and the supply data do not show where the capital leaving USDC went. The cleanest case is a pure regulatory intervention rather than a banking shock. When the NYDFS forced the BUSD wind-down with par redemption guaranteed throughout, capital moved down the control layer to a lower-scoring issuer, while Paxos’s own PYUSD grew over the same window under identical freeze capability, so the divergence tracks the gateway relationship rather than the token. The SVB episode shows the same gateway-contingency under a banking shock, with tier share recovery coinciding with the intervention sequence and the restoration of USDC convertibility, though causal attribution across intervention tools is not identified. Within the instruments we observe, fragmentation is consistent with competition and concentration within the dollar’s own gateway infrastructure; the sample does not measure substitution into non-dollar-pegged instruments. For monitoring purposes, gateway-level flow data are more informative than token-level aggregates for assessing regulatory exposure, concentration risk, and stress routing.

## Citation

> Zukowski, Zach. 2026. "Routing the Dollar: Gateway Infrastructure, Monetary Policy Transmission, and the Dollar's International Functions in Digital Markets." Working paper, v51. Available at SSRN: https://ssrn.com/abstract=6267698.

## License

Paper and text: All rights reserved.
Code and queries: [MIT License](Routing_The_Dollar_March_Conference_Update/LICENSE).
Data: See [`MANIFEST.md`](Routing_The_Dollar_March_Conference_Update/MANIFEST.md) for source-specific terms.
