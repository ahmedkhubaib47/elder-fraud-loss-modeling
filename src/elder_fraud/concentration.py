"""Loss-concentration summaries.

Concentration matters for consumer protection because a small share of
victims may account for a large share of dollars lost.  These functions are
descriptive; they do not identify why concentration occurs.
"""

from __future__ import annotations

import numpy as np


def _validate(losses: np.ndarray) -> np.ndarray:
    values = np.asarray(losses, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if values.size == 0 or np.any(values < 0) or np.sum(values) <= 0:
        raise ValueError("Losses must be non-negative with a positive total")
    return values


def lorenz_curve(losses: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return population and cumulative-loss shares for a Lorenz curve."""
    values = np.sort(_validate(losses))
    population = np.concatenate(([0.0], np.arange(1, values.size + 1) / values.size))
    cumulative = np.concatenate(([0.0], np.cumsum(values) / np.sum(values)))
    return population, cumulative


def gini(losses: np.ndarray) -> float:
    """Gini coefficient of loss severity across victims."""
    values = np.sort(_validate(losses))
    n = values.size
    ranks = np.arange(1, n + 1)
    return float(
        (2.0 * np.sum(ranks * values)) / (n * np.sum(values)) - (n + 1.0) / n
    )


def top_share(losses: np.ndarray, fraction: float) -> float:
    """Share of total losses borne by the largest ``fraction`` of victims."""
    if not 0.0 < fraction <= 1.0:
        raise ValueError("fraction must lie in (0, 1]")
    values = np.sort(_validate(losses))[::-1]
    count = max(1, int(np.ceil(fraction * values.size)))
    return float(np.sum(values[:count]) / np.sum(values))


def concentration_summary(losses: np.ndarray) -> dict[str, float]:
    """Standard concentration statistics for a severity sample."""
    values = _validate(losses)
    return {
        "gini": gini(values),
        "top_1pct_share": top_share(values, 0.01),
        "top_5pct_share": top_share(values, 0.05),
        "top_10pct_share": top_share(values, 0.10),
        "top_25pct_share": top_share(values, 0.25),
        "median_loss": float(np.median(values)),
        "mean_loss": float(np.mean(values)),
        "p90_loss": float(np.quantile(values, 0.90)),
        "p99_loss": float(np.quantile(values, 0.99)),
    }
