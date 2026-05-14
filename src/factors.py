from __future__ import annotations

import numpy as np
import pandas as pd


FACTOR_METADATA = {
    "mom_5": ("5-day price momentum", "Recent winners tend to keep short-term demand pressure."),
    "mom_20": ("20-day price momentum", "One-month trend continuation."),
    "mom_60": ("60-day price momentum", "Intermediate price trend."),
    "mom_120": ("120-day price momentum", "Slow trend continuation."),
    "reversal_1": ("1-day reversal", "Short-horizon overreaction after a one-day move."),
    "reversal_5": ("5-day reversal", "Weekly mean reversion."),
    "reversal_10": ("10-day reversal", "Two-week mean reversion."),
    "ma_gap_10": ("10-day moving-average gap", "Price strength relative to a short moving average."),
    "ma_gap_20": ("20-day moving-average gap", "Price strength relative to a monthly moving average."),
    "ma_gap_50": ("50-day moving-average gap", "Price strength relative to a medium moving average."),
    "ma_crossover_10_50": ("10/50 moving-average crossover", "Short trend relative to medium trend."),
    "low_vol_20": ("20-day low volatility", "Lower recent volatility is treated as higher quality."),
    "low_vol_60": ("60-day low volatility", "Lower medium-term volatility is treated as higher quality."),
    "range_compression_5": ("5-day range compression", "Lower recent intraday range."),
    "range_compression_20": ("20-day range compression", "Lower monthly intraday range."),
    "volume_growth_20": ("20-day volume growth", "Change in trading attention over one month."),
    "volume_zscore_20": ("20-day volume z-score", "Abnormal volume relative to recent history."),
    "dollar_volume_20": ("20-day dollar volume", "Liquidity and institutional attention."),
    "amihud_liquidity_20": ("20-day Amihud liquidity", "Lower price impact is preferred."),
    "pv_corr_20": ("20-day price-volume correlation", "Interaction between returns and volume changes."),
    "max_return_reversal_20": ("20-day max-return reversal", "Lottery-like jumps tend to mean revert."),
    "return_skew_reversal_60": ("60-day skewness reversal", "Positive return skew can be overpriced."),
    "rsi_reversal_14": ("14-day RSI reversal", "Overbought/oversold mean reversion."),
    "stochastic_reversal_14": ("14-day stochastic reversal", "Position within recent high-low range."),
    "overnight_mom_5": ("5-day overnight momentum", "Information accumulated outside trading hours."),
    "overnight_reversal_1": ("1-day overnight reversal", "Reversal after a large overnight gap."),
    "intraday_mom_5": ("5-day intraday momentum", "Continuation of open-to-close pressure."),
    "intraday_reversal_1": ("1-day intraday reversal", "Reversal after same-day pressure."),
    "volume_weighted_reversal_5": ("Volume-weighted 5-day reversal", "Reversal is stronger after active trading."),
    "risk_adjusted_mom_20": ("20-day risk-adjusted momentum", "Trend scaled by realized volatility."),
    "acceleration_20_60": ("20-vs-60 day acceleration", "Recent trend improvement versus older trend."),
    "close_to_high_20": ("20-day closeness to high", "Breakout pressure near recent highs."),
    "close_to_low_reversal_20": ("20-day closeness-to-low reversal", "Mean reversion from recent lows."),
    "downside_vol_20": ("20-day low downside volatility", "Penalty for recent negative-return volatility."),
    "up_down_volume_20": ("20-day up/down volume balance", "Accumulation measured by volume on up days."),
}

FACTOR_NAMES = list(FACTOR_METADATA.keys())


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.replace(0, np.nan)
    return numerator / denominator


def _rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = (-delta.clip(upper=0)).rolling(window).mean()
    rs = _safe_divide(gain, loss)
    return 100 - (100 / (1 + rs))


def _calculate_ticker_factors(group: pd.DataFrame) -> pd.DataFrame:
    ticker = group["Ticker"].iloc[0] if "Ticker" in group.columns else group.name
    group = group.sort_values("Date").set_index("Date")

    close = group["Close"]
    open_ = group["Open"]
    high = group["High"]
    low = group["Low"]
    volume = group["Volume"].astype(float)

    ret_1 = close.pct_change()
    ret_5 = close.pct_change(5)
    ret_10 = close.pct_change(10)
    ret_20 = close.pct_change(20)
    ret_60 = close.pct_change(60)
    ret_120 = close.pct_change(120)

    ma_10 = close.rolling(10).mean()
    ma_20 = close.rolling(20).mean()
    ma_50 = close.rolling(50).mean()
    vol_20 = ret_1.rolling(20).std()
    vol_60 = ret_1.rolling(60).std()
    dollar_volume = close * volume

    daily_range = _safe_divide(high - low, close)
    volume_change = volume.pct_change()
    volume_ma_20 = volume.rolling(20).mean()
    high_14 = high.rolling(14).max()
    low_14 = low.rolling(14).min()
    high_20 = high.rolling(20).max()
    low_20 = low.rolling(20).min()

    overnight = open_ / close.shift(1) - 1
    intraday = close / open_ - 1
    downside = ret_1.where(ret_1 < 0, 0.0)
    up_volume = volume.where(ret_1 > 0, 0.0).rolling(20).sum()
    down_volume = volume.where(ret_1 < 0, 0.0).rolling(20).sum()

    factors = pd.DataFrame(index=group.index)
    factors["Ticker"] = ticker

    factors["mom_5"] = ret_5
    factors["mom_20"] = ret_20
    factors["mom_60"] = ret_60
    factors["mom_120"] = ret_120
    factors["reversal_1"] = -ret_1
    factors["reversal_5"] = -ret_5
    factors["reversal_10"] = -ret_10
    factors["ma_gap_10"] = close / ma_10 - 1
    factors["ma_gap_20"] = close / ma_20 - 1
    factors["ma_gap_50"] = close / ma_50 - 1
    factors["ma_crossover_10_50"] = ma_10 / ma_50 - 1
    factors["low_vol_20"] = -vol_20
    factors["low_vol_60"] = -vol_60
    factors["range_compression_5"] = -daily_range.rolling(5).mean()
    factors["range_compression_20"] = -daily_range.rolling(20).mean()
    factors["volume_growth_20"] = volume / volume.shift(20) - 1
    factors["volume_zscore_20"] = _safe_divide(volume - volume_ma_20, volume.rolling(20).std())
    factors["dollar_volume_20"] = np.log(dollar_volume.rolling(20).mean())
    factors["amihud_liquidity_20"] = -_safe_divide(ret_1.abs(), dollar_volume).rolling(20).mean()
    factors["pv_corr_20"] = ret_1.rolling(20).corr(volume_change)
    factors["max_return_reversal_20"] = -ret_1.rolling(20).max()
    factors["return_skew_reversal_60"] = -ret_1.rolling(60).skew()
    factors["rsi_reversal_14"] = 50 - _rsi(close, 14)
    factors["stochastic_reversal_14"] = 0.5 - _safe_divide(close - low_14, high_14 - low_14)
    factors["overnight_mom_5"] = overnight.rolling(5).sum()
    factors["overnight_reversal_1"] = -overnight
    factors["intraday_mom_5"] = intraday.rolling(5).sum()
    factors["intraday_reversal_1"] = -intraday
    factors["volume_weighted_reversal_5"] = -ret_5 * _safe_divide(volume, volume_ma_20)
    factors["risk_adjusted_mom_20"] = _safe_divide(ret_20, vol_20)
    factors["acceleration_20_60"] = ret_20 - ret_60
    factors["close_to_high_20"] = _safe_divide(close - low_20, high_20 - low_20)
    factors["close_to_low_reversal_20"] = 0.5 - _safe_divide(close - low_20, high_20 - low_20)
    factors["downside_vol_20"] = -downside.rolling(20).std()
    factors["up_down_volume_20"] = _safe_divide(up_volume - down_volume, up_volume + down_volume)

    factors = factors.reset_index()
    return factors


def build_factor_panel(prices: pd.DataFrame) -> pd.DataFrame:
    grouped = prices.groupby("Ticker", group_keys=False)
    try:
        factors = grouped.apply(_calculate_ticker_factors, include_groups=False)
    except TypeError:
        factors = grouped.apply(_calculate_ticker_factors)
    factors = factors.replace([np.inf, -np.inf], np.nan)
    factors = factors.dropna(subset=FACTOR_NAMES, how="all")
    return factors.sort_values(["Date", "Ticker"]).reset_index(drop=True)
