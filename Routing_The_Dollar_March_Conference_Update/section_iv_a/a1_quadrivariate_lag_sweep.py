#!/usr/bin/env python3
"""A1 Appendix D, crypto-cycle controls: the four-variable systems at lags 6, 8, 10 and 12 under the conditional
null, with the residual-adequacy filter behind the paper's lag counts.

a1_quadrivariate_conditional_null.py gives each four-variable system's p-value at the headline lag. Appendix D reports
the crypto-cycle controls across the four lag orders, and a cell counts only if its worst equation's Ljung-Box p at
lag 10 exceeds 0.05, the filter behind the paper's "lag orders with adequate residuals". Each cell holds the real
series fixed and draws only the dependent series as an independent I(1) process (1,800 draws, seed 13579), so its
critical value is the 95th percentile of the same statistic under the same design. The rows for the dollar index,
VIX and the three rates are Exhibit 20's systems across the same lags.

Reads the package's own data files (data/raw/fred_wide.csv, data/processed/unified_extended_dataset.csv); the
securities-held-outright, dollar-index, VIX and crypto series come from the caches committed beside this script.
Appendix D prints the corrected-basket run (Section III.C), which writes a1_quadrivariate_lag_sweep_B.json:
    python3 -I a1_v50_run_corrected.py B a1_quadrivariate_lag_sweep.py
"""
import pandas as pd, numpy as np, warnings, io, json; warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen, VECM
from statsmodels.stats.diagnostic import acorr_ljungbox
import os; E=os.path.dirname(os.path.abspath(__file__))
rng=np.random.default_rng(13579)
g=lambda p: open(os.path.join(os.path.dirname(E),p))  # the package's own data files (this folder's parent)
fred=pd.read_csv(g("data/raw/fred_wide.csv"),index_col=0,parse_dates=True)
sc=pd.read_csv(g("data/processed/unified_extended_dataset.csv"),index_col=0,parse_dates=True)
m=fred[["WSHOMCB","RRPONTSYD","SOFR","DFF","DGS10"]].join(pd.DataFrame(sc["total_supply"]),how="inner").dropna(subset=["WSHOMCB"])
for c in ("RRPONTSYD","SOFR","DFF","DGS10"): m[c]=m[c].ffill()
b=m.resample("W-WED").last().dropna(subset=["WSHOMCB","RRPONTSYD","total_supply"])["2023-02-01":"2026-01-31"]
for fn,col in (("WSHOSHO.csv","WSHOSHO"),("dtwexbgs_fred.csv","DTWEXBGS"),("vixcls_fred.csv","VIXCLS")):
    d=pd.read_csv(f"{E}/{fn}",parse_dates=["observation_date"]).set_index("observation_date")[col]
    b[col]=pd.to_numeric(d,errors="coerce").resample("W-WED").last().ffill().reindex(b.index)
ce=pd.read_csv(f"{E}/btc_eth_weekly.csv",index_col=0,parse_dates=True)
for c in ("BTC","ETH"): b[c]=ce[c].resample("W-WED").last().ffill().reindex(b.index)
b=b.dropna(); T=len(b)
LOG={"SOFR":False,"DFF":False,"DGS10":False,"DTWEXBGS":False,"VIXCLS":False}
dep=np.log(b.total_supply.values); d=np.diff(dep); mu,sd=d.mean(),d.std(ddof=1)
def cols(extra): return ["WSHOSHO","RRPONTSYD"]+([extra] if extra else [])
def X(extra): return [np.log(b[c].values) if LOG.get(c,True) else b[c].values.astype(float) for c in cols(extra)]
def cell(extra,k,ns=1800):
    Xs=X(extra)
    t=float(coint_johansen(np.column_stack(Xs+[dep]),det_order=0,k_ar_diff=k).lr1[0])
    r=np.array([float(coint_johansen(np.column_stack(Xs+[np.cumsum(rng.normal(size=T)*sd+mu)]),
                det_order=0,k_ar_diff=k).lr1[0]) for _ in range(ns)])
    p=float((r>=t).mean())
    try:
        v=VECM(np.column_stack(Xs+[dep]),k_ar_diff=k,coint_rank=1,deterministic="n").fit()
        lb=min(float(acorr_ljungbox(v.resid[:,i],lags=[10],return_df=True)['lb_pvalue'].iloc[0]) for i in range(v.resid.shape[1]))
    except Exception: lb=float("nan")
    return t,p,lb
LAGS=(6,8,10,12)
print(f"T={T}. ADEQUACY-FILTERED four-variable lag sweep. A cell counts only if its worst-equation")
print("Ljung-Box p at lag 10 exceeds 0.05, which is the filter the manuscript's own three-of-four uses.")
print(f"\n{'system':<22} "+"  ".join(f"{'lag'+str(L):>16}" for L in LAGS)+"   adequate  rejects/adequate",flush=True)
out={}
for extra,lab in ((None,"baseline"),("SOFR","+ SOFR"),("DTWEXBGS","+ DTWEXBGS"),("VIXCLS","+ VIXCLS"),
                  ("DFF","+ DFF"),("DGS10","+ DGS10"),("BTC","+ log BTC"),("ETH","+ log ETH")):
    cells=[]; nade=0; nrej=0
    for L in LAGS:
        t,p,lb=cell(extra,L-1); ade=lb>0.05
        nade+=ade; nrej+=(ade and p<0.05)
        cells.append(f"p={p:.3f}{'*' if p<0.05 else ' '}{'' if ade else '!'}")
        out[f"{lab}|lag{L}"]={"trace":t,"p":p,"lb":lb,"adequate":bool(ade)}
    print(f"{lab:<22} "+"  ".join(f"{c:>16}" for c in cells)+f"   {nade} of {len(LAGS)}      {nrej} of {nade}",flush=True)
print("\n* rejects at 5 pct;  ! residuals inadequate (cell excluded from the count)")
SFX="_B" if os.environ.get("A1_BASKET")=="B" else ""
json.dump(out,open(f"{E}/a1_quadrivariate_lag_sweep{SFX}.json","w"),indent=2,default=float)
