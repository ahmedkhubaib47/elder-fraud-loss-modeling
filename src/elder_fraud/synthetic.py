"""Documented synthetic severity data for software demonstration.

The parameters below are assumptions chosen to exercise the estimators.  They
are not estimates from FTC, FBI IC3, or any other empirical source and must
not be quoted as evidence about real victims.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SyntheticLossConfig:
    """Mixture data-generating process used only for demonstrations/tests."""

    n_observations: int = 20_000
    tail_probability: float = 0.08
    lognormal_mu: float = 7.2
    lognormal_sigma: float = 1.1
    pareto_xm: float = 5_000.0
    pareto_alpha: float = 1.35
    seed: int = 20261214

    def as_dict(self) -> dict[str, float | int]:
        return {
            "n_observations": self.n_observations,
            "tail_probability": self.tail_probability,
            "lognormal_mu": self.lognormal_mu,
            "lognormal_sigma": self.lognormal_sigma,
            "pareto_xm": self.pareto_xm,
            "pareto_alpha": self.pareto_alpha,
            "seed": self.seed,
            "provenance": "synthetic demonstration data; not empirical evidence",
        }


def generate_synthetic_losses(
    config: SyntheticLossConfig | None = None,
) -> np.ndarray:
    """Generate positive synthetic losses from the documented mixture."""
    cfg = config or SyntheticLossConfig()
    if cfg.n_observations <= 0 or not 0 <= cfg.tail_probability <= 1:
        raise ValueError("Invalid synthetic-data configuration")
    rng = np.random.default_rng(cfg.seed)
    is_tail = rng.random(cfg.n_observations) < cfg.tail_probability
    body = rng.lognormal(cfg.lognormal_mu, cfg.lognormal_sigma, cfg.n_observations)
    # Inverse-CDF Pareto draws: xm / U^(1/alpha).
    uniforms = rng.random(cfg.n_observations)
    tail = cfg.pareto_xm / uniforms ** (1.0 / cfg.pareto_alpha)
    return np.where(is_tail, tail, body)
