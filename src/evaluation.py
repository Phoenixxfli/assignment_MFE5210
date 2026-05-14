from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .config import TRADING_DAYS


def performance_stats(returns: pd.Series) -> dict[str, float]:
    returns = returns.dropna()
    if returns.empty:
        return {
            "observations": 0,
            "annual_return": np.nan,
            "annual_volatility": np.nan,
            "sharpe": np.nan,
            "max_drawdown": np.nan,
            "hit_rate": np.nan,
        }

    annual_return = returns.mean() * TRADING_DAYS
    annual_volatility = returns.std(ddof=1) * np.sqrt(TRADING_DAYS)
    sharpe = annual_return / annual_volatility if annual_volatility > 0 else np.nan

    wealth = (1 + returns).cumprod()
    drawdown = wealth / wealth.cummax() - 1

    return {
        "observations": int(returns.count()),
        "annual_return": float(annual_return),
        "annual_volatility": float(annual_volatility),
        "sharpe": float(sharpe),
        "max_drawdown": float(drawdown.min()),
        "hit_rate": float((returns > 0).mean()),
    }


def summarize_factor_returns(returns: pd.DataFrame, suffix: str = "") -> pd.DataFrame:
    rows = []
    for factor_name in returns.columns:
        stats = performance_stats(returns[factor_name])
        stats["factor"] = factor_name
        rows.append(stats)

    summary = pd.DataFrame(rows).set_index("factor")
    if suffix:
        summary = summary.add_suffix(suffix)
    return summary


def choose_signs_by_training_sharpe(returns: pd.DataFrame, train_end_date: str) -> pd.Series:
    train = returns.loc[returns.index <= pd.Timestamp(train_end_date)]
    train_summary = summarize_factor_returns(train)
    signs = np.where(train_summary["sharpe"].fillna(0) >= 0, 1, -1)
    return pd.Series(signs, index=train_summary.index, name="orientation")


def apply_orientations(returns: pd.DataFrame, orientations: pd.Series) -> pd.DataFrame:
    aligned = orientations.reindex(returns.columns).fillna(1)
    return returns.mul(aligned, axis=1)


def select_uncorrelated_factors(
    returns: pd.DataFrame,
    ranking: pd.Series,
    max_abs_corr: float,
) -> list[str]:
    corr = returns.corr().abs()
    candidates = [name for name in ranking.dropna().index if name in corr.index]
    if not candidates:
        return []

    conflict_degree = {
        name: int(((corr.loc[name, candidates] > max_abs_corr) & (corr.loc[name, candidates].index != name)).sum())
        for name in candidates
    }

    def greedy(order: list[str]) -> list[str]:
        selected: list[str] = []
        for factor_name in order:
            if all(corr.loc[factor_name, selected_name] <= max_abs_corr for selected_name in selected):
                selected.append(factor_name)
        return selected

    candidate_orders: list[list[str]] = [
        sorted(candidates, key=lambda name: (conflict_degree[name], -ranking.get(name, 0), name)),
        sorted(candidates, key=lambda name: (-ranking.get(name, 0), conflict_degree[name], name)),
        sorted(candidates, key=lambda name: (conflict_degree[name] / max(ranking.get(name, 0), 0.01), name)),
    ]

    low_degree_order = candidate_orders[0]
    for seed in low_degree_order:
        candidate_orders.append([seed] + [name for name in low_degree_order if name != seed])

    best: list[str] = []
    best_score = -np.inf
    for order in candidate_orders:
        selected = greedy(order)
        if not selected:
            continue
        score = float(ranking.reindex(selected).mean())
        if (len(selected), score) > (len(best), best_score):
            best = selected
            best_score = score

    return best


def average_pairwise_abs_corr(correlation_matrix: pd.DataFrame) -> float:
    if correlation_matrix.shape[0] < 2:
        return 0.0
    mask = np.triu(np.ones(correlation_matrix.shape), k=1).astype(bool)
    values = correlation_matrix.where(mask).stack().abs()
    return float(values.mean()) if not values.empty else 0.0


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)


def format_percent_columns(summary: pd.DataFrame) -> pd.DataFrame:
    formatted = summary.copy()
    for column in ["annual_return", "annual_volatility", "max_drawdown", "hit_rate"]:
        if column in formatted.columns:
            formatted[column] = formatted[column].map(lambda value: f"{value:.2%}" if pd.notna(value) else "")
    if "sharpe" in formatted.columns:
        formatted["sharpe"] = formatted["sharpe"].map(lambda value: f"{value:.2f}" if pd.notna(value) else "")
    return formatted
