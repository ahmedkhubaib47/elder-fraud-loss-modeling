"""Figures for severity, concentration, and tail diagnostics."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .concentration import lorenz_curve
from .distributions import FitResult
from .evt import mean_excess


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    fig.savefig(path.with_suffix(".svg"))
    plt.close(fig)


def plot_severity_fits(
    losses: np.ndarray, fits: list[FitResult], path: Path
) -> None:
    """Log-scale histogram with fitted densities."""
    values = np.asarray(losses, dtype=float)
    grid = np.geomspace(np.quantile(values, 0.001), np.quantile(values, 0.999), 500)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(
        values,
        bins=np.geomspace(values.min(), np.quantile(values, 0.999), 70),
        density=True,
        alpha=0.35,
        label="Synthetic demonstration losses",
    )
    for fit in fits:
        ax.plot(grid, fit.pdf(grid), linewidth=1.8, label=fit.name)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Loss severity (USD, log scale)")
    ax.set_ylabel("Density (log scale)")
    ax.set_title("Heavy-tailed severity fits — synthetic demonstration")
    ax.legend()
    ax.grid(alpha=0.25, which="both")
    _save(fig, path)


def plot_lorenz(losses: np.ndarray, path: Path) -> None:
    """Lorenz curve of loss concentration."""
    population, cumulative = lorenz_curve(losses)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(population, cumulative, linewidth=2.2, label="Loss concentration")
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Equal losses")
    ax.set_xlabel("Cumulative share of victims, ordered by loss")
    ax.set_ylabel("Cumulative share of dollars lost")
    ax.set_title("Loss concentration — synthetic demonstration")
    ax.legend()
    ax.grid(alpha=0.25)
    _save(fig, path)


def plot_mean_excess(losses: np.ndarray, path: Path) -> None:
    """Mean-excess diagnostic for peaks-over-threshold modeling."""
    thresholds, means = mean_excess(losses)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(thresholds, means, marker="o", linewidth=1.8)
    ax.set_xlabel("Threshold (USD)")
    ax.set_ylabel("Mean excess above threshold (USD)")
    ax.set_title("Mean-excess diagnostic — synthetic demonstration")
    ax.grid(alpha=0.25)
    _save(fig, path)
