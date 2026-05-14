from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .backtest import backtest_all_factors, make_forward_returns
from .config import (
    END_DATE,
    MAX_ABS_CORRELATION,
    PRICE_FILE,
    PROJECT_ROOT,
    RESULTS_DIR,
    START_DATE,
    TICKERS,
    TRAIN_END_DATE,
)
from .data import load_or_download_prices
from .evaluation import (
    apply_orientations,
    average_pairwise_abs_corr,
    choose_signs_by_training_sharpe,
    format_percent_columns,
    performance_stats,
    select_uncorrelated_factors,
    summarize_factor_returns,
    write_json,
)
from .factors import FACTOR_METADATA, FACTOR_NAMES, build_factor_panel
from .plotting import plot_correlation_heatmap, plot_equity_curves


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the alpha factor research pipeline.")
    parser.add_argument("--force-download", action="store_true", help="Download fresh market data.")
    parser.add_argument("--start", default=START_DATE, help="Start date for price history.")
    parser.add_argument("--end", default=END_DATE, help="Exclusive end date for price history.")
    parser.add_argument("--train-end", default=TRAIN_END_DATE, help="Last date used for sign and selection.")
    parser.add_argument("--max-corr", type=float, default=MAX_ABS_CORRELATION, help="Maximum absolute correlation.")
    parser.add_argument("--price-file", type=Path, default=PRICE_FILE, help="CSV cache for downloaded prices.")
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR, help="Directory for outputs.")
    return parser.parse_args()


def _markdown_table(frame: pd.DataFrame, include_index: bool = True) -> str:
    table = frame.copy()
    if include_index:
        table = table.reset_index()

    columns = [str(column) for column in table.columns]
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in table.iterrows():
        values = [str(value).replace("|", "\\|") for value in row.tolist()]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def _write_markdown_summary(
    results_dir: Path,
    selected_factors: list[str],
    selected_summary: pd.DataFrame,
    selected_oos_summary: pd.DataFrame,
    selected_correlation: pd.DataFrame,
    composite_stats: dict[str, float],
    composite_oos_stats: dict[str, float],
    max_abs_corr: float,
    oos_start_date: pd.Timestamp,
    oos_end_date: pd.Timestamp,
) -> None:
    factor_notes = pd.DataFrame(
        [
            {
                "factor": factor,
                "definition": FACTOR_METADATA[factor][0],
                "intuition": FACTOR_METADATA[factor][1],
            }
            for factor in selected_factors
        ]
    )

    formatted_summary = format_percent_columns(selected_summary)
    formatted_oos_summary = format_percent_columns(selected_oos_summary)
    corr_preview = selected_correlation.round(2)

    lines = [
        "# Result Summary",
        "",
        f"Selected factors: {len(selected_factors)}",
        f"Maximum absolute pairwise correlation: {max_abs_corr:.3f}",
        f"Average selected factor Sharpe ratio: {selected_summary['sharpe'].mean():.2f}",
        f"Equal-weight composite Sharpe ratio: {composite_stats['sharpe']:.2f}",
        f"OOS period: {oos_start_date.date()} to {oos_end_date.date()}",
        f"Average selected factor OOS Sharpe ratio: {selected_oos_summary['sharpe'].mean():.2f}",
        f"Equal-weight submitted alpha OOS Sharpe ratio: {composite_oos_stats['sharpe']:.2f}",
        "",
        "## Selected Factor Performance",
        "",
        _markdown_table(formatted_summary),
        "",
        "## OOS Performance of Submitted Alphas",
        "",
        "The out-of-sample period starts after the training cutoff used for sign calibration and factor selection.",
        "",
        _markdown_table(formatted_oos_summary),
        "",
        "## OOS Performance of Submitted Alpha Composite",
        "",
        _markdown_table(format_percent_columns(pd.DataFrame([composite_oos_stats], index=["selected_composite"]))),
        "",
        "## Selected Factor Definitions",
        "",
        _markdown_table(factor_notes, include_index=False),
        "",
        "## Correlation Matrix",
        "",
        _markdown_table(corr_preview),
        "",
    ]
    (results_dir / "summary_report.md").write_text("\n".join(lines), encoding="utf-8")


def run_pipeline(args: argparse.Namespace) -> dict:
    results_dir = Path(args.results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)

    prices = load_or_download_prices(
        tickers=TICKERS,
        start=args.start,
        end=args.end,
        price_file=args.price_file,
        force_download=args.force_download,
    )

    factors = build_factor_panel(prices)
    forward_returns = make_forward_returns(prices)
    raw_factor_returns = backtest_all_factors(factors, forward_returns, FACTOR_NAMES)

    raw_factor_returns.index = pd.to_datetime(raw_factor_returns.index)
    raw_factor_returns = raw_factor_returns.sort_index()

    orientations = choose_signs_by_training_sharpe(raw_factor_returns, args.train_end)
    oriented_returns = apply_orientations(raw_factor_returns, orientations)

    train_returns = oriented_returns.loc[oriented_returns.index <= pd.Timestamp(args.train_end)]
    train_summary = summarize_factor_returns(train_returns)
    full_summary = summarize_factor_returns(oriented_returns)
    test_summary = summarize_factor_returns(
        oriented_returns.loc[oriented_returns.index > pd.Timestamp(args.train_end)],
        suffix="_test",
    )

    summary = full_summary.join(train_summary.add_suffix("_train"), how="left")
    summary = summary.join(test_summary, how="left")
    summary["orientation"] = orientations.reindex(summary.index)
    summary["definition"] = [FACTOR_METADATA[name][0] for name in summary.index]
    summary = summary.sort_values("sharpe", ascending=False)

    selected_factors = select_uncorrelated_factors(
        train_returns,
        ranking=train_summary["sharpe"],
        max_abs_corr=args.max_corr,
    )
    selected_returns = oriented_returns[selected_factors].dropna(how="all")
    selected_summary = full_summary.loc[selected_factors].sort_values("sharpe", ascending=False)
    selected_correlation = selected_returns.corr()

    composite_returns = selected_returns.mean(axis=1).rename("selected_composite")
    composite_stats = performance_stats(composite_returns)
    oos_selected_returns = selected_returns.loc[selected_returns.index > pd.Timestamp(args.train_end)]
    selected_oos_summary = summarize_factor_returns(oos_selected_returns).loc[selected_summary.index]
    composite_oos_returns = composite_returns.loc[composite_returns.index > pd.Timestamp(args.train_end)]
    composite_oos_stats = performance_stats(composite_oos_returns)
    max_abs_selected_corr = float(
        selected_correlation.abs().where(~np.eye(len(selected_correlation), dtype=bool)).max().max()
    )
    if pd.isna(max_abs_selected_corr):
        max_abs_selected_corr = 0.0

    all_corr = oriented_returns.corr()

    prices.to_csv(args.price_file, index=False)
    factors.to_csv(results_dir / "factor_values.csv", index=False)
    oriented_returns.to_csv(results_dir / "factor_returns.csv")
    summary.to_csv(results_dir / "factor_performance.csv")
    selected_summary.to_csv(results_dir / "selected_factor_performance.csv")
    selected_oos_summary.to_csv(results_dir / "selected_factor_oos_performance.csv")
    selected_correlation.to_csv(results_dir / "selected_factor_correlation_matrix.csv")
    all_corr.to_csv(results_dir / "all_factor_correlation_matrix.csv")
    composite_returns.to_csv(results_dir / "selected_composite_returns.csv")
    composite_oos_returns.to_csv(results_dir / "selected_composite_oos_returns.csv")

    plot_correlation_heatmap(selected_correlation, results_dir / "selected_factor_correlation_heatmap.png")
    plot_equity_curves(
        selected_returns[selected_summary.index[: min(10, len(selected_summary))]],
        results_dir / "selected_factor_equity_curves.png",
        "Selected Alpha Factor Equity Curves",
    )
    plot_equity_curves(
        composite_returns.to_frame(),
        results_dir / "selected_composite_equity_curve.png",
        "Equal-Weight Selected Alpha Composite",
    )
    plot_equity_curves(
        composite_oos_returns.to_frame(),
        results_dir / "selected_composite_oos_equity_curve.png",
        "OOS Equal-Weight Submitted Alpha Composite",
    )

    oos_start_date = oos_selected_returns.index.min()
    oos_end_date = oos_selected_returns.index.max()

    summary_payload = {
        "project_root": str(PROJECT_ROOT),
        "price_rows": int(len(prices)),
        "factor_count_raw": int(len(FACTOR_NAMES)),
        "factor_count_selected": int(len(selected_factors)),
        "selected_factors": selected_factors,
        "start_date": str(prices["Date"].min().date()),
        "end_date": str(prices["Date"].max().date()),
        "train_end_date": str(pd.Timestamp(args.train_end).date()),
        "max_abs_correlation_limit": float(args.max_corr),
        "max_abs_selected_correlation": max_abs_selected_corr,
        "average_abs_selected_correlation": average_pairwise_abs_corr(selected_correlation),
        "average_selected_factor_sharpe": float(selected_summary["sharpe"].mean()),
        "oos_start_date": str(oos_start_date.date()),
        "oos_end_date": str(oos_end_date.date()),
        "average_selected_factor_oos_sharpe": float(selected_oos_summary["sharpe"].mean()),
        "composite_stats": composite_stats,
        "composite_oos_stats": composite_oos_stats,
    }
    write_json(results_dir / "summary.json", summary_payload)
    _write_markdown_summary(
        results_dir=results_dir,
        selected_factors=selected_summary.index.tolist(),
        selected_summary=selected_summary,
        selected_oos_summary=selected_oos_summary,
        selected_correlation=selected_correlation.loc[selected_summary.index, selected_summary.index],
        composite_stats=composite_stats,
        composite_oos_stats=composite_oos_stats,
        max_abs_corr=max_abs_selected_corr,
        oos_start_date=oos_start_date,
        oos_end_date=oos_end_date,
    )
    return summary_payload


def main() -> None:
    args = _parse_args()
    summary = run_pipeline(args)
    print("Alpha factor pipeline completed.")
    print(f"Raw factors: {summary['factor_count_raw']}")
    print(f"Selected factors: {summary['factor_count_selected']}")
    print(f"Average selected factor Sharpe: {summary['average_selected_factor_sharpe']:.2f}")
    print(f"Max absolute selected correlation: {summary['max_abs_selected_correlation']:.2f}")
    print(f"Composite Sharpe: {summary['composite_stats']['sharpe']:.2f}")
    print(f"OOS period: {summary['oos_start_date']} to {summary['oos_end_date']}")
    print(f"Average selected factor OOS Sharpe: {summary['average_selected_factor_oos_sharpe']:.2f}")
    print(f"Submitted alpha composite OOS Sharpe: {summary['composite_oos_stats']['sharpe']:.2f}")


if __name__ == "__main__":
    main()
