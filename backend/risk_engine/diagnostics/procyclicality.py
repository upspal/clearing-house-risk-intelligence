"""NEW. Illustrative VaR-derived margin proxy and procyclicality diagnostics.

The margin proxy is NOT a clearing-house initial-margin requirement. It is the
one-day 99% VaR scaled by sqrt(MPOR) under a square-root-of-time assumption, in %
of position value. It shows how a VaR-based requirement would have moved.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import config


def margin_proxy(var_99_pct: pd.Series, mpor_days: int = config.MPOR_DAYS) -> pd.Series:
    return (var_99_pct * math.sqrt(mpor_days)).rename("margin_proxy_pct")


def relative_change(s: pd.Series, days: int) -> pd.Series:
    return s / s.shift(days) - 1


def procyclicality_metrics(margin: pd.Series, threshold_5d: float = config.SHARP_INCREASE_5D) -> dict:
    """Peak-to-trough ratio, largest 1/5/20-day increases and count of sharp-increase days."""
    m = margin.dropna()
    if m.empty:
        return {k: None for k in ("peak_pct", "trough_pct", "peak_to_trough", "max_1d_increase",
                                  "max_5d_increase", "max_20d_increase", "max_5d_increase_date",
                                  "sharp_increase_days", "start_pct", "end_pct")}
    c1, c5, c20 = (relative_change(m, d) for d in (1, 5, 20))
    return {
        "start_pct": float(m.iloc[0]), "end_pct": float(m.iloc[-1]),
        "peak_pct": float(m.max()), "trough_pct": float(m.min()),
        "peak_to_trough": float(m.max() / m.min()),
        "max_1d_increase": float(c1.max()), "max_5d_increase": float(c5.max()),
        "max_20d_increase": float(c20.max()),
        "max_5d_increase_date": c5.idxmax().strftime("%Y-%m-%d"),
        "sharp_increase_days": int((c5 > threshold_5d).sum()),
    }


def sharp_increase_events(margin: pd.Series, threshold_5d: float = config.SHARP_INCREASE_5D) -> pd.DataFrame:
    """Contiguous episodes where the 5-day relative increase exceeds the threshold.

    One row per episode, giving the first flagged date and the day of the largest increase.
    """
    m = margin.dropna()
    c5 = relative_change(m, 5)
    flag = c5 > threshold_5d
    episodes = (flag != flag.shift()).cumsum()[flag]
    rows = []
    for _, idx in episodes.groupby(episodes).groups.items():
        seg = c5.loc[idx]
        peak = seg.idxmax()
        rows.append({"start": idx[0], "peak_date": peak, "max_5d_increase": float(seg.max()),
                     "margin_at_peak_pct": float(m.loc[peak]), "days": int(len(idx))})
    return pd.DataFrame(rows)


def vol_margin_correlation(margin: pd.Series, vol: pd.Series) -> float | None:
    """Correlation of daily changes in margin proxy and in the volatility forecast."""
    a, b = margin.diff().align(vol.diff(), join="inner")
    ok = a.notna() & b.notna()
    if ok.sum() < 3:
        return None
    v = np.corrcoef(a[ok], b[ok])[0, 1]
    return float(v)
