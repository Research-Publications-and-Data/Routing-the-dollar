#!/usr/bin/env python3
"""A1 Appendix D: the two boundary cells of the Bitcoin control on the package's committed basket.

With log Bitcoin added to the trivariate system, the cells at lags 8 and 10 sat near the 5 percent boundary on the
stablecoin basket the package's main pipeline uses (an independent 1,800-draw sweep gave 0.047 and 0.049, a first
pass 0.065 and 0.059), which Monte Carlo error at those draw counts cannot separate from 0.05. This settles them with
12,000 draws under two seeds each, under the same conditional null as a1_quadrivariate_lag_sweep.py, and prints each
p-value with its Monte Carlo 95 percent interval. Appendix D reports the result (p = 0.055) beside the corrected-basket
sweep, on which the two cells are not at the boundary.

Reads the package's own data files and the caches committed beside this script. Run it without the wrapper:
    python3 a1_btc_boundary_settle.py
"""
import pandas as pd, numpy as np, warnings, io; warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen
import os; E=os.path.dirname(os.path.abspath(__file__))
g=lambda p: io.StringIO(open(os.path.join(os.path.dirname(E),p)).read())  # the package's own data files (this folder's parent)
fred=pd.read_csv(g("data/raw/fred_wide.csv"),index_col=0,parse_dates=True)
sc=pd.read_csv(g("data/processed/unified_extended_dataset.csv"),index_col=0,parse_dates=True)
m=fred[["WSHOMCB","RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]),how="inner").dropna(subset=["WSHOMCB"])
m["RRPONTSYD"]=m["RRPONTSYD"].ffill()
b=m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
d0=pd.read_csv(f"{E}/WSHOSHO.csv",parse_dates=["observation_date"]).set_index("observation_date")["WSHOSHO"]
b["WSHOSHO"]=pd.to_numeric(d0,errors="coerce").resample("W-WED").last().reindex(b.index)
ce=pd.read_csv(f"{E}/btc_eth_weekly.csv",index_col=0,parse_dates=True)
b["BTC"]=ce["BTC"].resample("W-WED").last().ffill().reindex(b.index)
b=b.dropna(); T=len(b)
X=[np.log(b.WSHOSHO.values),np.log(b.RRPONTSYD.values),np.log(b.BTC.values)]
dep=np.log(b.total_supply.values); d=np.diff(dep); mu,sd=d.mean(),d.std(ddof=1)
print("SETTLING THE TWO BOUNDARY CELLS: + log BTC at lags 8 and 10, 12000 draws, two seeds each.")
print("An independent 1,800-draw sweep gave 0.047 and 0.049 (rejects); a first pass gave 0.065 and 0.059 (does not).")
print("Both sit inside Monte Carlo error of 0.05 at the draw counts used, so more draws decide it.\n")
print(f"{'lag':>4} {'seed':>8} {'trace':>7} {'cv95':>7} {'p':>7} {'MC 95 pct CI':>18}  verdict",flush=True)
for L in (8,10):
    k=L-1
    t=float(coint_johansen(np.column_stack(X+[dep]),det_order=0,k_ar_diff=k).lr1[0])
    for seed in (11111,77777):
        rng=np.random.default_rng(seed)
        r=np.array([float(coint_johansen(np.column_stack(X+[np.cumsum(rng.normal(size=T)*sd+mu)]),
                    det_order=0,k_ar_diff=k).lr1[0]) for _ in range(12000)])
        p=float((r>=t).mean()); se=(p*(1-p)/len(r))**0.5
        v="REJECTS" if p+1.96*se<0.05 else ("does not reject" if p-1.96*se>0.05 else "STRADDLES 0.05")
        print(f"{L:>4} {seed:>8} {t:>7.2f} {np.percentile(r,95):>7.2f} {p:>7.4f} "
              f"[{max(0,p-1.96*se):.4f}, {p+1.96*se:.4f}]".rjust(0)+f"  {v}",flush=True)
