#!/usr/bin/env python3
"""Descriptive analysis of published FTC / FBI IC3 elder-fraud aggregates.

Reads the cited table in ``data/public_aggregates.csv`` (rebuild it with
``scripts/build_public_aggregates.py``) and writes tables, figures, and a
machine-readable summary under ``results/``.  No number here is a new
empirical estimate of true elder-fraud incidence: trend/composition results
describe *reported* aggregates, severity fits show what grouped published
counts can and cannot identify, and underreporting/reimbursement outputs
are labeled scenarios (plus a replication of the FTC's own published
underreporting arithmetic from its published inputs).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from elder_fraud.aggregate import (  # noqa: E402
    FTC_POPULATION,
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
from elder_fraud.plotting import (  # noqa: E402
    plot_ftc_bands,
    plot_grouped_fits,
    plot_ic3_composition,
    plot_ic3_trend,
    plot_underreporting_scenarios,
)
from elder_fraud.public_data import load_public_aggregates, select, single_value  # noqa: E402


def grouped_fit_table(fits, published: dict) -> pd.DataFrame:
    rows = []
    for fit in fits:
        rows.append({
            "family": fit.family,
            "parameters": json.dumps(fit.parameters, sort_keys=True),
            "grouped_log_likelihood": fit.log_likelihood,
            "implied_median": fit.quantile(0.50),
            "implied_mean": fit.mean,
            "implied_p90": fit.quantile(0.90),
            "implied_p99": fit.quantile(0.99),
            "implied_dollar_share_over_100k": fit.dollar_share_above(100_000),
            **published,
        })
    return pd.DataFrame(rows)


def main() -> None:
    results = REPO_ROOT / "results"
    figures = results / "figures"
    results.mkdir(parents=True, exist_ok=True)
    frame = load_public_aggregates()

    # ------------------------------------------------------------ IC3 trend
    trend = ic3_trend(frame)
    trend.to_csv(results / "public_ic3_trend.csv", index=False)
    plot_ic3_trend(trend, figures / "public_ic3_trend.png")
    first, last = trend.iloc[0], trend.iloc[-1]
    span = int(last["reference_year"] - first["reference_year"])
    ic3_summary = {
        "years": [int(first["reference_year"]), int(last["reference_year"])],
        "complaints_first": float(first["complaints"]),
        "complaints_last": float(last["complaints"]),
        "reported_losses_first": float(first["reported_losses"]),
        "reported_losses_last_rounded": float(last["reported_losses"]),
        "complaints_cagr": cagr(first["complaints"], last["complaints"], span),
        "reported_losses_cagr": cagr(
            first["reported_losses"], last["reported_losses"], span),
        "mean_loss_per_complaint_first": float(first["mean_loss_per_complaint"]),
        "mean_loss_per_complaint_last": float(last["mean_loss_per_complaint"]),
        "share_complainants_over_100k_2025": float(
            trend.loc[trend["reference_year"] == 2025,
                      "share_complainants_over_100k"].iloc[0]),
    }

    # ------------------------------------------------------- IC3 composition
    compositions = {}
    for year in (2022, 2023, 2024, 2025):
        composition = ic3_composition(frame, year)
        composition.to_csv(
            results / f"public_ic3_composition_{year}.csv", index=False)
        compositions[year] = composition
    plot_ic3_composition(compositions[2025], 2025,
                         figures / "public_ic3_composition_2025.png")
    comp2025 = compositions[2025]
    types2025 = comp2025[~comp2025["is_descriptor"]]
    ai_row = comp2025[comp2025["category"] == "descriptor: AI Related"].iloc[0]
    crypto_row = comp2025[
        comp2025["category"] == "descriptor: Cryptocurrency"].iloc[0]
    composition_summary = {
        "top_crime_type_2025": str(types2025.iloc[0]["category"]),
        "top_crime_type_share_of_crime_type_losses_2025": float(
            types2025.iloc[0]["share_of_crime_type_losses"]),
        "top3_share_of_crime_type_losses_2025": float(
            types2025.head(3)["share_of_crime_type_losses"].sum()),
        "crime_type_losses_sum_vs_headline_2025": float(
            comp2025.attrs["crime_type_losses_sum"]
            / comp2025.attrs["headline_losses"]),
        "crime_type_complaints_sum_vs_headline_2025": float(
            comp2025.attrs["crime_type_complaints_sum"]
            / comp2025.attrs["headline_complaints"]),
        "ai_descriptor_complaints_60plus_2025": float(ai_row["complaints"]),
        "ai_descriptor_losses_60plus_2025": float(ai_row["reported_losses"]),
        "ai_descriptor_share_of_headline_losses_2025": float(
            ai_row["share_of_headline_losses"]),
        "ai_descriptor_mean_loss_per_complaint_2025": float(
            ai_row["mean_loss_per_complaint"]),
        "crypto_descriptor_share_of_headline_losses_2025": float(
            crypto_row["share_of_headline_losses"]),
        "note": "Descriptors overlap crime types; AI descriptor first "
                "captured in 2025 and victims often do not know AI was "
                "involved, so it is a floor on AI involvement in reported "
                "complaints, not a measure of AI-enabled incidence.",
    }

    # ------------------------------------------------------------ FTC trend
    ftc = ftc_trend(frame)
    ftc.to_csv(results / "public_ftc_trend.csv", index=False)
    plot_ftc_bands(ftc, figures / "public_ftc_bands.png")
    ftc_summary = {
        "reported_losses_approx_by_year": {
            str(int(r.reference_year)): float(r.reported_losses_approx)
            for r in ftc.dropna(subset=["reported_losses_approx"]).itertuples()
        },
        "loss_precision_by_year": {
            str(int(r.reference_year)): str(r.loss_precision)
            for r in ftc.dropna(subset=["reported_losses_approx"]).itertuples()
        },
        "band_counts_by_year": {
            str(int(row["reference_year"])): {
                "under_10000": float(row["<10000"]),
                "10000_to_100000": float(row["10000_to_100000"]),
                "over_100000": float(row["over_100000"]),
            }
            for _, row in ftc.dropna(
                subset=["loss_reports_from_bands"]).iterrows()
        },
    }

    # ------------------------------------------- grouped severity calibration
    severity_summary: dict[str, object] = {}
    fits_by_year = {}
    for year in (2024, 2025):
        row = ftc[ftc["reference_year"] == year].iloc[0]
        counts = np.array([row["<10000"], row["10000_to_100000"],
                           row["over_100000"]], dtype=float)
        fits = fit_grouped_severity(np.array([10_000.0, 100_000.0]), counts)
        fits_by_year[year] = fits
        published = {
            "published_median": float(row["median_reported_loss"]),
            "published_mean_approx": float(
                row["mean_loss_per_loss_report_approx"]),
            "published_dollar_share_over_100k": float(
                row["share_losses_over_100k"]),
        }
        table = grouped_fit_table(fits, published)
        table.to_csv(results / f"public_grouped_severity_ftc_{year}.csv",
                     index=False)
        plot_grouped_fits(
            fits, [10_000.0, 100_000.0], counts / counts.sum(),
            figures / f"public_grouped_severity_ftc_{year}.png",
            f"Grouped severity fits, FTC 60+ loss bands {year}")
        total_reports = counts.sum()
        severity_summary[str(year)] = {
            **published,
            "loss_reports": float(total_reports),
            "share_reports_over_100k": float(counts[2] / total_reports),
            "pareto_alpha_from_10k_100k_exceedance_ratio":
                pareto_alpha_from_tail_ratio(
                    10_000, 100_000,
                    float((counts[1] + counts[2]) / total_reports),
                    float(counts[2] / total_reports)),
            "lognormal_sigma_from_median_and_mean":
                lognormal_sigma_from_median_and_mean(
                    published["published_median"],
                    published["published_mean_approx"]),
            "lognormal_sigma_from_median_and_tail_over_100k":
                lognormal_sigma_from_median_and_tail(
                    published["published_median"], 100_000,
                    float(counts[2] / total_reports)),
            "fits": table.to_dict(orient="records"),
            "identification_note": (
                "Three published bands give two free shares; every "
                "two-parameter family saturates the grouped likelihood "
                "exactly, yet implied medians/means/tail dollar shares "
                "disagree with each other and with the published median, "
                "approximate mean, and top-band dollar share. Aggregates "
                "alone do not identify the severity distribution."),
        }

    # Finer grouped distribution: CSN Data Book 2024, all ages (not 60+).
    band_rows = select(
        frame, source_contains="FTC",
        population="all ages reporting to Consumer Sentinel",
        metric="loss_reports")
    band_rows = band_rows[band_rows["category"].str.startswith("loss size band")]
    edges = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 2000, 3000,
             4000, 5000, 6000, 7000, 8000, 9000, 10000]
    order = ["1_to_100", "101_to_200", "201_to_300", "301_to_400",
             "401_to_500", "501_to_600", "601_to_700", "701_to_800",
             "801_to_900", "901_to_1000", "1001_to_2000", "2001_to_3000",
             "3001_to_4000", "4001_to_5000", "5001_to_6000", "6001_to_7000",
             "7001_to_8000", "8001_to_9000", "9001_to_10000", "over_10000"]
    counts_by_band = {
        r.category.replace("loss size band ", ""): float(r.value)
        for r in band_rows.itertuples()
    }
    csn_counts = np.array([counts_by_band[b] for b in order], dtype=float)
    csn_fits = fit_grouped_severity(np.array(edges, dtype=float), csn_counts)
    csn_total_losses = single_value(
        frame, source_contains="FTC",
        population="all ages reporting to Consumer Sentinel",
        category="all fraud types", metric="reported_losses", year=2024)
    csn_loss_reports = single_value(
        frame, source_contains="FTC",
        population="all ages reporting to Consumer Sentinel",
        category="all fraud types", metric="loss_reports", year=2024)
    csn_table = grouped_fit_table(csn_fits, {
        "published_median": 497.0,
        "published_mean_approx": float(csn_total_losses / csn_loss_reports),
        "published_dollar_share_over_100k": float("nan"),
    })
    csn_table.to_csv(results / "public_grouped_severity_csn2024_all_ages.csv",
                     index=False)
    plot_grouped_fits(
        csn_fits, edges, csn_counts / csn_counts.sum(),
        figures / "public_grouped_severity_csn2024_all_ages.png",
        "Grouped severity fits, CSN 2024 amount-lost bands (all ages)")
    severity_summary["csn2024_all_ages"] = {
        "population_note": "All ages, not older adults; included because "
                           "its 20 published bands show what finer grouping "
                           "does and does not pin down.",
        "loss_reports_in_bands": float(csn_counts.sum()),
        "published_median": 497.0,
        "published_mean": float(csn_total_losses / csn_loss_reports),
        "fits": csn_table.to_dict(orient="records"),
    }

    # ---------------------------------------------------------- underreporting
    replication = {}
    for year in (2024, 2025):
        under = single_value(
            frame, source_contains="FTC",
            population=("all ages reporting to Consumer Sentinel "
                        "(incl. IC3-contributed subset)"),
            category="loss size band under_1000",
            metric="reported_losses", year=year)
        over = single_value(
            frame, source_contains="FTC",
            population=("all ages reporting to Consumer Sentinel "
                        "(incl. IC3-contributed subset)"),
            category="loss size band 1000_or_more",
            metric="reported_losses", year=year)
        published_high = single_value(
            frame, source_contains="FTC",
            population="all ages (estimated, incl. unreported)",
            category="all fraud types",
            metric="estimated_total_cost_high", year=year)
        replicated = ftc_underreporting_estimate(under, over, method="high")
        replication[str(year)] = {
            "replicated_high_estimate_all_ages": replicated,
            "published_high_estimate_all_ages": published_high,
            "relative_difference": float(
                replicated / published_high - 1.0),
        }
    under_2024 = single_value(
        frame, source_contains="FTC",
        population=("all ages reporting to Consumer Sentinel "
                    "(incl. IC3-contributed subset)"),
        category="loss size band under_1000", metric="reported_losses",
        year=2024)
    mid_2024 = single_value(
        frame, source_contains="FTC",
        population=("all ages reporting to Consumer Sentinel "
                    "(incl. IC3-contributed subset)"),
        category="loss size band 1000_to_10000", metric="reported_losses",
        year=2024)
    top_2024 = single_value(
        frame, source_contains="FTC",
        population=("all ages reporting to Consumer Sentinel "
                    "(incl. IC3-contributed subset)"),
        category="loss size band 10000_or_more", metric="reported_losses",
        year=2024)
    published_conservative_2024 = single_value(
        frame, source_contains="FTC",
        population="all ages (estimated, incl. unreported)",
        category="all fraud types",
        metric="estimated_total_cost_conservative", year=2024)
    replicated_conservative = ftc_underreporting_estimate(
        under_2024, reported_1000_to_10000=mid_2024,
        reported_10000_or_more=top_2024, method="conservative")
    replication["2024_conservative"] = {
        "replicated_conservative_estimate_all_ages": replicated_conservative,
        "published_conservative_estimate_all_ages":
            published_conservative_2024,
        "relative_difference": float(
            replicated_conservative / published_conservative_2024 - 1.0),
    }

    reported_2025 = float(
        ftc.loc[ftc["reference_year"] == 2025,
                "reported_losses_approx"].iloc[0])
    grid = underreporting_scenario_grid(reported_2025)
    grid.to_csv(results / "public_underreporting_scenarios.csv", index=False)
    ftc_low_2025 = single_value(
        frame, source_contains="FTC",
        population="consumers aged 60+ (estimated, incl. unreported)",
        category="all fraud types",
        metric="estimated_total_cost_conservative", year=2025)
    ftc_high_2025 = single_value(
        frame, source_contains="FTC",
        population="consumers aged 60+ (estimated, incl. unreported)",
        category="all fraud types",
        metric="estimated_total_cost_high", year=2025)
    plot_underreporting_scenarios(
        grid, ftc_low_2025, ftc_high_2025, reported_2025,
        figures / "public_underreporting_scenarios.png")
    underreporting_summary = {
        "ftc_published_older_adult_estimate_range_2025": [
            ftc_low_2025, ftc_high_2025],
        "implied_multiplier_vs_reported_approx_2025": [
            ftc_low_2025 / reported_2025, ftc_high_2025 / reported_2025],
        "replication_of_ftc_all_age_arithmetic": replication,
        "scenario_grid_status": "Flat-rate grid is an assumption display, "
                                "not an estimate; see "
                                "public_underreporting_scenarios.csv.",
    }

    # ------------------------------------------------- reimbursement scenarios
    reimbursement = reimbursement_scenarios_from_fits(fits_by_year[2024])
    reimbursement.to_csv(results / "public_reimbursement_scenarios.csv",
                         index=False)
    reimbursement_summary = {
        "basis": "Severity families fitted to FTC 2024 older-adult loss "
                 "bands; universal eligibility; no behavioral response.",
        "share_of_dollars_reimbursed_range_by_design": {
            f"coverage={cov}, deductible={ded}, cap={cap}": [
                float(group["share_of_dollars_reimbursed"].min()),
                float(group["share_of_dollars_reimbursed"].max()),
            ]
            for (cov, ded, cap), group in reimbursement.groupby(
                ["coverage_rate", "deductible", "cap"])
        },
        "mean_reimbursement_per_loss_report_range_by_design": {
            f"coverage={cov}, deductible={ded}, cap={cap}": [
                float(group["mean_reimbursement_per_loss_report"].min()),
                float(group["mean_reimbursement_per_loss_report"].max()),
            ]
            for (cov, ded, cap), group in reimbursement.groupby(
                ["coverage_rate", "deductible", "cap"])
        },
        "identification_note": (
            "Capped mean reimbursement per loss report is comparatively "
            "stable across families, while the share of total dollars "
            "reimbursed is not: the cap truncates exactly the tail that "
            "grouped aggregates cannot identify (one fitted family has "
            "infinite mean)."),
        "status": "Scenario range across severity families; the spread is "
                  "model uncertainty the aggregates cannot resolve.",
    }

    summary = {
        "provenance": (
            "Descriptive analysis of published FTC and FBI IC3 aggregates "
            "in data/public_aggregates.csv (each row cited with source URL "
            "and access date 2026-12-15). Reported losses are not incidence "
            "and FTC/IC3 totals must not be added together."),
        "n_cited_aggregate_rows": int(len(frame)),
        "ic3_trend": ic3_summary,
        "ic3_composition": composition_summary,
        "ftc_trend": ftc_summary,
        "grouped_severity": severity_summary,
        "underreporting": underreporting_summary,
        "reimbursement_scenarios": reimbursement_summary,
    }
    with open(results / "public_summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, default=float)
    print(json.dumps(summary, indent=2, default=float)[:6000])
    print("... full summary in results/public_summary.json")


if __name__ == "__main__":
    main()
