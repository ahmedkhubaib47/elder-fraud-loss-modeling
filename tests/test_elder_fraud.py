"""Estimator-recovery and accounting tests on simulated data."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from elder_fraud import (  # noqa: E402
    SyntheticLossConfig,
    concentration_summary,
    fit_burr,
    fit_gpd_pot,
    fit_lognormal,
    fit_pareto,
    generate_synthetic_losses,
    gini,
    hill_estimator,
    reimbursement_simulation,
    top_share,
    underreporting_sensitivity,
)
from elder_fraud.evt import simulate_gpd  # noqa: E402


class DistributionRecoveryTests(unittest.TestCase):
    def test_lognormal_parameter_recovery(self) -> None:
        rng = np.random.default_rng(7)
        losses = rng.lognormal(mean=7.0, sigma=0.9, size=30_000)
        fit = fit_lognormal(losses)
        self.assertAlmostEqual(fit.parameters["mu"], 7.0, delta=0.03)
        self.assertAlmostEqual(fit.parameters["sigma"], 0.9, delta=0.03)

    def test_pareto_parameter_recovery(self) -> None:
        rng = np.random.default_rng(11)
        losses = 1_000.0 / rng.random(30_000) ** (1.0 / 1.6)
        fit = fit_pareto(losses, xm=1_000.0)
        self.assertAlmostEqual(fit.parameters["alpha"], 1.6, delta=0.05)

    def test_burr_fit_is_finite_and_ordered(self) -> None:
        losses = stats.burr12.rvs(
            c=2.0, d=1.5, scale=2_000, size=12_000, random_state=13
        )
        fit = fit_burr(losses)
        self.assertTrue(np.isfinite(fit.aic))
        self.assertLess(fit.quantile(0.90), fit.quantile(0.99))
        self.assertAlmostEqual(fit.parameters["c"], 2.0, delta=0.35)
        self.assertAlmostEqual(fit.parameters["d"], 1.5, delta=0.35)

    def test_synthetic_generator_is_reproducible(self) -> None:
        config = SyntheticLossConfig(n_observations=500, seed=99)
        first = generate_synthetic_losses(config)
        second = generate_synthetic_losses(config)
        np.testing.assert_allclose(first, second)
        self.assertTrue(np.all(first > 0))


class ExtremeValueTests(unittest.TestCase):
    def test_gpd_shape_recovery(self) -> None:
        # A full sample whose upper tail is GPD-like: simulate exceedances
        # above a known threshold and embed them in a larger body sample.
        rng = np.random.default_rng(17)
        body = rng.lognormal(7.0, 0.7, 19_000)
        tail = simulate_gpd(
            1_000, threshold=8_000, shape_xi=0.35, scale_beta=4_000, seed=19
        )
        losses = np.concatenate([body, tail])
        fit = fit_gpd_pot(losses, threshold_quantile=0.95)
        self.assertGreater(fit.shape_xi, 0.05)
        self.assertLess(fit.shape_xi, 0.75)
        self.assertGreater(fit.return_level(1_000), fit.threshold)
        self.assertGreater(fit.expected_shortfall(0.99), fit.return_level(100))

    def test_hill_estimator_on_pareto(self) -> None:
        rng = np.random.default_rng(23)
        losses = 500.0 / rng.random(40_000) ** (1.0 / 2.0)  # xi = 0.5
        self.assertAlmostEqual(hill_estimator(losses, 1_000), 0.5, delta=0.08)


class ConcentrationAndScenarioTests(unittest.TestCase):
    def test_equal_losses_have_zero_gini(self) -> None:
        self.assertAlmostEqual(gini(np.repeat(100.0, 100)), 0.0, places=12)
        self.assertAlmostEqual(top_share(np.repeat(100.0, 100), 0.10), 0.10)

    def test_concentration_summary_bounds(self) -> None:
        summary = concentration_summary(generate_synthetic_losses())
        self.assertGreater(summary["gini"], 0.0)
        self.assertLess(summary["gini"], 1.0)
        self.assertLess(summary["top_1pct_share"], summary["top_10pct_share"])

    def test_underreporting_scaling(self) -> None:
        table = underreporting_sensitivity(
            np.array([100.0, 300.0]), reporting_rates=[1.0, 0.25]
        )
        self.assertEqual(table.loc[1, "implied_victim_count"], 8.0)
        self.assertEqual(table.loc[1, "implied_total_loss"], 1_600.0)

    def test_reimbursement_accounting(self) -> None:
        result = reimbursement_simulation(
            np.array([100.0, 1_000.0, 10_000.0]),
            coverage_rate=0.8,
            deductible=100.0,
            cap=5_000.0,
        )
        # 0 + 0.8*900 + min(5000, 0.8*9900) = 720 + 5000.
        self.assertAlmostEqual(result["total_reimbursed"], 5_720.0)
        self.assertLess(result["share_of_dollars_reimbursed"], 1.0)


if __name__ == "__main__":
    unittest.main()
