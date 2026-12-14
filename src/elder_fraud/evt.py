"""Extreme-value tools for the upper tail of fraud-loss severity.

The peaks-over-threshold estimator fits a generalized Pareto distribution
(GPD) to exceedances above a threshold.  Threshold choice remains a research
decision: this module supplies mean-excess and Hill diagnostics, but does not
pretend that a single automatic threshold is universally valid.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import optimize, stats


@dataclass(frozen=True)
class GPDResult:
    """Generalized Pareto fit to exceedances above a threshold."""

    threshold: float
    shape_xi: float
    scale_beta: float
    n_observations: int
    n_exceedances: int
    exceedance_probability: float
    log_likelihood: float

    def return_level(self, return_period_observations: float) -> float:
        """Loss level expected to be exceeded once per return period.

        The return period is measured in observations, not calendar time.
        Converting it to years requires a defensible observation rate.
        """
        if return_period_observations <= 0:
            raise ValueError("return period must be positive")
        tail_probability = 1.0 / return_period_observations
        if tail_probability >= self.exceedance_probability:
            raise ValueError(
                "Return level is below the fitted threshold; use the empirical "
                "distribution for that probability instead"
            )
        ratio = tail_probability / self.exceedance_probability
        if abs(self.shape_xi) < 1e-10:
            return float(self.threshold - self.scale_beta * np.log(ratio))
        return float(
            self.threshold
            + (self.scale_beta / self.shape_xi) * (ratio ** (-self.shape_xi) - 1.0)
        )

    def expected_shortfall(self, probability: float) -> float:
        """Model-based expected loss conditional on exceeding a quantile.

        This is the GPD tail formula and is only defined for probabilities in
        the fitted tail and shape xi < 1.
        """
        if self.shape_xi >= 1:
            raise ValueError("Expected shortfall is infinite when xi >= 1")
        quantile = self.return_level(1.0 / (1.0 - probability))
        return float(
            (quantile + self.scale_beta - self.shape_xi * self.threshold)
            / (1.0 - self.shape_xi)
        )


def _validate(values: np.ndarray) -> np.ndarray:
    array = np.asarray(values, dtype=float).ravel()
    array = array[np.isfinite(array)]
    if array.size < 50 or np.any(array <= 0):
        raise ValueError("At least 50 strictly positive observations are required")
    return array


def fit_gpd_pot(losses: np.ndarray, threshold_quantile: float = 0.95) -> GPDResult:
    """Fit a GPD to exceedances above an empirical quantile threshold."""
    values = _validate(losses)
    if not 0.5 < threshold_quantile < 0.999:
        raise ValueError("threshold_quantile must lie between 0.5 and 0.999")
    threshold = float(np.quantile(values, threshold_quantile))
    exceedances = values[values > threshold] - threshold
    if exceedances.size < 30:
        raise ValueError("Too few exceedances for a stable GPD fit")

    def negative_log_likelihood(theta: np.ndarray) -> float:
        xi, log_beta = theta
        beta = np.exp(log_beta)
        support = 1.0 + xi * exceedances / beta
        if np.any(support <= 0):
            return np.inf
        if abs(xi) < 1e-10:
            return float(exceedances.size * log_beta + np.sum(exceedances) / beta)
        return float(
            exceedances.size * log_beta
            + (1.0 + 1.0 / xi) * np.sum(np.log(support))
        )

    starts = [
        np.array([0.1, np.log(np.mean(exceedances))]),
        np.array([0.4, np.log(np.median(exceedances))]),
        np.array([-0.1, np.log(np.mean(exceedances))]),
    ]
    fits = [
        optimize.minimize(
            negative_log_likelihood,
            start,
            method="Nelder-Mead",
            options={"maxiter": 1_500, "xatol": 1e-9, "fatol": 1e-9},
        )
        for start in starts
    ]
    best = min(fits, key=lambda result: result.fun)
    xi, log_beta = best.x
    return GPDResult(
        threshold=threshold,
        shape_xi=float(xi),
        scale_beta=float(np.exp(log_beta)),
        n_observations=int(values.size),
        n_exceedances=int(exceedances.size),
        exceedance_probability=float(exceedances.size / values.size),
        log_likelihood=float(-best.fun),
    )


def mean_excess(
    losses: np.ndarray, threshold_quantiles: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Mean exceedance over a grid of empirical thresholds."""
    values = _validate(losses)
    quantiles = (
        np.linspace(0.80, 0.99, 20)
        if threshold_quantiles is None
        else np.asarray(threshold_quantiles, dtype=float)
    )
    thresholds = np.quantile(values, quantiles)
    means = np.array(
        [np.mean(values[values > threshold] - threshold) for threshold in thresholds]
    )
    return thresholds, means


def hill_estimator(losses: np.ndarray, k: int) -> float:
    """Hill tail-index estimator using the ``k`` largest observations.

    Returns xi, the reciprocal of the Pareto tail exponent.  The estimate is
    highly sensitive to k and should be shown as a stability plot in applied
    work, not quoted at one arbitrary k.
    """
    values = np.sort(_validate(losses))[::-1]
    if k < 10 or k >= values.size:
        raise ValueError("k must be at least 10 and smaller than the sample size")
    return float(np.mean(np.log(values[:k] / values[k])))


def simulate_gpd(
    size: int,
    *,
    threshold: float,
    shape_xi: float,
    scale_beta: float,
    seed: int = 42,
) -> np.ndarray:
    """Simulate exceedance levels, primarily for estimator-recovery tests."""
    rng = np.random.default_rng(seed)
    return threshold + stats.genpareto.rvs(
        shape_xi, scale=scale_beta, size=size, random_state=rng
    )
