"""Shared, dependency-light helpers for the Section IV.A yield-spread statistics (numpy, pandas, scipy only; no statsmodels).

granger_f reproduces statsmodels.tsa.stattools.grangercausalitytests ssr_ftest. hac_ols is a Bartlett-HAC OLS
(statsmodels cov_type="HAC", maxlags=4, normal p-values, no small-sample correction).
"""
import numpy as np
import pandas as pd
from scipy import stats as st


def granger_f(y, x, lag):
    """F test that lags 1..lag of x add to y's own lags 1..lag (constant included). Returns (F, p, T, df_denominator)."""
    y = np.asarray(y, float)
    x = np.asarray(x, float)
    n = len(y)
    Y = y[lag:]
    own = np.column_stack([y[lag - k - 1:n - k - 1] for k in range(lag)])
    oth = np.column_stack([x[lag - k - 1:n - k - 1] for k in range(lag)])
    c = np.ones((n - lag, 1))
    Xr, Xu = np.hstack([c, own]), np.hstack([c, own, oth])

    def rss(X):
        return float(np.sum((Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]) ** 2))

    r, u = rss(Xr), rss(Xu)
    T = n - lag
    dfd = T - Xu.shape[1]
    F = ((r - u) / lag) / (u / dfd)
    return F, float(st.f.sf(F, lag, dfd)), T, dfd


def hac_ols(y, X, maxlags=4):
    """OLS of y on X (X carries its own constant column). Returns (b, t, p) with Bartlett HAC covariance and normal p."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ (X.T @ y)
    u = y - X @ b
    h = X * u[:, None]
    S = h.T @ h
    for L in range(1, maxlags + 1):
        w = 1 - L / (maxlags + 1)
        G = h[L:].T @ h[:-L]
        S = S + w * (G + G.T)
    V = XtXi @ S @ XtXi
    t = b / np.sqrt(np.diag(V))
    return b, t, 2 * st.norm.sf(np.abs(t))


def read_dtb3_daily(path):
    d = pd.read_csv(path)
    d.columns = ["date", "DTB3"]
    d["date"] = pd.to_datetime(d["date"])
    d["DTB3"] = pd.to_numeric(d["DTB3"], errors="coerce")
    d = d.set_index("date").sort_index()
    d["DTB3"] = d["DTB3"].ffill()
    return d.asfreq("D").ffill()["DTB3"]


def read_rate_daily(path, col="supply_rate"):
    d = pd.read_csv(path)
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date").sort_index()[col]


def weekly_spread(dtb3_daily, rate_daily, rule="W-WED"):
    """Weekly spread = last daily (DTB3 - rate) of each Wednesday-ending week, as build_exhibit4_data.py does."""
    return (dtb3_daily - rate_daily).dropna().resample(rule).last()["2023-02-01":"2026-01-31"].dropna()


def weekly_supply(total_supply_daily, rule="W-WED"):
    return total_supply_daily.dropna().resample(rule).last().dropna()


def aligned_growth(spread_weekly, supply_weekly, kind="pct"):
    """Align the weekly spread with weekly supply, then take growth WITHIN the aligned weeks (the first aligned week has no
    predecessor and drops): 156 spread weeks give 155 growth observations."""
    al = pd.DataFrame({"spread": spread_weekly, "supply": supply_weekly}).dropna()
    al["growth"] = (al["supply"].pct_change() * 100) if kind == "pct" else (np.log(al["supply"]).diff() * 100)
    return al.dropna()
