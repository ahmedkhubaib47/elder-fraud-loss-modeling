#!/usr/bin/env python3
"""Run the synthetic-data demonstration end to end.

This script demonstrates software behavior only.  Its outputs are not
estimates of elder-fraud losses in the United States.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from elder_fraud import (  # noqa: E402
    SyntheticLossConfig,
    concentration_summary,
    fit_all,
    fit_gpd_pot,
    generate_synthetic_losses,
    hill_estimator,
    reimbursement_grid,
    underreporting_sensitivity,
)
from elder_fraud.plotting import plot_lorenz, plot_mean_excess, plot_severity_fits  # noqa: E402


def main() -> None:
    results_dir = REPO_ROOT / "results"
    figures_dir = results_dir / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)

    config = SyntheticLossConfig()
    losses = generate_synthetic_losses(config)
    fits = fit_all(losses)
    gpd = fit_gpd_pot(losses, threshold_quantile=0.95)

    fit_table = pd.DataFrame(
        [
            {
                "distribution": fit.name,
                "parameters": json.dumps(fit.parameters, sort_keys=True),
                "log_likelihood": fit.log_likelihood,
                "aic": fit.aic,
                "bic": fit.bic,
                "ks_statistic": fit.ks_statistic,
                "fitted_p90": fit.quantile(0.90),
                "fitted_p99": fit.quantile(0.99),
            }
            for fit in fits
        ]
    )
    fit_table.to_csv(results_dir / "distribution_fits.csv", index=False)

    sensitivity = underreporting_sensitivity(losses)
    sensitivity.to_csv(results_dir / "underreporting_sensitivity.csv", index=False)
    reimbursement = reimbursement_grid(losses)
    reimbursement.to_csv(results_dir / "reimbursement_grid.csv", index=False)

    plot_severity_fits(losses, fits, figures_dir / "severity_fits.png")
    plot_lorenz(losses, figures_dir / "loss_concentration.png")
    plot_mean_excess(losses, figures_dir / "mean_excess.png")

    summary = {
        "provenance": (
            "Synthetic demonstration data generated from documented parameters. "
            "Not an empirical estimate of elder-fraud losses."
        ),
        "synthetic_config": config.as_dict(),
        "sample": {
            "n_observations": int(losses.size),
            "median_loss": float(np.median(losses)),
            "mean_loss": float(np.mean(losses)),
            "p90_loss": float(np.quantile(losses, 0.90)),
            "p99_loss": float(np.quantile(losses, 0.99)),
            "maximum_loss": float(np.max(losses)),
        },
        "best_distribution_by_aic": fits[0].name,
        "distribution_fits": [asdict(fit) for fit in fits],
        "gpd_peaks_over_threshold": {
            **asdict(gpd),
            "return_level_1_in_100_observations": gpd.return_level(100),
            "return_level_1_in_1000_observations": gpd.return_level(1_000),
            "expected_shortfall_99pct": gpd.expected_shortfall(0.99),
            "hill_xi_k_500": hill_estimator(losses, 500),
            "hill_xi_k_1000": hill_estimator(losses, 1_000),
        },
        "concentration": concentration_summary(losses),
    }
    with open(results_dir / "demo_summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
