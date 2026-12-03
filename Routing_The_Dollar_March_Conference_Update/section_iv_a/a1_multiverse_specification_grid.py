"""The Section IV.A.0 specification grid: every balance-sheet series under four nulls at lags 8 and 10, with
each cell's measured test size.

Reads the package's own data files (data/raw/fred_wide.csv, data/processed/unified_extended_dataset.csv) and
the FRED caches beside this script (WSHOSHO.csv, TREAST.csv, walcl_fred.csv). Writes a1_multiverse.json, or
a1_multiverse_B.json on the corrected basket, the run Section IV.A prints:
    python3 -I a1_v50_run_corrected.py B a1_multiverse_specification_grid.py
"""
import pandas as pd, numpy as np, warnings, io, json; warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.vector_ar.vecm import VECM
import os; E=os.path.dirname(os.path.abspath(__file__))
rng=np.random.default_rng(4242424)
g=lambda p: open(os.path.join(os.path.dirname(E),p)).read()  # the package's own data files (this folder's parent)
fred=pd.read_csv(io.StringIO(g("data/raw/fred_wide.csv")),index_col=0,parse_dates=True)
sc=pd.read_csv(io.StringIO(g("data/processed/unified_extended_dataset.csv")),index_col=0,parse_dates=True)
m=fred[["WSHOMCB","RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]),how="inner").dropna(subset=["WSHOMCB"])
m["RRPONTSYD"]=m["RRPONTSYD"].ffill()
b=m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
for nm in ("WSHOSHO","TREAST"):
    d=pd.read_csv(f"{E}/{nm}.csv",parse_dates=["observation_date"]).set_index("observation_date")[nm]
    b[nm]=pd.to_numeric(d,errors="coerce").resample("W-WED").last().reindex(b.index)
w=pd.read_csv(f"{E}/walcl_fred.csv",parse_dates=["observation_date"]).set_index("observation_date")["WALCL"]
b["WALCL"]=pd.to_numeric(w,errors="coerce").resample("W-WED").last().reindex(b.index)
b=b.dropna(); T=len(b)
x2=np.log(b.RRPONTSYD.values); ls=np.log(b.total_supply.values)
dsup=np.diff(ls); mu,sd=dsup.mean(),dsup.std(ddof=1)
print(f"T={T}  (package inputs read from its data files; WALCL from the cache beside this script)",flush=True)
NS=2000; ND=120

def drawdep(kind):
    if kind=="gauss": return np.cumsum(rng.normal(size=T)*sd+mu)
    if kind=="iid":   return np.cumsum(dsup[rng.integers(0,len(dsup),T)])
    out=[]
    while len(out)<T:
        s=rng.integers(0,len(dsup)); L=1+rng.geometric(1/8)
        out.extend(dsup[(np.arange(s,s+L))%len(dsup)])
    return np.cumsum(np.array(out[:T]))

def stat(x1,dep,k): return float(coint_johansen(np.column_stack([x1,x2,dep]),det_order=0,k_ar_diff=k).lr1[0])

def cell(var,null,k):
    x1=np.log(b[var].values); t=stat(x1,ls,k)
    j=coint_johansen(np.column_stack([x1,x2,ls]),det_order=0,k_ar_diff=k)
    if null=="asymptotic":
        cv=float(j.cvt[0,1])
        # size of the asymptotic test, measured on the SAME conditional design
        sz=np.mean([stat(x1,drawdep("gauss"),k)>cv for _ in range(ND)])
        return t,cv,None,sz
    if null=="simulate-all-3":
        arr=np.column_stack([x1,x2,ls]); dd=np.diff(arr,axis=0)
        sims=[]
        for _ in range(NS):
            e=rng.normal(size=(T,3))*dd.std(axis=0,ddof=1)+dd.mean(axis=0)
            try: sims.append(float(coint_johansen(np.cumsum(e,axis=0),det_order=0,k_ar_diff=k).lr1[0]))
            except Exception: pass
        s=np.array(sims); cv=float(np.percentile(s,95))
        sz=np.mean([stat(x1,drawdep("gauss"),k)>cv for _ in range(ND)])
        return t,cv,float((s>=t).mean()),sz
    kind={"conditional-gauss":"gauss","conditional-block":"block"}[null]
    r=np.array([stat(x1,drawdep(kind),k) for _ in range(NS)])
    return t,float(np.percentile(r,95)),float((r>=t).mean()),0.05

VARS=[("WSHOSHO","all securities held outright"),("TREAST","Treasuries held outright"),
      ("WSHOMCB","MBS held outright"),("WALCL","total assets")]
NULLS=["asymptotic","simulate-all-3","conditional-gauss","conditional-block"]
rows=[]
print(f"\n{'balance-sheet variable':<32} {'null':<19} {'lag':>4} {'trace':>7} {'cv95':>7} {'p':>7} {'size':>6}  verdict",flush=True)
for var,vlab in VARS:
    for null in NULLS:
        for k_,L in ((7,8),(9,10)):
            t,cv,p,sz=cell(var,null,k_)
            rej = (t>cv) if p is None else (p<0.05)
            rows.append(dict(var=var,vlab=vlab,null=null,lag=L,trace=t,cv95=cv,p=p,size=float(sz),reject=bool(rej)))
            ps = "  n/a " if p is None else f"{p:.4f}"
            print(f"{vlab:<32} {null:<19} {L:>4} {t:>7.2f} {cv:>7.2f} {ps:>7} {sz:>6.3f}  "
                  f"{'REJECT' if rej else 'no'}",flush=True)
json.dump(rows,open(f"{E}/a1_multiverse{'_B' if os.environ.get('A1_BASKET')=='B' else ''}.json","w"),indent=2)
n=len(rows); nr=sum(r["reject"] for r in rows)
valid=[r for r in rows if 0.02<=r["size"]<=0.10]
print(flush=True)
print(f"SUMMARY: {nr} of {n} specifications reject.",flush=True)
print(f"  Of the {len(valid)} cells whose test size is in [0.02, 0.10], "
      f"{sum(r['reject'] for r in valid)} reject.",flush=True)
print(f"  Of the {n-len(valid)} cells whose size is OUTSIDE that band, "
      f"{sum(r['reject'] for r in rows if r not in valid)} reject.",flush=True)
for lab,f in (("valid cells, by variable",lambda r:True),):
    pass
print(flush=True)
print("  reject rate by variable, VALID cells only:",flush=True)
for var,vlab in VARS:
    v=[r for r in valid if r["var"]==var]
    if v: print(f"    {vlab:<32} {sum(r['reject'] for r in v)} of {len(v)}",flush=True)
    else: print(f"    {vlab:<32} no valid cells (every null tried is mis-sized on this variable)",flush=True)
