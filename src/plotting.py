from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


def _prepare_matplotlib(results_dir: Path) -> None:
    mpl_dir = results_dir.parent / ".matplotlib"
    mpl_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(mpl_dir))


def plot_correlation_heatmap(correlation: pd.DataFrame, path: Path) -> None:
    _prepare_matplotlib(path.parent)
    import matplotlib.pyplot as plt
    import seaborn as sns

    path.parent.mkdir(parents=True, exist_ok=True)
    size = max(8, min(18, correlation.shape[0] * 0.55))
    plt.figure(figsize=(size, size * 0.85))
    sns.heatmap(
        correlation,
        cmap="vlag",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.4,
        linecolor="white",
        square=True,
        cbar_kws={"shrink": 0.72},
    )
    plt.title("Selected Alpha Return Correlation")
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()


def plot_equity_curves(returns: pd.DataFrame, path: Path, title: str) -> None:
    _prepare_matplotlib(path.parent)
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    curves = (1 + returns.fillna(0)).cumprod()
    plt.figure(figsize=(12, 6.5))
    for column in curves.columns:
        plt.plot(curves.index, curves[column], linewidth=1.2, alpha=0.85, label=column)
    plt.title(title)
    plt.xlabel("Date")
    plt.ylabel("Cumulative return, gross of costs")
    plt.grid(True, alpha=0.25)
    if len(curves.columns) <= 12:
        plt.legend(loc="best", fontsize=8)
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()

