"""Yield-spread Granger causality: the Aave V3 and Compound V3 USDC spreads against weekly stablecoin supply growth.

Tests whether the T-bill-minus-DeFi yield spread Granger-causes weekly stablecoin supply growth, on the weekly series that
build_exhibit4_data.py builds (the ten-token package basket of Section III.C, weekly percent change in supply, 155 weeks from
February 2023 to January 2026), once for the Aave V3 USDC lending rate and once for the Compound V3 USDC base lending rate.

Values the revised manuscript prints (Section IV.A.1, "Yield spread channel", and its footnote):
  Aave V3 spread to supply growth, lag 1:   F = 11.30, p = 0.001
  supply growth to Aave V3 spread, lag 2:   F = 9.40
  Compound V3 spread to supply growth, lag 1:   F = 8.61, p = 0.004
  correlation of the two spreads:           r = 0.76

Outputs:
  data/processed/yield_spread_robustness.csv   Granger F-stats at lags 1 to 4, both directions, for each spread
                                               (column spread_source: aave_v3 rows first, then compound_v3)
  data/processed/yield_spread_correlation.json the correlation of the Aave V3 and Compound V3 spreads over the same weeks

Data:
  data/processed/exhibit4_yield_spread_weekly.csv   Aave spread + supply_growth (written by build_exhibit4_data.py)
  data/raw/dtb3_daily.csv                           FRED DTB3, the T-bill leg of the Compound spread
  data/raw/compound_v3_usdc_daily.csv               DefiLlama yields API, Compound V3 USDC (Ethereum) pool
                                                    7da72d09-56ca-4ec5-a45f-59114353e487; supply_rate is the base rate (apyBase),
                                                    the lending rate; the apy column adds COMP incentive rewards
"""
import json
import pandas as pd
import numpy as np
import warnings
import sys
from pathlib import Path

warnings.filterwarnings("ignore")

from statsmodels.tsa.stattools import grangercausalitytests

ROOT = Path(__file__).resolve().parent.parent
DATA_PROC = ROOT / "data" / "processed"
DATA_RAW = ROOT / "data" / "raw"

MAX_LAG = 4
TOLERANCE = 0.05
# Values the revised manuscript prints, checked below: (label, spread source, direction, lag, F)
PAPER = [
    ("Aave spread to growth, lag 1", "aave_v3", "spread_to_growth", 1, 11.30),
    ("growth to Aave spread, lag 2", "aave_v3", "reverse", 2, 9.40),
    ("Compound spread to growth, lag 1", "compound_v3", "spread_to_growth", 1, 8.61),
]


def load_compound_spread(index):
    """Weekly (Wednesday) T-bill minus Compound V3 USDC base rate, as build_exhibit4_data.py builds the Aave spread."""
    dtb3 = pd.read_csv(DATA_RAW / "dtb3_daily.csv")
    dtb3.columns = ["date", "DTB3"]
    dtb3["date"] = pd.to_datetime(dtb3["date"])
    dtb3 = dtb3.set_index("date").sort_index()["DTB3"].pipe(pd.to_numeric, errors="coerce").ffill()
    comp = pd.read_csv(DATA_RAW / "compound_v3_usdc_daily.csv", parse_dates=["date"]).set_index("date").sort_index()["supply_rate"]
    spread = (dtb3.asfreq("D").ffill() - comp).dropna().resample("W-WED").last()
    return spread.reindex(index)


def granger_rows(growth, spread, source):
    """Granger F-stats at lags 1 to MAX_LAG in both directions for one spread."""
    rows = []
    for direction, data in (("spread_to_growth", np.column_stack([growth, spread])),   # Y first, X second
                            ("reverse", np.column_stack([spread, growth]))):
        gc = grangercausalitytests(data, maxlag=MAX_LAG, verbose=False)
        for lag in range(1, MAX_LAG + 1):
            f_stat = gc[lag][0]["ssr_ftest"][0]
            p_val = gc[lag][0]["ssr_ftest"][1]
            sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else ""
            rows.append({
                "lag": lag,
                "F_stat": round(float(f_stat), 2),
                "p_value": round(float(p_val), 6),
                "significant_5pct": p_val < 0.05,
                "direction": direction,
                "spread_source": source,
            })
            print(f"    {direction:17s} lag {lag}: F = {f_stat:.2f}, p = {p_val:.6f} {sig}")
    return rows


def main():
    print("=" * 60)
    print("YIELD-SPREAD GRANGER CAUSALITY")
    print("=" * 60)

    path = DATA_PROC / "exhibit4_yield_spread_weekly.csv"
    if not path.exists():
        print(f"  ERROR: {path} not found")
        print("  Run build_exhibit4_data.py first.")
        sys.exit(1)
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    print(f"  Loaded: {len(df)} weeks, columns: {list(df.columns)}")
    if "spread" not in df.columns or "supply_growth" not in df.columns:
        print("  ERROR: Expected columns 'spread' and 'supply_growth'")
        print(f"  Got: {list(df.columns)}")
        sys.exit(1)
    df = df.dropna()
    print(f"  Clean sample: {len(df)} weeks, {df.index[0].date()} to {df.index[-1].date()}")

    results = []
    print("\n  Aave V3 USDC spread (T-bill minus Aave V3 USDC rate)")
    try:
        results += granger_rows(df["supply_growth"].values, df["spread"].values, "aave_v3")
    except Exception as e:
        print(f"  ERROR in Granger test: {e}")
        sys.exit(1)

    print("\n  Compound V3 USDC spread (T-bill minus Compound V3 USDC base rate)")
    comp_spread = load_compound_spread(df.index)
    if comp_spread.isna().any():
        print(f"  ERROR: Compound spread is missing for {int(comp_spread.isna().sum())} of the {len(df)} weeks")
        sys.exit(1)
    try:
        results += granger_rows(df["supply_growth"].values, comp_spread.values, "compound_v3")
    except Exception as e:
        print(f"  ERROR in Granger test: {e}")
        sys.exit(1)
    r_spreads = float(np.corrcoef(df["spread"].values, comp_spread.values)[0, 1])
    print(f"\n  Correlation of the Aave and Compound spreads: r = {r_spreads:.2f}   (paper: 0.76)")
    with open(DATA_PROC / "yield_spread_correlation.json", "w") as f:
        json.dump({"r_aave_compound_spreads": r_spreads, "weeks": len(df),
                   "start": str(df.index[0].date()), "end": str(df.index[-1].date())}, f, indent=2)
        f.write("\n")

    out = pd.DataFrame(results)
    out.to_csv(DATA_PROC / "yield_spread_robustness.csv", index=False)
    print(f"\n  Saved: {DATA_PROC / 'yield_spread_robustness.csv'}")

    print("\n  Verification against the values the revised manuscript prints:")
    all_ok = True
    for label, source, direction, lag, paper_f in PAPER:
        row = [r for r in results if r["spread_source"] == source and r["direction"] == direction and r["lag"] == lag][0]
        ok = abs(row["F_stat"] - paper_f) <= TOLERANCE
        all_ok = all_ok and ok
        print(f"    {label:34s} paper F = {paper_f:5.2f}   computed F = {row['F_stat']:5.2f}   {'CONSISTENT' if ok else 'CHECK'}")
    print("  STATUS: CONSISTENT with every printed value" if all_ok else "  STATUS: CHECK, a printed value differs from the computed one")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
