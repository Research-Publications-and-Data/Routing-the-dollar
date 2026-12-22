#!/usr/bin/env python3
"""A1 Exhibit 13: the SVB crisis in three panels (stablecoin market cap by token, daily USDC net supply change, and
short-end dollar funding conditions), February to April 2023.

The middle panel reproduces the USDC redemption of about .1 billion over March 10 to 15, 2023 that Section IV.C.2
prints. Reads the package's own data/processed/exhibit_B_funding_stress_daily_upgraded.csv and writes
figures/exhibit13.png beside this script:
    python3 a1_exhibit13_3panel_figure_generator.py
"""
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.gridspec import GridSpec

import os
HERE=os.path.dirname(os.path.abspath(__file__))
# The package's own daily funding-stress file (market caps from DefiLlama; 1M T-bill, SOFR and ON RRP from FRED).
CSV=os.path.join(os.path.dirname(HERE),"data","processed","exhibit_B_funding_stress_daily_upgraded.csv")
OUT=os.path.join(HERE,"figures","exhibit13.png")
os.makedirs(os.path.dirname(OUT),exist_ok=True)

# repo style
USDT_C="#339933"; USDC_C="#4682B4"; STRESS="#CC3333"; PRIMARY="#003366"; ORANGE="#E08214"
GRID="#E0E0E0"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.edgecolor":"#333333",
    "axes.grid":True,"grid.color":GRID,"grid.linestyle":"--","grid.linewidth":0.7,"figure.dpi":110})

df=pd.read_csv(CSV, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
m=(df.date>=pd.Timestamp("2023-02-01"))&(df.date<=pd.Timestamp("2023-05-01"))
d=df[m].copy().reset_index(drop=True)
d["usdt_b"]=d.usdt_marketcap_usd/1e9
d["usdc_b"]=d.usdc_marketcap_usd/1e9
d["usdc_chg"]=(df.usdc_marketcap_usd.diff().reindex(df[m].index)/1e9).values
d["onrrp_t"]=d.on_rrp_volume_usd/1e12

svb0=pd.Timestamp("2023-03-09"); svb1=pd.Timestamp("2023-03-20")

fig=plt.figure(figsize=(10,9))
gs=GridSpec(3,1,height_ratios=[1.05,0.95,1.05],hspace=0.32)
fig.suptitle("SVB Crisis: Stablecoin Supply, USDC Redemptions, and Funding Conditions (Feb-Apr 2023)",
             fontsize=13, fontweight="bold", y=0.965)

# --- Panel 1: stablecoin market cap by token (stacked) ---
ax1=fig.add_subplot(gs[0])
ax1.stackplot(d.date, d.usdt_b, d.usdc_b, labels=["USDT","USDC"], colors=[USDT_C,USDC_C], alpha=0.85)
ax1.set_title("Stablecoin Market Cap by Token", fontsize=11, fontweight="bold")
ax1.set_ylabel("Market Cap ($B)")
ax1.legend(loc="upper left", framealpha=0.9, fontsize=9, ncol=2)
ax1.axvspan(svb0,svb1,color=STRESS,alpha=0.08)
ax1.set_ylim(0, (d.usdt_b+d.usdc_b).max()*1.12)

# --- Panel 2: daily USDC net supply change ---
ax2=fig.add_subplot(gs[1])
cols=[STRESS if v<0 else USDC_C for v in d.usdc_chg.fillna(0)]
ax2.bar(d.date, d.usdc_chg.fillna(0), width=1.0, color=cols, alpha=0.9)
ax2.axhline(0,color="#333333",linewidth=0.8)
ax2.set_title("Daily USDC Net Supply Change", fontsize=11, fontweight="bold")
ax2.set_ylabel("Net Change ($B/day)")
ax2.axvspan(svb0,svb1,color=STRESS,alpha=0.08)
# annotate the 5-day redemption
ax2.annotate("USDC: -$5.1B over Mar 10-15\n(SVB depeg / redemptions)",
             xy=(pd.Timestamp("2023-03-13"), d.usdc_chg.min()),
             xytext=(pd.Timestamp("2023-03-26"), d.usdc_chg.min()*0.95),
             fontsize=8.5, color=STRESS, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color=STRESS, lw=1.2))

# --- Panel 3: short-end funding conditions ---
ax3=fig.add_subplot(gs[2])
ax3.plot(d.date, d.yield_1m, color=STRESS, lw=1.6, label="1M T-bill")
ax3.plot(d.date, d.sofr, color=PRIMARY, lw=1.4, ls=":", label="SOFR")
ax3.set_ylabel("Rate (%)")
ax3.set_title("Short-End Dollar Funding Conditions", fontsize=11, fontweight="bold")
ax3.axvspan(svb0,svb1,color=STRESS,alpha=0.08)
ax3b=ax3.twinx()
ax3b.plot(d.date, d.onrrp_t, color=ORANGE, lw=1.6, label="ON RRP ($T)")
ax3b.set_ylabel("ON RRP ($T)", color=ORANGE)
ax3b.tick_params(axis="y", labelcolor=ORANGE)
ax3b.grid(False)
l1,la1=ax3.get_legend_handles_labels(); l2,la2=ax3b.get_legend_handles_labels()
ax3.legend(l1+l2, la1+la2, loc="lower left", framealpha=0.9, fontsize=9, ncol=3)

for ax in (ax1,ax2,ax3):
    ax.set_xlim(pd.Timestamp("2023-02-01"), pd.Timestamp("2023-05-01"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
ax3.set_xlabel("")
fig.text(0.012, 0.012, "Source: DefiLlama (stablecoin market caps) and FRED (1M T-bill, SOFR, ON RRP). Author's calculations.",
         fontsize=8, style="italic", color="#555555")
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
from PIL import Image
print("wrote", os.path.relpath(OUT, HERE), Image.open(OUT).size)
