"""Underreporting and reimbursement scenario analysis.

These are accounting scenarios, not causal estimates.  A reporting-rate
multiplier answers "what would the total be if reporting were x%?"  It does
not establish the true reporting rate.  Likewise, reimbursement simulations
show mechanical coverage under stated policy rules, before behavioral,
operational, eligibility, and fraud-control responses.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd


def _validate(losses: np.ndarray) -> np.ndarray:
    values = np.asarray(losses, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if values.size == 0 or np.any(values < 0):
        raise ValueError("Losses must be finite and non-negative")
    return values


def underreporting_sensitivity(
    reported_losses: np.ndarray,
    reporting_rates: Iterable[float] = (1.0, 0.75, 0.5, 0.25, 0.1, 0.05),
) -> pd.DataFrame:
    """Scale reported counts/totals under hypothetical reporting rates.

    Severity is held fixed.  In reality, unreported losses may have a
    different severity distribution, so this is a sensitivity bound rather
    than a correction factor.
    """
    values = _validate(reported_losses)
    rows: list[dict[str, float]] = []
    for rate in reporting_rates:
        if not 0 < rate <= 1:
            raise ValueError("reporting rates must lie in (0, 1]")
        rows.append(
            {
                "assumed_reporting_rate": float(rate),
                "implied_victim_count": float(values.size / rate),
                "implied_total_loss": float(np.sum(values) / rate),
                "multiplier_vs_reported": float(1.0 / rate),
            }
        )
    return pd.DataFrame(rows)


def reimbursement_simulation(
    losses: np.ndarray,
    *,
    coverage_rate: float = 0.8,
    deductible: float = 250.0,
    cap: float = 25_000.0,
    eligibility_rate: float = 1.0,
    seed: int = 20261214,
) -> dict[str, float]:
    """Simulate mechanical reimbursement under a deductible/cap rule.

    Eligibility is drawn independently of loss size in this starter
    implementation.  Applied work should model eligibility from policy rules
    and victim/transaction characteristics instead.
    """
    values = _validate(losses)
    if not 0 <= coverage_rate <= 1 or not 0 <= eligibility_rate <= 1:
        raise ValueError("coverage and eligibility rates must lie in [0, 1]")
    if deductible < 0 or cap < 0:
        raise ValueError("deductible and cap must be non-negative")
    rng = np.random.default_rng(seed)
    eligible = rng.random(values.size) < eligibility_rate
    reimbursed = np.where(
        eligible,
        np.minimum(cap, coverage_rate * np.maximum(values - deductible, 0.0)),
        0.0,
    )
    residual = values - reimbursed
    return {
        "coverage_rate": float(coverage_rate),
        "deductible": float(deductible),
        "cap": float(cap),
        "eligibility_rate": float(eligibility_rate),
        "share_receiving_any_reimbursement": float(np.mean(reimbursed > 0)),
        "total_loss": float(np.sum(values)),
        "total_reimbursed": float(np.sum(reimbursed)),
        "share_of_dollars_reimbursed": float(np.sum(reimbursed) / np.sum(values)),
        "mean_residual_loss": float(np.mean(residual)),
        "median_residual_loss": float(np.median(residual)),
        "p90_residual_loss": float(np.quantile(residual, 0.90)),
        "p99_residual_loss": float(np.quantile(residual, 0.99)),
    }


def reimbursement_grid(losses: np.ndarray) -> pd.DataFrame:
    """A small policy grid for comparing mechanical coverage designs."""
    designs = [
        {"coverage_rate": 0.5, "deductible": 0.0, "cap": 10_000.0},
        {"coverage_rate": 0.8, "deductible": 250.0, "cap": 25_000.0},
        {"coverage_rate": 1.0, "deductible": 0.0, "cap": 25_000.0},
        {"coverage_rate": 0.8, "deductible": 250.0, "cap": 100_000.0},
        {
            "coverage_rate": 0.8,
            "deductible": 250.0,
            "cap": 25_000.0,
            "eligibility_rate": 0.7,
        },
    ]
    return pd.DataFrame(
        [reimbursement_simulation(losses, **design) for design in designs]
    )
