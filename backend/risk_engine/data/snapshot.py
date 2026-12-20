"""Load the frozen Yahoo Finance price snapshots in ``backend/data``.

The snapshots are produced by ``backend/scripts/fetch_data.py``, which mirrors
the download calls of the two original research projects. Nothing is
imputed: a missing price stays missing.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

GARCH_TICKERS: dict[str, str] = {
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "Asian Paints": "ASIANPAINT.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
}


class SnapshotMissingError(FileNotFoundError):
    pass


def _read_long(name: str) -> pd.DataFrame:
    path = DATA_DIR / name
    if not path.exists():
        raise SnapshotMissingError(
            f"{path} not found. Run `python backend/scripts/fetch_data.py` with access to Yahoo Finance."
        )
    df = pd.read_csv(path, dtype={"ticker": str})
    df["date"] = pd.to_datetime(df["date"])
    return df


@lru_cache(maxsize=None)
def garch_long() -> pd.DataFrame:
    return _read_long("garch_prices.csv.gz")


@lru_cache(maxsize=None)
def kmeans_long() -> pd.DataFrame:
    return _read_long("kmeans_close.csv.gz")


def provenance() -> dict:
    path = DATA_DIR / "provenance.json"
    return json.loads(path.read_text()) if path.exists() else {}


def ticker_series(long: pd.DataFrame, ticker: str, start: str | None = None,
                  end_exclusive: str | None = None) -> pd.Series:
    """Closing prices for one ticker, indexed by date, exactly as downloaded."""
    sub = long[long["ticker"] == ticker]
    if start is not None:
        sub = sub[sub["date"] >= pd.Timestamp(start)]
    if end_exclusive is not None:
        sub = sub[sub["date"] < pd.Timestamp(end_exclusive)]
    s = pd.Series(sub["close"].to_numpy(dtype=float), index=pd.DatetimeIndex(sub["date"], name="Date"),
                  name=ticker)
    return s.sort_index()


def garch_prices() -> dict[str, pd.Series]:
    """Adjusted closes for the four GARCH stocks, NaNs dropped as in the original loader."""
    long = garch_long()
    return {name: ticker_series(long, t).dropna() for name, t in GARCH_TICKERS.items()}


def kmeans_close_panel() -> pd.DataFrame:
    """Wide close-price panel (dates x tickers) for the K-means universe.

    Built with the same sequential column assignment as ``KMeans.download_data``:
    the first ticker that returned data defines the date index and later
    tickers are aligned to it (dates absent from that index are dropped,
    missing dates become NaN).
    """
    long = kmeans_long()
    panel = pd.DataFrame()
    for ticker in dict.fromkeys(long["ticker"]):
        s = ticker_series(long, ticker)
        if s.empty:
            continue
        panel[ticker] = s
    return panel
