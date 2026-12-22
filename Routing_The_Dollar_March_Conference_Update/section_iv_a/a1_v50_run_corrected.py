#!/usr/bin/env python3
"""Run a Section IV.A producer with the stablecoin basket corrected in memory.

WHY THIS EXISTS. The package's stablecoin dataset maps DefiLlama stablecoin id 3 (TerraUSD) to the column
DAI_mcap and id 5 (Dai) to TUSD_mcap, and omits TrueUSD (id 7) (config/settings.py STABLECOIN_IDS_DEFILLAMA).
The paper's Section III.C discloses this and reports the results it names on the corrected basket (Dai as DAI,
TrueUSD as TUSD, TerraUSD excluded). Every corrected-basket number in this folder comes from running a producer
under this wrapper; the package's main pipeline stays on its committed basket.

Usage: python3 -I a1_v50_run_corrected.py <MODE> <producer.py> [producer args]
  MODE = orig : no change (control; must reproduce the producer's package-basket run)
  MODE = B    : DAI_mcap (TerraUSD) removed from total_supply; DAI_mcap := package TUSD_mcap (Dai);
                TUSD_mcap := DefiLlama id 7 (TrueUSD), forward-filled at most 3 days as the package
                does, and added to total_supply.
  MODE = C    : MODE B, then USDT before 2020-06-01 replaced by Coin Metrics community SplyCur (usdt_omni +
                usdt_eth + usdt_trx) in USDT_mcap and total_supply, on dates where Coin Metrics has a value and the
                package total is present: the Table 4 note's sensitivity only, since SplyCur includes treasury-held
                tokens. It needs data/coinmetrics_usdt_{omni,eth,trx}_2026-10-19.json, which this package does not
                redistribute (README.md, Inputs, says how to fetch them).
Detection: any DataFrame read through pandas.read_csv whose columns include DAI_mcap, TUSD_mcap,
FDUSD_mcap and total_supply (the 10-token schema). The 18-token file has no TUSD_mcap and is untouched.
The count of corrected frames is printed to stderr; a corrected-basket run that reports [] corrected
nothing and must not be used. The wrapper sets A1_BASKET=<MODE> in the environment, and the producers in
this folder name a MODE B output with a _B suffix (for example a1_multiverse_B.json) and a MODE C output with _C.

INPUT. data/defillama_stablecoin7_trueusd_2026-10-19.json, a byte copy of
https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=7 retrieved 2026-10-19.
Note: a producer that pins a package-basket value (for example the positive control of
a1_v48_onrrp_levels_null.py, 46.22) fails that pin under MODE B by design.
"""
import json, os, runpy, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TUSD_JSON = os.path.join(HERE, "data", "defillama_stablecoin7_trueusd_2026-10-19.json")
MODE, script = sys.argv[1], os.path.abspath(sys.argv[2])
if MODE not in ("orig", "B", "C"):
    raise SystemExit(f"unknown MODE {MODE!r}; use orig, B or C")
sys.argv = [script] + sys.argv[3:]
_orig = pd.read_csv
TUSD = pd.Series({pd.Timestamp(int(d["date"]), unit="s").normalize(): (d.get("totalCirculating") or {}).get("peggedUSD")
                  for d in json.load(open(TUSD_JSON))}).sort_index()
HITS = []


def cm(a):
    """Coin Metrics SplyCur for one USDT layer (MODE C only)."""
    path = os.path.join(HERE, "data", f"coinmetrics_usdt_{a}_2026-10-19.json")
    if not os.path.exists(path):
        raise SystemExit(f"MODE C needs {os.path.relpath(path, HERE)}, which this package does not redistribute; "
                         "README.md (Inputs) gives the Coin Metrics community API request that fetches it")
    raw = json.load(open(path))
    return pd.Series({pd.Timestamp(x["time"][:10]): float(x["SplyCur"]) for x in raw["data"] if x.get("SplyCur")})


CMU = pd.concat([cm("omni"), cm("eth"), cm("trx")], axis=1).fillna(0).sum(axis=1) if MODE == "C" else None
C_BEFORE = pd.Timestamp("2020-06-01")
C_ROWS = []  # rows MODE C replaced, per corrected frame


def fix(df):
    cols = set(df.columns)
    if not {"DAI_mcap", "TUSD_mcap", "FDUSD_mcap", "total_supply"} <= cols:
        return df
    df = df.copy()
    idx = pd.DatetimeIndex(pd.to_datetime(df["date"] if "date" in cols else df.index))
    t = TUSD.reindex(TUSD.index.union(idx)).sort_index().ffill(limit=3).reindex(idx).values
    ust = df["DAI_mcap"].fillna(0).values
    na = df["total_supply"].isna().values
    df["total_supply"] = df["total_supply"].values - ust + pd.Series(t).fillna(0).values
    df.loc[na, "total_supply"] = float("nan")
    df["DAI_mcap"] = df["TUSD_mcap"].values
    df["TUSD_mcap"] = t
    if MODE == "C":
        cmu = CMU.reindex(idx).values
        m = np.asarray(idx < C_BEFORE) & ~np.isnan(cmu) & ~na
        ts = df["total_supply"].to_numpy(dtype=float, copy=True)
        usdt = df["USDT_mcap"].to_numpy(dtype=float, copy=True)
        ts[m] = ts[m] - np.nan_to_num(usdt[m]) + cmu[m]
        usdt[m] = cmu[m]
        df["total_supply"] = ts
        df["USDT_mcap"] = usdt
        C_ROWS.append(f"{int(m.sum())} ({idx[m].min().date()} to {idx[m].max().date()})" if m.any() else "0")
    HITS.append(len(df))
    return df


def read_csv(*a, **k):
    df = _orig(*a, **k)
    return fix(df) if MODE in ("B", "C") else df


pd.read_csv = read_csv
os.environ["A1_BASKET"] = MODE
try:
    runpy.run_path(script, run_name="__main__")
finally:
    extra = f" usdt_rows_replaced_before_{C_BEFORE.date()}={C_ROWS}" if MODE == "C" else ""
    print(f"[a1_v50_run_corrected] mode={MODE} corrected_frames={HITS}{extra}", file=sys.stderr)
