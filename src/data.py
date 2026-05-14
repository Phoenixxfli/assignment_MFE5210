from __future__ import annotations

import io
import warnings
import zipfile
from pathlib import Path
from typing import Iterable

import pandas as pd


PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]
KAGGLE_SANDP500_URL = "https://www.kaggle.com/api/v1/datasets/download/camnugent/sandp500"


def _extract_ticker_frame(raw: pd.DataFrame, ticker: str) -> pd.DataFrame | None:
    if raw.empty:
        return None

    if not isinstance(raw.columns, pd.MultiIndex):
        frame = raw.copy()
    else:
        level0 = set(raw.columns.get_level_values(0))
        level1 = set(raw.columns.get_level_values(1))

        if ticker in level0:
            frame = raw[ticker].copy()
        elif ticker in level1:
            frame = raw.xs(ticker, axis=1, level=1).copy()
        else:
            return None

    missing = [col for col in PRICE_COLUMNS if col not in frame.columns]
    if missing:
        return None

    frame = frame[PRICE_COLUMNS].copy()
    frame["Ticker"] = ticker
    frame = frame.reset_index()
    if "Date" not in frame.columns:
        frame = frame.rename(columns={frame.columns[0]: "Date"})
    return frame


def clean_prices(prices: pd.DataFrame) -> pd.DataFrame:
    prices = prices.copy()
    prices["Date"] = pd.to_datetime(prices["Date"]).dt.tz_localize(None)
    prices["Ticker"] = prices["Ticker"].astype(str)

    for column in PRICE_COLUMNS:
        prices[column] = pd.to_numeric(prices[column], errors="coerce")

    prices = prices.dropna(subset=["Date", "Ticker", "Open", "High", "Low", "Close"])
    prices = prices[prices["Volume"].fillna(0) > 0]
    prices = prices.drop_duplicates(subset=["Date", "Ticker"], keep="last")
    prices = prices.sort_values(["Date", "Ticker"]).reset_index(drop=True)
    return prices


def _download_prices_from_yahoo(tickers: Iterable[str], start: str, end: str) -> pd.DataFrame:
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError(
            "yfinance is required to download market data. Install the project "
            "requirements first with: pip install -r requirements.txt"
        ) from exc

    tickers = list(tickers)
    raw = yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=True,
        group_by="ticker",
        threads=True,
        progress=False,
    )

    frames = []
    for ticker in tickers:
        frame = _extract_ticker_frame(raw, ticker)
        if frame is not None and not frame.empty:
            frames.append(frame)

    if not frames:
        raise RuntimeError("No price data was downloaded. Check the ticker list and network access.")

    prices = pd.concat(frames, ignore_index=True)
    return clean_prices(prices)


def _download_prices_from_kaggle(start: str, end: str) -> pd.DataFrame:
    warnings.filterwarnings("ignore", message="urllib3 v2 only supports OpenSSL")
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("requests is required to download the Kaggle dataset.") from exc

    response = requests.get(KAGGLE_SANDP500_URL, timeout=120)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        csv_names = [name for name in archive.namelist() if name.endswith(".csv")]
        if not csv_names:
            raise RuntimeError("The Kaggle dataset archive did not contain a CSV file.")
        with archive.open(csv_names[0]) as handle:
            raw = pd.read_csv(handle)

    raw = raw.rename(
        columns={
            "date": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
            "Name": "Ticker",
        }
    )
    prices = clean_prices(raw[["Date", "Ticker", "Open", "High", "Low", "Close", "Volume"]])

    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end)
    prices = prices[(prices["Date"] >= start_ts) & (prices["Date"] < end_ts)]
    return prices.reset_index(drop=True)


def download_prices(tickers: Iterable[str], start: str, end: str) -> pd.DataFrame:
    try:
        return _download_prices_from_kaggle(start, end)
    except Exception as kaggle_error:
        try:
            return _download_prices_from_yahoo(tickers, start, end)
        except Exception as yahoo_error:
            raise RuntimeError(
                "Both market-data providers failed. "
                f"Kaggle error: {kaggle_error}. Yahoo error: {yahoo_error}."
            ) from yahoo_error


def load_or_download_prices(
    tickers: Iterable[str],
    start: str,
    end: str,
    price_file: Path,
    force_download: bool = False,
) -> pd.DataFrame:
    price_file = Path(price_file)
    if price_file.exists() and not force_download:
        return clean_prices(pd.read_csv(price_file, parse_dates=["Date"]))

    prices = download_prices(tickers, start, end)
    price_file.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(price_file, index=False)
    return prices
