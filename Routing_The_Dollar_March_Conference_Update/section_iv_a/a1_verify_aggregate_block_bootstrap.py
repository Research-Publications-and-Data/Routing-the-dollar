"""The aggregate (securities held outright) under three null designs: a Gaussian random walk, an i.i.d.
resample of supply's differences and a stationary block bootstrap (mean block length 8 weeks), 6,000 draws
each, plus the dollar-specificity placebo under the block design (4,000 draws). Section IV.A prints the
corrected-basket run: block p = 0.032 (Monte Carlo interval 0.027 to 0.036), i.i.d. 0.027, Gaussian 0.032:
    python3 -I a1_v50_run_corrected.py B a1_verify_aggregate_block_bootstrap.py
Reads the package's own data files and WSHOSHO.csv and btc_eth_weekly.csv beside this script; writes
a1_verify_aggregate_block_bootstrap.json (a1_verify_aggregate_block_bootstrap_B.json on the corrected basket).
"""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
from statsmodels.tsa.vector_ar.vecm import coint_johansen
import json
import os; E=os.path.dirname(os.path.abspath(__file__))
P=os.path.dirname(E)  # the package root
rng=np.random.default_rng(8675309)   # INDEPENDENT of the peer's seed
fred=pd.read_csv(f"{P}/data/raw/fred_wide.csv",index_col=0,parse_dates=True)
sc=pd.read_csv(f"{P}/data/processed/unified_extended_dataset.csv",index_col=0,parse_dates=True)
src="the package's data files"
print(f"inputs: {src}; WALCL column present in raw = {'WALCL' in fred.columns}",flush=True)
m=fred[["WSHOMCB","RRPONTSYD"]].join(pd.DataFrame(sc["total_supply"]),how="inner").dropna(subset=["WSHOMCB"])
m["RRPONTSYD"]=m["RRPONTSYD"].ffill()
b=m.resample("W-WED").last().dropna()["2023-02-01":"2026-01-31"]
d0=pd.read_csv(f"{E}/WSHOSHO.csv",parse_dates=["observation_date"]).set_index("observation_date")["WSHOSHO"]
b["WSHOSHO"]=pd.to_numeric(d0,errors="coerce").resample("W-WED").last().reindex(b.index)
b=b.dropna()
ce=pd.read_csv(f"{E}/btc_eth_weekly.csv",index_col=0,parse_dates=True)
BTC=ce["BTC"].resample("W-WED").last().ffill().reindex(b.index).values
ETH=ce["ETH"].resample("W-WED").last().ffill().reindex(b.index).values
T=len(b); x1=np.log(b.WSHOSHO.values); x2=np.log(b.RRPONTSYD.values)
d=np.diff(np.log(b.total_supply.values)); mu,sd=d.mean(),d.std(ddof=1)
print(f"T={T}",flush=True)
def draw(kind):
    if kind=="gauss": return np.cumsum(rng.normal(size=T)*sd+mu)
    if kind=="iid":   return np.cumsum(d[rng.integers(0,len(d),T)])
    out=[]
    while len(out)<T:
        s=rng.integers(0,len(d)); L=1+rng.geometric(1/8)
        out.extend(d[(np.arange(s,s+L))%len(d)])
    return np.cumsum(np.array(out[:T]))
def run(dep,kind,ns=6000,k=7):
    t=float(coint_johansen(np.column_stack([x1,x2,np.log(dep)]),det_order=0,k_ar_diff=k).lr1[0])
    r=[]
    for _ in range(ns):
        try: r.append(float(coint_johansen(np.column_stack([x1,x2,draw(kind)]),det_order=0,k_ar_diff=k).lr1[0]))
        except Exception: pass
    r=np.array(r); p=float((r>=t).mean()); se=(p*(1-p)/len(r))**0.5
    return t,float(np.percentile(r,95)),p,se
print()
print("### the aggregate under three null designs (seed 8675309)",flush=True)
print(f"{'null design':<34} {'trace':>7} {'cv95':>7} {'p':>7} {'MC 95 pct CI':>18}",flush=True)
OUT={"seed":8675309,"T":T,"designs":{},"placebo_block":{}}
for kind,lbl in (("gauss","Gaussian RW, supply moments"),("iid","i.i.d. resample of supply diffs"),
                 ("block","BLOCK bootstrap, mean 8 weeks")):
    t,cv,p,se=run(b.total_supply.values,kind)
    print(f"{lbl:<34} {t:>7.2f} {cv:>7.2f} {p:>7.4f} "
          f"{f'[{max(0,p-1.96*se):.4f}, {p+1.96*se:.4f}]':>18}",flush=True)
    OUT["designs"][kind]={"label":lbl,"trace":t,"cv95":cv,"p":p,"mc_se":se,"ci_lo":max(0,p-1.96*se),"ci_hi":p+1.96*se,"draws":6000}
print()
print("### placebo under the BLOCK design",flush=True)
for nm,dep in (("BTC market cap",BTC),("ETH market cap",ETH)):
    t,cv,p,se=run(dep,"block",4000)
    print(f"{nm:<34} {t:>7.2f} {cv:>7.2f} {p:>7.4f}",flush=True)
    OUT["placebo_block"][nm]={"trace":t,"cv95":cv,"p":p,"mc_se":se,"draws":4000}
_dest=os.path.join(E,f"a1_verify_aggregate_block_bootstrap{'_B' if os.environ.get('A1_BASKET')=='B' else ''}.json")
with open(_dest,"w") as f:
    json.dump(OUT,f,indent=2)
    f.write("\n")
print(f"wrote {os.path.basename(_dest)}",flush=True)
