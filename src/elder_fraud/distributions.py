"""Maximum-likelihood fitting for heavy-tailed loss-severity distributions.

Candidate families are deliberately small and interpretable:

* lognormal -- a common severity baseline;
* Pareto -- a pure power-law tail above a scale threshold;
* Burr XII -- a flexible family that can approximate lognormal-like bodies
  and Pareto-like tails.

All observations must be strictly positive.  Model comparison uses AIC/BIC
and a Kolmogorov-Smirnov statistic.  Because parameters are estimated from
the same sample, the KS p-value is reported as a descriptive diagnostic, not
as a formal test with tabulated critical values.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy import optimize, stats


@dataclass(frozen=True)
class FitResult:
    """One fitted severity distribution and its in-sample diagnostics."""

    name: str
    parameters: dict[str, float]
    log_likelihood: float
    aic: float
    bic: float
    ks_statistic: float
    ks_pvalue_descriptive: float
    n_observations: int

    def cdf(self, x: np.ndarray | float) -> np.ndarray:
        """Evaluate the fitted CDF at ``x``."""
        values = np.asarray(x, dtype=float)
        if self.name == "lognormal":
            return stats.lognorm.cdf(
                values, s=self.parameters["sigma"], scale=np.exp(self.parameters["mu"])
            )
        if self.name == "pareto":
            return stats.pareto.cdf(
                values, b=self.parameters["alpha"], scale=self.parameters["xm"]
            )
        if self.name == "burr12":
            return stats.burr12.cdf(
                values,
                c=self.parameters["c"],
                d=self.parameters["d"],
                scale=self.parameters["scale"],
            )
        raise ValueError(f"Unknown distribution: {self.name}")

    def pdf(self, x: np.ndarray | float) -> np.ndarray:
        """Evaluate the fitted density at ``x``."""
        values = np.asarray(x, dtype=float)
        if self.name == "lognormal":
            return stats.lognorm.pdf(
                values, s=self.parameters["sigma"], scale=np.exp(self.parameters["mu"])
            )
        if self.name == "pareto":
            return stats.pareto.pdf(
                values, b=self.parameters["alpha"], scale=self.parameters["xm"]
            )
        if self.name == "burr12":
            return stats.burr12.pdf(
                values,
                c=self.parameters["c"],
                d=self.parameters["d"],
                scale=self.parameters["scale"],
            )
        raise ValueError(f"Unknown distribution: {self.name}")

    def quantile(self, probability: float) -> float:
        """Return a fitted quantile for a probability in (0, 1)."""
        if not 0.0 < probability < 1.0:
            raise ValueError("probability must lie strictly between 0 and 1")
        if self.name == "lognormal":
            return float(
                stats.lognorm.ppf(
                    probability,
                    s=self.parameters["sigma"],
                    scale=np.exp(self.parameters["mu"]),
                )
            )
        if self.name == "pareto":
            return float(
                stats.pareto.ppf(
                    probability,
                    b=self.parameters["alpha"],
                    scale=self.parameters["xm"],
                )
            )
        if self.name == "burr12":
            return float(
                stats.burr12.ppf(
                    probability,
                    c=self.parameters["c"],
                    d=self.parameters["d"],
                    scale=self.parameters["scale"],
                )
            )
        raise ValueError(f"Unknown distribution: {self.name}")


def _validate_losses(losses: np.ndarray) -> np.ndarray:
    values = np.asarray(losses, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if values.size < 20:
        raise ValueError("At least 20 finite observations are required")
    if np.any(values <= 0):
        raise ValueError("Loss severities must be strictly positive")
    return values


def _result(
    name: str,
    parameters: dict[str, float],
    losses: np.ndarray,
    logpdf: Callable[[np.ndarray], np.ndarray],
    cdf: Callable[[np.ndarray], np.ndarray],
) -> FitResult:
    log_likelihood = float(np.sum(logpdf(losses)))
    k = len(parameters)
    n = losses.size
    ks = stats.kstest(losses, cdf)
    return FitResult(
        name=name,
        parameters={key: float(value) for key, value in parameters.items()},
        log_likelihood=log_likelihood,
        aic=float(2 * k - 2 * log_likelihood),
        bic=float(k * np.log(n) - 2 * log_likelihood),
        ks_statistic=float(ks.statistic),
        ks_pvalue_descriptive=float(ks.pvalue),
        n_observations=int(n),
    )


def fit_lognormal(losses: np.ndarray) -> FitResult:
    """Fit a lognormal distribution by exact maximum likelihood."""
    values = _validate_losses(losses)
    log_values = np.log(values)
    mu = float(np.mean(log_values))
    sigma = float(np.std(log_values, ddof=0))
    if sigma <= 0:
        raise ValueError("Lognormal scale is not identified for constant losses")
    return _result(
        "lognormal",
        {"mu": mu, "sigma": sigma},
        values,
        lambda x: stats.lognorm.logpdf(x, s=sigma, scale=np.exp(mu)),
        lambda x: stats.lognorm.cdf(x, s=sigma, scale=np.exp(mu)),
    )


def fit_pareto(losses: np.ndarray, xm: float | None = None) -> FitResult:
    """Fit a Pareto tail.

    If ``xm`` is omitted, the sample minimum is used, which is the joint MLE
    for the usual two-parameter Pareto.  For tail-only modeling, callers can
    supply a higher threshold and pass only exceedances; that choice should be
    justified with threshold diagnostics rather than treated as automatic.
    """
    values = _validate_losses(losses)
    scale = float(np.min(values) if xm is None else xm)
    if scale <= 0 or np.any(values < scale):
        raise ValueError("xm must be positive and no greater than every observation")
    alpha = float(values.size / np.sum(np.log(values / scale)))
    return _result(
        "pareto",
        {"alpha": alpha, "xm": scale},
        values,
        lambda x: stats.pareto.logpdf(x, b=alpha, scale=scale),
        lambda x: stats.pareto.cdf(x, b=alpha, scale=scale),
    )


def fit_burr(losses: np.ndarray) -> FitResult:
    """Fit Burr XII by numerical maximum likelihood in log parameters."""
    values = _validate_losses(losses)

    def negative_log_likelihood(theta: np.ndarray) -> float:
        c, d, scale = np.exp(theta)
        logpdf = stats.burr12.logpdf(values, c=c, d=d, scale=scale)
        if not np.all(np.isfinite(logpdf)):
            return np.inf
        return -float(np.sum(logpdf))

    starts = [
        np.log([1.5, 1.0, np.median(values)]),
        np.log([3.0, 0.7, np.median(values)]),
        np.log([0.8, 2.0, np.quantile(values, 0.75)]),
    ]
    candidates = [
        optimize.minimize(
            negative_log_likelihood,
            start,
            method="Nelder-Mead",
            options={"maxiter": 2_000, "xatol": 1e-8, "fatol": 1e-8},
        )
        for start in starts
    ]
    best = min(candidates, key=lambda result: result.fun)
    if not np.isfinite(best.fun):
        raise RuntimeError("Burr XII optimization failed")
    c, d, scale = [float(value) for value in np.exp(best.x)]
    return _result(
        "burr12",
        {"c": c, "d": d, "scale": scale},
        values,
        lambda x: stats.burr12.logpdf(x, c=c, d=d, scale=scale),
        lambda x: stats.burr12.cdf(x, c=c, d=d, scale=scale),
    )


def fit_all(losses: np.ndarray) -> list[FitResult]:
    """Fit all candidate families and sort by AIC."""
    values = _validate_losses(losses)
    return sorted(
        [fit_lognormal(values), fit_pareto(values), fit_burr(values)],
        key=lambda result: result.aic,
    )
