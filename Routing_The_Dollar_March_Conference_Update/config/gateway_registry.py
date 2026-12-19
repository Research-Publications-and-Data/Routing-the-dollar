# config/gateway_registry.py
"""
Multi-chain expanded gateway registry for the Gateway Scope Expansion.

Each entry: entity-level canonical record with per-chain addresses.
- entity:       Canonical entity name (used for cross-chain aggregation)
- chain:        blockchain network
- address:      on-chain address (hex for EVM, base58 for Tron/Solana)
- address_type: treasury | hot_wallet | cold_storage | deposit | router | bridge | pool | aggregator
- tier:         1 (CLII > 0.75), 2 (0.30-0.75), 3 (< 0.30)
- clii:         Compliance-Linked Infrastructure Index score for the entity
- chain_modifier: multiplier for chain-specific freeze/compliance capability
- source:       provenance for the address label
"""

# ── Ethereum Gateways (Phase 1: expanded from 12 → ~35) ─────

GATEWAYS_ETHEREUM = [
    # ── Tier 1 (CLII > 0.75) ────────────────────────────────
    # Circle
    {"entity": "Circle", "chain": "ethereum", "address": "0x55FE002aefF02F77364de339a1292923A15844B8",
     "address_type": "treasury", "tier": 1, "clii": 0.92, "chain_modifier": 1.0,
     "source": "Etherscan verified, Arkham entity"},
    {"entity": "Circle", "chain": "ethereum", "address": "0x5B6122C109B78C6755486966148C1D70a50A47D7",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.92, "chain_modifier": 1.0,
     "source": "Arkham entity cluster"},
    {"entity": "Circle", "chain": "ethereum", "address": "0x0A59649758aa4d66E25f08Dd01271e891fe52199",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.92, "chain_modifier": 1.0,
     "source": "Arkham entity cluster"},
    # Coinbase
    {"entity": "Coinbase", "chain": "ethereum", "address": "0x503828976D22510aad0201ac7EC88293211D23Da",
     "address_type": "custody", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase label"},
    {"entity": "Coinbase", "chain": "ethereum", "address": "0xA9D1e08C7793af67e9d92fe308d5697FB81d3E43",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase 10"},
    {"entity": "Coinbase", "chain": "ethereum", "address": "0x71660c4005BA85c37ccec55d0C4493E66Fe775d3",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase 3"},
    {"entity": "Coinbase", "chain": "ethereum", "address": "0xddfAbCdc4D8FfC6d5beaf154f18B778f892A0740",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase 4"},
    {"entity": "Coinbase", "chain": "ethereum", "address": "0x3cD751E6b0078Be393132286c442345e68FF0aFf",
     "address_type": "cold_storage", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase 5"},
    {"entity": "Coinbase", "chain": "ethereum", "address": "0xb5d85CBf7cB3EE0D56b3bB207D5Fc4B82f43F511",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.85, "chain_modifier": 1.0,
     "source": "Etherscan Coinbase 6"},
    # Paxos
    {"entity": "Paxos", "chain": "ethereum", "address": "0xE25a329d385f77df5D4eD56265babe2b99A5436e",
     "address_type": "treasury", "tier": 1, "clii": 0.88, "chain_modifier": 1.0,
     "source": "Etherscan verified, Paxos transparency"},
    {"entity": "Paxos", "chain": "ethereum", "address": "0x36819a5B9D1DBd8B1e04a19C30A10F8d2b9CEc3f",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.88, "chain_modifier": 1.0,
     "source": "Etherscan Paxos label"},
    # Gemini
    {"entity": "Gemini", "chain": "ethereum", "address": "0xd24400ae8BfEBb18cA49Be86258a3C749cf46853",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.82, "chain_modifier": 1.0,
     "source": "Etherscan Gemini label"},
    {"entity": "Gemini", "chain": "ethereum", "address": "0x07Ee55aA48Bb72DcC6E9D78256648910De513eca",
     "address_type": "hot_wallet", "tier": 1, "clii": 0.82, "chain_modifier": 1.0,
     "source": "Etherscan Gemini 2"},
    # PayPal / PYUSD (new Tier 1 — NYDFS regulated via Paxos)
    {"entity": "PayPal", "chain": "ethereum", "address": "0x0e7EB45C8F8DA3D62627b1B16e107bBf8BcD24e6",
     "address_type": "treasury", "tier": 1, "clii": 0.88, "chain_modifier": 1.0,
     "source": "PYUSD contract deployer, Paxos-issued"},
    # BitGo
    {"entity": "BitGo", "chain": "ethereum", "address": "0x5C985E89DDe482eFE97ea9f1950aD149Eb73829B",
     "address_type": "custody", "tier": 1, "clii": 0.80, "chain_modifier": 1.0,
     "source": "Etherscan BitGo label"},

    # ── Tier 2 (CLII 0.30–0.75) ─────────────────────────────
    # Tether
    {"entity": "Tether", "chain": "ethereum", "address": "0x5754284f345afc66a98fbB0a0Afe71e0F007B949",
     "address_type": "treasury", "tier": 2, "clii": 0.45, "chain_modifier": 1.0,
     "source": "Etherscan Tether Treasury"},
    {"entity": "Tether", "chain": "ethereum", "address": "0xC6CDE7C39eB2f0F0095F41570af89eFC2C1Ea828",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.45, "chain_modifier": 1.0,
     "source": "Arkham Tether cluster"},
    # Binance
    {"entity": "Binance", "chain": "ethereum", "address": "0x28C6c06298d514Db089934071355E5743bf21d60",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 1.0,
     "source": "Etherscan Binance 14"},
    {"entity": "Binance", "chain": "ethereum", "address": "0x21a31Ee1afC51d94C2eFcCAa2092aD1028285549",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 1.0,
     "source": "Etherscan Binance 36"},
    {"entity": "Binance", "chain": "ethereum", "address": "0xDFd5293D8e347dFe59E90eFd55b2956a1343963d",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 1.0,
     "source": "Etherscan Binance 8"},
    {"entity": "Binance", "chain": "ethereum", "address": "0xF977814e90dA44bFA03b6295A0616a897441aceC",
     "address_type": "cold_storage", "tier": 2, "clii": 0.38, "chain_modifier": 1.0,
     "source": "Etherscan Binance 8 (cold)"},
    {"entity": "Binance", "chain": "ethereum", "address": "0xBE0eB53F46cd790Cd13851d5EFf43D12404d33E8",
     "address_type": "cold_storage", "tier": 2, "clii": 0.38, "chain_modifier": 1.0,
     "source": "Etherscan Binance 7"},
    # Kraken (old addresses inactive for USDC/USDT; new from Dune discovery 2026-02-13)
    {"entity": "Kraken", "chain": "ethereum", "address": "0x2910543Af39abA0Cd09dBb2D50200b3E800A63D2",
     "address_type": "cold_storage", "tier": 2, "clii": 0.58, "chain_modifier": 1.0,
     "source": "Etherscan Kraken (inactive for stablecoins)"},
    {"entity": "Kraken", "chain": "ethereum", "address": "0xDA9dfA130Df4dE4673b89022EE50ff26f6EA73Cf",
     "address_type": "cold_storage", "tier": 2, "clii": 0.58, "chain_modifier": 1.0,
     "source": "Etherscan Kraken 13 (inactive for stablecoins)"},
    {"entity": "Kraken", "chain": "ethereum", "address": "0x89e51fA8CA5D66cd220bAed62ED01e8951aa7c40",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.58, "chain_modifier": 1.0,
     "source": "Dune label discovery: Kraken 7 — $127B/yr USDC+USDT"},
    {"entity": "Kraken", "chain": "ethereum", "address": "0xae2D4617c862309A3d75A0fFB358c7a5009c673F",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.58, "chain_modifier": 1.0,
     "source": "Dune label discovery: Kraken 10 — $28.5B/yr USDC+USDT"},
    {"entity": "Kraken", "chain": "ethereum", "address": "0xC06f25517E906B7f9b4dec3c7889503bB00b3370",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.58, "chain_modifier": 1.0,
     "source": "Dune label discovery: Kraken 175 — $1.4B/yr USDC+USDT"},
    # OKX (old addresses inactive; new from Dune discovery 2026-02-13)
    {"entity": "OKX", "chain": "ethereum", "address": "0x6cC5F688a315f3dC28A7781717a9A798a59fDA7b",
     "address_type": "cold_storage", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Etherscan OKX (inactive for stablecoins)"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x236F9F97e0E62388479bf9E5BA4889e46B0273C3",
     "address_type": "cold_storage", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Etherscan OKX 2 (inactive for stablecoins)"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x5041ed759Dd4aFc3a72b8192C143F72f4724081A",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 7 — $79.2B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x7eb6c83AB7d8D9B8618c0ED973cbEF71d1921EF2",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 20 — $15.7B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x03ae1a796dfe0400439211133d065bda774b9d3e",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 81 — $12.9B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x2ce910fBba65B454bBaF6A18c952A70F3bcd8299",
     "address_type": "internal", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX Internal 1 — $11.7B/yr"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x68841a1806fF291314946EeBd0CDa8B348E73d6d",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 26 — $9.5B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x3D55CCb2A943D88d39dd2e62dAf767c69fD0179f",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 23 — $8.7B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x9e4E147d103DEf9e98462884e7CE06385f8Ac540",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 194 — $5.0B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x5f8215EE653Cb7225c741c7aA8591468D1f158b8",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 110 — $4.7B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0xEe1c6537e589a15a15f80961f5594c57bed936fB",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 78 — $1.8B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0xC68C17e6eEc0fDe3605c595C9b98DE5C1a4CC3E4",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 91 — $1.7B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0xfc99f58A8974a4bc36e60E2d490Bb8D72899ee9f",
     "address_type": "bridge", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX BridgeRouter — $1.4B/yr"},
    {"entity": "OKX", "chain": "ethereum", "address": "0x83bDf89CE9b2b587785a89603D2d451f05CF719b",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 150 — $1.3B/yr USDC+USDT"},
    {"entity": "OKX", "chain": "ethereum", "address": "0xb99cC7e10Fe0Acc68C50C7829F473d81e23249cc",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Dune label discovery: OKX 49 — $1.0B/yr USDC+USDT"},
    # Bybit (new)
    {"entity": "Bybit", "chain": "ethereum", "address": "0xf89d7b9c864f589bbF53a82105107622B35EaA40",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 1.0,
     "source": "Etherscan Bybit"},
    # Robinhood (new — US-regulated brokerage)
    {"entity": "Robinhood", "chain": "ethereum", "address": "0x40B38765696e3d5d8d9d834D8AaD4bB6e418E489",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.75, "chain_modifier": 1.0,
     "source": "Etherscan Robinhood label"},

    # ── Tier 3 (CLII < 0.30) ────────────────────────────────
    {"entity": "Uniswap V3", "chain": "ethereum", "address": "0xE592427A0AEce92De3Edee1F18E0157C05861564",
     "address_type": "router", "tier": 3, "clii": 0.15, "chain_modifier": 0.5,
     "source": "Uniswap docs, verified contract"},
    {"entity": "Uniswap Universal Router", "chain": "ethereum", "address": "0x3fC91A3afd70395Cd496C647d5a6CC9D4B2b7FAD",
     "address_type": "router", "tier": 3, "clii": 0.15, "chain_modifier": 0.5,
     "source": "Uniswap docs, verified contract"},
    {"entity": "Curve 3pool", "chain": "ethereum", "address": "0xbEbc44782C7dB0a1A60Cb6fe97d0b483032FF1C7",
     "address_type": "pool", "tier": 3, "clii": 0.12, "chain_modifier": 0.5,
     "source": "Curve docs, verified contract"},
    {"entity": "Aave V3", "chain": "ethereum", "address": "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2",
     "address_type": "pool", "tier": 3, "clii": 0.18, "chain_modifier": 0.5,
     "source": "Aave docs, verified contract"},
    {"entity": "1inch", "chain": "ethereum", "address": "0x1111111254EEB25477B68fb85Ed929f73A960582",
     "address_type": "aggregator", "tier": 3, "clii": 0.12, "chain_modifier": 0.5,
     "source": "1inch docs, verified contract"},
    {"entity": "Compound V3", "chain": "ethereum", "address": "0xc3d688B66703497DAA19211EEdff47f25384cdc3",
     "address_type": "pool", "tier": 3, "clii": 0.18, "chain_modifier": 0.5,
     "source": "Compound docs, verified contract (cUSDCv3)"},
    {"entity": "Tornado Cash", "chain": "ethereum", "address": "0xd90e2f925DA726b50C4Ed8D0Fb90Ad053324F31b",
     "address_type": "pool", "tier": 3, "clii": 0.02, "chain_modifier": 0.0,
     "source": "OFAC SDN list, verified contract"},
]

# ── Tron Gateways (Phase 2) ─────────────────────────────────

GATEWAYS_TRON = [
    # Tier 2 (dominant on Tron — no Tier 1 presence, which is a key finding)
    {"entity": "Tether", "chain": "tron", "address": "TKHuVq1oKVruCGLvqVexFs6dawKv6fQgFs",
     "address_type": "treasury", "tier": 2, "clii": 0.45, "chain_modifier": 0.7,
     "source": "Tether transparency page"},
    {"entity": "Tether", "chain": "tron", "address": "TNXoiAJ3dct8Fjg4M9fkLFh9S2v9TXc32G",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.45, "chain_modifier": 0.7,
     "source": "Tronscan Tether label"},
    {"entity": "Binance", "chain": "tron", "address": "TJDENsfBJs4RFETt1X1W8wMDc8M5XnKhCF",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 0.7,
     "source": "Tronscan Binance label"},
    {"entity": "Binance", "chain": "tron", "address": "TV6MuMXfmLbBqPZvBHdwFsDnQeVfnmiuEM",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 0.7,
     "source": "Tronscan Binance label"},
    {"entity": "OKX", "chain": "tron", "address": "TJN6WeqBjghRHCeiE3jnb7TSAB3Rmcoy7o",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 0.7,
     "source": "Tronscan OKX label"},
    {"entity": "HTX", "chain": "tron", "address": "TRD5yAQVd5DRSBGTsBjqzMtW777ZZsjHJk",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.35, "chain_modifier": 0.7,
     "source": "Tronscan HTX label"},
    {"entity": "Bybit", "chain": "tron", "address": "TLPh66vQ2QMb64rG3WEBV5qnAhefh2kcdw",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 0.7,
     "source": "Tronscan Bybit label"},
    {"entity": "Kraken", "chain": "tron", "address": "TBAo7PNyKo94YWUq1Cs2LBFxkhTgUmLzvR",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.58, "chain_modifier": 0.7,
     "source": "Tronscan Kraken label"},
    # Tier 3
    {"entity": "SunSwap", "chain": "tron", "address": "TKcEU8ekq2ZoFzLSGFYCUY6aocePBpCsRS",
     "address_type": "router", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "SunSwap V2 router, Tronscan verified"},
    {"entity": "JustLend", "chain": "tron", "address": "TX7kybeP6UwTBRHLNPYmswFESHfyjm9bAS",
     "address_type": "pool", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "JustLend USDT pool, Tronscan verified"},
]

# ── Solana Gateways (Phase 3) ───────────────────────────────

GATEWAYS_SOLANA = [
    # Tier 1 — Circle has native CCTP on Solana (unlike Tron)
    {"entity": "Circle", "chain": "solana", "address": "DcgJMCdZZQFMZ3moAjyWMGchBMze2JZVBZ7A5bAWRgji",
     "address_type": "treasury", "tier": 1, "clii": 0.92, "chain_modifier": 0.9,
     "source": "Circle CCTP Solana mint authority"},
    {"entity": "Coinbase", "chain": "solana", "address": "H8sMJSCQxfKiFTCfDR3DUMLPwcRbM61LGFJ8N4dK3WjS",
     "address_type": "custody", "tier": 1, "clii": 0.85, "chain_modifier": 0.9,
     "source": "Arkham Coinbase Solana cluster"},
    # Tier 2
    {"entity": "Tether", "chain": "solana", "address": "Q6XprfkF8RQQKoQVG33xT88H7wi8Uk1B1CC7YAs69Gi",
     "address_type": "treasury", "tier": 2, "clii": 0.45, "chain_modifier": 0.6,
     "source": "Tether transparency page"},
    {"entity": "Binance", "chain": "solana", "address": "5tzFkiKscXHK5ZXCGbXZxdw7gTjjD1mBwuoFbhUvuAi9",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.38, "chain_modifier": 0.6,
     "source": "Arkham Binance Solana"},
    {"entity": "Kraken", "chain": "solana", "address": "FWznbcNXWQuHTawe9RxvQ2LdCENssh12dsznf4RiWB5o",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.58, "chain_modifier": 0.6,
     "source": "Arkham Kraken Solana"},
    {"entity": "OKX", "chain": "solana", "address": "5VCwKtCXgCDuQosQDbo8VKUvTen5tYtEqpNqkzfbqME2",
     "address_type": "hot_wallet", "tier": 2, "clii": 0.40, "chain_modifier": 0.6,
     "source": "Arkham OKX Solana"},
    # Tier 3 — DeFi protocols
    {"entity": "Jupiter", "chain": "solana", "address": "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4",
     "address_type": "aggregator", "tier": 3, "clii": 0.12, "chain_modifier": 0.3,
     "source": "Jupiter program ID, verified"},
    {"entity": "Raydium", "chain": "solana", "address": "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8",
     "address_type": "router", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "Raydium AMM program, verified"},
    {"entity": "Orca", "chain": "solana", "address": "whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc",
     "address_type": "pool", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "Orca Whirlpools program, verified"},
]

# ── Base / L2 Gateways (Phase 4) ────────────────────────────

GATEWAYS_BASE = [
    # Tier 1 — Coinbase's L2 inherits Tier 1 compliance
    {"entity": "Coinbase (Base Bridge)", "chain": "base", "address": "0x3154Cf16ccdb4C6d922629664174b904d80F2C35",
     "address_type": "bridge", "tier": 1, "clii": 0.85, "chain_modifier": 0.8,
     "source": "Base bridge contract, Etherscan verified"},
    # Tier 3
    {"entity": "Aerodrome", "chain": "base", "address": "0xcF77a3Ba9A5CA399B7c97c74d54e5b1Beb874E43",
     "address_type": "router", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "Aerodrome Finance router, verified"},
]

GATEWAYS_ARBITRUM = [
    {"entity": "Arbitrum Bridge", "chain": "arbitrum", "address": "0x8315177aB297bA92A06054cE80a67Ed4DBd7ed3a",
     "address_type": "bridge", "tier": 2, "clii": 0.50, "chain_modifier": 0.7,
     "source": "Arbitrum bridge contract, Etherscan verified"},
    {"entity": "GMX", "chain": "arbitrum", "address": "0xaBBc5F99639c9B6bCb58544ddf04EFA6802F4064",
     "address_type": "router", "tier": 3, "clii": 0.10, "chain_modifier": 0.3,
     "source": "GMX router, verified contract"},
]

# ── Unified Registry ─────────────────────────────────────────

ALL_GATEWAYS = (
    GATEWAYS_ETHEREUM
    + GATEWAYS_TRON
    + GATEWAYS_SOLANA
    + GATEWAYS_BASE
    + GATEWAYS_ARBITRUM
)

def get_gateways_by_chain(chain):
    return [g for g in ALL_GATEWAYS if g["chain"] == chain]

def get_entity_addresses(entity, chain=None):
    return [g for g in ALL_GATEWAYS
            if g["entity"] == entity and (chain is None or g["chain"] == chain)]

def get_unique_entities():
    return sorted(set(g["entity"] for g in ALL_GATEWAYS))

def get_chain_summary():
    chains = {}
    for g in ALL_GATEWAYS:
        c = g["chain"]
        if c not in chains:
            chains[c] = {"tier1": 0, "tier2": 0, "tier3": 0, "total": 0}
        chains[c][f"tier{g['tier']}"] += 1
        chains[c]["total"] += 1
    return chains

# ── Token Contracts Per Chain ────────────────────────────────

STABLECOIN_CONTRACTS = {
    "ethereum": {
        "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    },
    "tron": {
        "USDT": "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t",
    },
    "solana": {
        "USDC": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "USDT": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
    },
    "base": {
        "USDC": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        "USDbC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
    },
    "arbitrum": {
        "USDC": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
        "USDT": "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
    },
}
