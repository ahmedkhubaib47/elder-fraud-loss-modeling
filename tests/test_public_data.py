"""Tests for the cited public-aggregates table and aggregate analysis.

Grouped-fit recovery tests use synthetic band counts generated from known
parameters (labeled as such); they test the estimator, not any empirical
claim.  Table tests check the citation/schema contract and a few
reconciliation identities that must hold for the transcribed FTC/IC3
figures (e.g. FTC loss-size bands sum to the published loss-report total).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from elder_fraud.aggregate import (  # noqa: E402
    cagr,
    fit_grouped_severity,
    ftc_trend,
    ftc_underreporting_estimate,
    ic3_composition,
    ic3_trend,
    lognormal_sigma_from_median_and_mean,
    lognormal_sigma_from_median_and_tail,
    pareto_alpha_from_tail_ratio,
    reimbursement_scenarios_from_fits,
    underreporting_scenario_grid,
)
from elder_fraud.public_data import (  # noqa: E402
    PublicDataError,
    load_public_aggregates,
    select,
    single_value,
    validate_public_aggregates,
)


class PublicTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frame = load_public_aggregates()

    def test_table_loads_and_every_row_is_cited(self) -> None:
        self.assertGreater(len(self.frame), 300)
        self.assertTrue(self.frame["url"].str.startswith("https://").all())
        self.assertTrue(
            self.frame["url"].str.contains(r"ftc\.gov|ic3\.gov").all())
        self.assertTrue((self.frame["access_date"] == "2026-12-15").all())

    def test_validator_rejects_missing_citation(self) -> None:
        broken = self.frame.copy()
        broken.loc[0, "url"] = ""
        with self.assertRaises(PublicDataError):
            validate_public_aggregates(broken)

    def test_validator_rejects_duplicate_series_row(self) -> None:
        duplicated = pd.concat([self.frame, self.frame.iloc[[0]]],
                               ignore_index=True)
        with self.assertRaises(PublicDataError):
            validate_public_aggregates(duplicated)

    def test_validator_rejects_share_above_one(self) -> None:
        broken = self.frame.copy()
        mask = broken["metric"] == "share_of_reported_losses"
        broken.loc[mask, "value"] = 1.5
        with self.assertRaises(PublicDataError):
            validate_public_aggregates(broken)

    def test_ic3_trend_years_monotonic_and_mean_consistent(self) -> None:
        trend = ic3_trend(self.frame)
        self.assertEqual(list(trend["reference_year"]),
                         [2019, 2020, 2021, 2022, 2023, 2024, 2025])
        np.testing.assert_allclose(
            trend["mean_loss_per_complaint"],
            trend["reported_losses"] / trend["complaints"])
        # Published IC3 average loss equals total/complaints except 2024,
        # whose denominator is undocumented (see data notes).
        for year in (2022, 2023, 2025):
            published = single_value(
                self.frame, source_contains="IC3",
                population="complainants aged 60+",
                category="all crime types",
                metric="published_average_loss", year=year)
            computed = float(trend.loc[trend["reference_year"] == year,
                                       "mean_loss_per_complaint"].iloc[0])
            self.assertAlmostEqual(published, computed, delta=5.0)  # published averages are rounded

    def test_ftc_bands_sum_to_published_loss_reports_2024(self) -> None:
        trend = ftc_trend(self.frame)
        row = trend[trend["reference_year"] == 2024].iloc[0]
        self.assertEqual(row["loss_reports_from_bands"], 109_580)
        published = single_value(
            self.frame, source_contains="FTC",
            population=("consumers aged 60+ reporting to Consumer Sentinel "
                        "(age provided)"),
            category="all fraud types", metric="loss_reports", year=2024)
        self.assertEqual(published, 109_580)

    def test_csn_age_bands_reconcile_with_older_adult_totals(self) -> None:
        reports = sum(
            single_value(
                self.frame, source_contains="FTC",
                population=f"consumers aged {band} reporting to Consumer Sentinel",
                category="all fraud types", metric="fraud_reports", year=2024)
            for band in ("60-69", "70-79", "80 and over"))
        # CSN age table (420,159) vs Protecting Older Consumers (421,031):
        # close but not identical; the gap is documented, not forced.
        self.assertAlmostEqual(reports, 420_159)
        self.assertLess(abs(reports - 421_031) / 421_031, 0.01)

    def test_ic3_composition_descriptors_flagged_and_shares_bounded(self) -> None:
        composition = ic3_composition(self.frame, 2025)
        ai = composition[composition["category"] == "descriptor: AI Related"]
        self.assertEqual(len(ai), 1)
        self.assertTrue(bool(ai.iloc[0]["is_descriptor"]))
        types = composition[~composition["is_descriptor"]]
        self.assertAlmostEqual(
            float(types["share_of_crime_type_losses"].sum()), 1.0, places=9)
        self.assertEqual(types.iloc[0]["category"], "Investment")

    def test_ai_descriptor_absent_before_2025_not_zero(self) -> None:
        rows = select(self.frame, source_contains="IC3",
                      category="descriptor: AI Related", metric="complaints")
        years = set(rows["reference_year"])
        self.assertEqual(years, {2025})


class AggregateMathTests(unittest.TestCase):
    def test_cagr(self) -> None:
        self.assertAlmostEqual(cagr(100.0, 121.0, 2), 0.10, places=12)
        with self.assertRaises(ValueError):
            cagr(0.0, 1.0, 1)

    def test_lognormal_sigma_identities_recover_known_sigma(self) -> None:
        mu, sigma = 7.0, 1.8
        median = float(np.exp(mu))
        mean = float(np.exp(mu + sigma**2 / 2))
        self.assertAlmostEqual(
            lognormal_sigma_from_median_and_mean(median, mean), sigma,
            places=10)
        tail = float(1 - stats.lognorm.cdf(100_000, s=sigma, scale=np.exp(mu)))
        self.assertAlmostEqual(
            lognormal_sigma_from_median_and_tail(median, 100_000, tail),
            sigma, places=10)

    def test_pareto_alpha_from_tail_ratio_recovers_known_alpha(self) -> None:
        alpha, xm = 1.4, 1_000.0
        p_low = (xm / 10_000) ** alpha
        p_high = (xm / 100_000) ** alpha
        self.assertAlmostEqual(
            pareto_alpha_from_tail_ratio(10_000, 100_000, p_low, p_high),
            alpha, places=10)

    def test_ftc_underreporting_replication_arithmetic(self) -> None:
        # FTC published all-age estimates for 2024: $195.9bn (high) and
        # $31.3bn (conservative), from footnoted bracket inputs.
        high = ftc_underreporting_estimate(154e6, 12.6e9, method="high")
        self.assertAlmostEqual(high / 195.9e9, 1.0, delta=0.002)
        conservative = ftc_underreporting_estimate(
            154e6, reported_1000_to_10000=791e6,
            reported_10000_or_more=11.8e9, method="conservative")
        self.assertAlmostEqual(conservative / 31.3e9, 1.0, delta=0.002)
        with self.assertRaises(ValueError):
            ftc_underreporting_estimate(1.0, method="high")

    def test_underreporting_grid_arithmetic_and_label(self) -> None:
        grid = underreporting_scenario_grid(3e9, (0.5, 0.05))
        self.assertEqual(list(grid["implied_total_scenario"]), [6e9, 60e9])
        self.assertTrue(
            grid["status"].str.contains("not an estimate").all())
        with self.assertRaises(ValueError):
            underreporting_scenario_grid(3e9, (0.0,))


class GroupedSeverityTests(unittest.TestCase):
    def test_grouped_lognormal_recovery_on_synthetic_bands(self) -> None:
        # Synthetic band counts from a known lognormal (estimator test only).
        edges = np.array([100, 500, 1_000, 5_000, 10_000, 50_000, 100_000],
                         dtype=float)
        bounds = np.concatenate(([0.0], edges, [np.inf]))
        probs = np.diff(stats.lognorm.cdf(bounds, s=1.6, scale=np.exp(7.0)))
        counts = np.round(probs * 200_000)
        fits = fit_grouped_severity(edges, counts, families=("lognormal",))
        fit = fits[0]
        self.assertAlmostEqual(fit.parameters["mu"], 7.0, delta=0.03)
        self.assertAlmostEqual(fit.parameters["sigma"], 1.6, delta=0.03)
        np.testing.assert_allclose(fit.fitted_shares, counts / counts.sum(),
                                   atol=0.002)

    def test_grouped_weibull_recovery_on_synthetic_bands(self) -> None:
        edges = np.array([100, 1_000, 10_000, 100_000], dtype=float)
        bounds = np.concatenate(([0.0], edges, [np.inf]))
        probs = np.diff(stats.weibull_min.cdf(bounds, c=0.5, scale=3_000))
        counts = np.round(probs * 100_000)
        fit = fit_grouped_severity(edges, counts, families=("weibull",))[0]
        self.assertAlmostEqual(fit.parameters["shape"], 0.5, delta=0.03)
        self.assertAlmostEqual(fit.parameters["scale"], 3_000, delta=150)

    def test_three_bands_saturate_but_families_disagree(self) -> None:
        # The identification problem in miniature, on the published FTC
        # 2024 older-adult band counts: equal grouped likelihood, very
        # different implied medians.
        counts = np.array([84_776, 19_679, 5_125], dtype=float)
        fits = fit_grouped_severity(
            np.array([10_000.0, 100_000.0]), counts,
            families=("lognormal", "weibull", "gamma"))
        likelihoods = [f.log_likelihood for f in fits]
        self.assertLess(max(likelihoods) - min(likelihoods), 0.5)
        medians = [f.quantile(0.5) for f in fits]
        self.assertGreater(max(medians) / min(medians), 3.0)
        for fit in fits:
            np.testing.assert_allclose(
                fit.fitted_shares, counts / counts.sum(), atol=0.001)

    def test_grouped_fit_input_validation(self) -> None:
        with self.assertRaises(ValueError):
            fit_grouped_severity(np.array([100.0]), np.array([10.0]))
        with self.assertRaises(ValueError):
            fit_grouped_severity(np.array([100.0, 50.0]),
                                 np.array([1.0, 2.0, 3.0]))

    def test_reimbursement_scenario_bounds_and_label(self) -> None:
        counts = np.array([84_776, 19_679, 5_125], dtype=float)
        fits = fit_grouped_severity(
            np.array([10_000.0, 100_000.0]), counts,
            families=("weibull",))
        table = reimbursement_scenarios_from_fits(fits, size=50_000)
        self.assertTrue(table["share_of_dollars_reimbursed"].between(0, 1).all())
        self.assertTrue(table["status"].str.contains("not an empirical").all())
        # A higher cap cannot reimburse less per loss report.
        by_cap = table.sort_values("cap")
        capped = by_cap[by_cap["coverage_rate"] == 0.8]
        self.assertLessEqual(
            float(capped.iloc[0]["mean_reimbursement_per_loss_report"]),
            float(capped.iloc[-1]["mean_reimbursement_per_loss_report"]))


if __name__ == "__main__":
    unittest.main()
