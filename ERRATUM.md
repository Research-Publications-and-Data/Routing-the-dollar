# Erratum: v42-conference, 2026-09-19

## What changed

Two files in this package were replaced on 2026-09-19:

1. `regulating_routers_v42/data/processed/gateway_network_expanded.csv`
2. `regulating_routers_v42/data/raw/NANSEN_NOTICE.md`

No other file changed. No figure, statistic, or result reported in the paper changed.

## Why

The version distributed at the conference carried a licensing notice stating, under "What is NOT
included", that "Raw Nansen entity labels (address to entity mappings) are not redistributable under
the Nansen API Terms of Service" and that "Raw counterparty flow data at the address level is not
included".

Both statements were inaccurate about this package. `gateway_network_expanded.csv` carried 1,092
address-level counterparty rows, each keyed by counterparty address and each carrying Nansen's
brand-specific entity label.

The post-conference release (`v43-post-conference`) corrected this by reducing labels to coarse
entity classes for every counterparty the manuscript does not itself name, and by rewriting the
notice to describe what the package actually contains. That correction is now applied here as well.

## What was redacted

239 of the 1,092 rows carried a brand-specific label for a counterparty the manuscript does not name.
Those labels are replaced by the entity class the post-conference release assigns:

| entity class | rows |
|---|---|
| individual | 90 |
| contract | 65 |
| market maker | 43 |
| exchange | 39 |
| issuer | 2 |

The 90 `individual` rows are the reason this correction was made rather than left to the notice
alone. They bound Nansen wealth and behavioural archetype labels, at least one ENS name, and at
least one social handle to specific wallet addresses belonging to parties the paper never discusses.

The remaining 853 rows keep their real labels, covering entities the manuscript names by name.

HTX is among them. The post-conference release had class-reduced four HTX rows despite the manuscript
naming HTX seven times, including its own row in the Table 2a gateway universe; that over-redaction
is corrected here and in v43 together, so the two packages agree.

## What did not change

Every other field of every row is byte-identical to the conference distribution: the same 1,092 rows
in the same order, the same 15 source gateways, the same 1,006 counterparty addresses, and the same
interaction-count, volume, and transfer-count values. The redaction touches the `counterparty_label`
column and nothing else, so every number the paper reports from this file is unaffected and remains
reproducible from it.

## Why the tag was replaced rather than withdrawn

The published version of the paper cites
`https://github.com/Research-Publications-and-Data/Routing-the-dollar/tree/v42-conference` by name as
the replication package. Deleting the tag would leave a dangling citation in an artifact that cannot
be amended. Replacing its contents keeps the citation resolvable while removing the identity labels
that should not have shipped.

Readers wanting the complete post-conference package, including corrections to the macro exhibits and
the yield-spread source series, should use `v43-post-conference`.

## Verification

The redaction is mechanically checkable against the post-conference release:

    git show v42-conference:regulating_routers_v42/data/processed/gateway_network_expanded.csv
    git show v43-post-conference:Routing_The_Dollar_March_Conference_Update/data/processed/gateway_network_expanded.csv

The `counterparty_label` column is now identical between the two. Every other column was already
identical and remains so.
