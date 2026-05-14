from __future__ import annotations

import pandas as pd

from .config import MIN_NAMES_PER_SIDE, TOP_BOTTOM_QUANTILE
from .factors import FACTOR_NAMES


def make_forward_returns(prices: pd.DataFrame) -> pd.DataFrame:
    prices = prices.sort_values(["Ticker", "Date"]).copy()
    prices["ForwardReturn1D"] = prices.groupby("Ticker")["Close"].shift(-1) / prices["Close"] - 1
    return prices[["Date", "Ticker", "ForwardReturn1D"]].dropna()


def _daily_long_short_return(
    group: pd.DataFrame,
    quantile: float,
    min_names_per_side: int,
) -> float | None:
    group = group.dropna(subset=["factor_value", "ForwardReturn1D"]).copy()
    if group.empty:
        return None

    group["rank"] = group["factor_value"].rank(method="first", pct=True)
    longs = group[group["rank"] >= 1 - quantile]
    shorts = group[group["rank"] <= quantile]

    if len(longs) < min_names_per_side or len(shorts) < min_names_per_side:
        return None

    return float(longs["ForwardReturn1D"].mean() - shorts["ForwardReturn1D"].mean())


def backtest_factor(
    factor_panel: pd.DataFrame,
    forward_returns: pd.DataFrame,
    factor_name: str,
    quantile: float = TOP_BOTTOM_QUANTILE,
    min_names_per_side: int = MIN_NAMES_PER_SIDE,
) -> pd.Series:
    panel = factor_panel[["Date", "Ticker", factor_name]].merge(
        forward_returns,
        on=["Date", "Ticker"],
        how="inner",
    )
    panel = panel.rename(columns={factor_name: "factor_value"})
    panel = panel.dropna(subset=["factor_value", "ForwardReturn1D"])

    grouped = panel.groupby("Date")
    try:
        returns = grouped.apply(
            _daily_long_short_return,
            quantile=quantile,
            min_names_per_side=min_names_per_side,
            include_groups=False,
        )
    except TypeError:
        returns = grouped.apply(
            _daily_long_short_return,
            quantile=quantile,
            min_names_per_side=min_names_per_side,
        )
    returns = pd.to_numeric(returns, errors="coerce").dropna()
    returns.name = factor_name
    return returns


def backtest_all_factors(
    factor_panel: pd.DataFrame,
    forward_returns: pd.DataFrame,
    factor_names: list[str] | None = None,
) -> pd.DataFrame:
    factor_names = factor_names or FACTOR_NAMES
    returns = [
        backtest_factor(factor_panel, forward_returns, factor_name)
        for factor_name in factor_names
    ]
    return pd.concat(returns, axis=1).sort_index()
