"""Descriptive analysis of published elder-fraud aggregates.

Everything here operates on the cited table in ``data/public_aggregates.csv``
(FTC Consumer Sentinel / Protecting Older Consumers and FBI IC3 annual and
elder-fraud reports).  Three ground rules, enforced by how the functions are
written and labeled:

1. **Descriptive, not causal.**  Growth rates and shares describe what was
   *reported* to two different reporting systems.  They do not estimate
   incidence, and FTC and IC3 totals must never be added together (different
   populations, overlapping reports, different age capture).
2. **Aggregates do not identify a severity distribution.**  Grouped-data
   fits below match a handful of published band counts / quantiles.  Several
   families can match those points while implying very different means and
   tail shares; that disagreement is reported, not hidden.
3. **Scenarios are labeled scenarios.**  Underreporting multipliers and
   reimbursement simulations are arithmetic under stated assumptions, except
   where the FTC's own published estimates are replicated from its published
   inputs.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import optimize, special, stats

from .public_data import select, single_value

IC3_POPULATION = "complainants aged 60+"
FTC_POPULATION = (
    "consumers aged 60+ reporting to Consumer Sentinel (age provided)"
)


# --------------------------------------------------------------------- trend
def ic3_trend(frame: pd.DataFrame) -> pd.DataFrame:
    """IC3 60+ complaints, reported losses, and mean loss per complaint."""
    complaints = select(frame, source_contains="IC3", population=IC3_POPULATION,
                        category="all crime types", metric="complaints")
    losses = select(frame, source_contains="IC3", population=IC3_POPULATION,
                    category="all crime types", metric="reported_losses")
    table = complaints[["reference_year", "value"]].rename(
        columns={"value": "complaints"}).merge(
        losses[["reference_year", "value", "precision"]].rename(
            columns={"value": "reported_losses", "precision": "loss_precision"}),
        on="reference_year")
    table = table.sort_values("reference_year").reset_index(drop=True)
    table["mean_loss_per_complaint"] = (
        table["reported_losses"] / table["complaints"])
    for column in ("complaints", "reported_losses", "mean_loss_per_complaint"):
        table[f"{column}_yoy_pct"] = table[column].pct_change() * 100.0
    over_100k = select(frame, source_contains="IC3", population=IC3_POPULATION,
                       category="all crime types",
                       metric="complainants_losing_over_100k")
    table = table.merge(
        over_100k[["reference_year", "value"]].rename(
            columns={"value": "complainants_over_100k"}),
        on="reference_year", how="left")
    table["share_complainants_over_100k"] = (
        table["complainants_over_100k"] / table["complaints"])
    return table


def cagr(first: float, last: float, years: float) -> float:
    """Compound annual growth rate between two positive values."""
    if first <= 0 or last <= 0 or years <= 0:
        raise ValueError("cagr requires positive values and years")
    return float((last / first) ** (1.0 / years) - 1.0)


def ftc_trend(frame: pd.DataFrame) -> pd.DataFrame:
    """FTC older-adult reported losses and loss-size band composition.

    Headline FTC loss totals are publisher-rounded ("about $600 million",
    "over $3 billion"), so growth computed from them is approximate and is
    labeled as such wherever it is reported.
    """
    losses = select(frame, source_contains="FTC", population=FTC_POPULATION,
                    category="all fraud types", metric="reported_losses")
    table = losses[["reference_year", "value", "precision"]].rename(
        columns={"value": "reported_losses_approx",
                 "precision": "loss_precision"})
    bands = {}
    for band in ("<10000", "10000_to_100000", "over_100000"):
        rows = select(frame, source_contains="FTC", population=FTC_POPULATION,
                      category=f"loss size band {band}", metric="loss_reports")
        bands[band] = rows.set_index("reference_year")["value"]
    band_table = pd.DataFrame(bands)
    band_table["loss_reports_from_bands"] = band_table.sum(axis=1)
    for band in ("<10000", "10000_to_100000", "over_100000"):
        band_table[f"share_reports_{band}"] = (
            band_table[band] / band_table["loss_reports_from_bands"])
    table = table.merge(band_table, left_on="reference_year",
                        right_index=True, how="outer")
    medians = select(frame, source_contains="FTC", population=FTC_POPULATION,
                     category="all fraud types", metric="median_reported_loss")
    table = table.merge(
        medians[["reference_year", "value"]].rename(
            columns={"value": "median_reported_loss"}),
        on="reference_year", how="left")
    top_share = select(frame, source_contains="FTC", population=FTC_POPULATION,
                       category="loss size band over_100000",
                       metric="share_of_reported_losses")
    table = table.merge(
        top_share[["reference_year", "value"]].rename(
            columns={"value": "share_losses_over_100k"}),
        on="reference_year", how="left")
    table["mean_loss_per_loss_report_approx"] = (
        table["reported_losses_approx"] / table["loss_reports_from_bands"])
    return table.sort_values("reference_year").reset_index(drop=True)


# --------------------------------------------------------------- composition
def ic3_composition(frame: pd.DataFrame, year: int) -> pd.DataFrame:
    """IC3 60+ crime-type composition for one year (descriptors separate).

    Crime-type rows do not sum exactly to the headline total (they fall
    short in 2023-2025 and exceed it in 2022, consistent with some
    complaints carrying multiple or no crime type).  Shares are therefore
    given against both the sum of crime-type rows and the headline total.
    """
    counts = select(frame, source_contains="IC3", population=IC3_POPULATION,
                    metric="complaints", year=year)
    losses = select(frame, source_contains="IC3", population=IC3_POPULATION,
                    metric="reported_losses", year=year)
    table = counts[["category", "value"]].rename(
        columns={"value": "complaints"}).merge(
        losses[["category", "value"]].rename(columns={"value": "reported_losses"}),
        on="category")
    table = table[table["category"] != "all crime types"].copy()
    table["is_descriptor"] = table["category"].str.startswith("descriptor:")
    headline_complaints = single_value(
        frame, source_contains="IC3", population=IC3_POPULATION,
        category="all crime types", metric="complaints", year=year)
    headline_losses = single_value(
        frame, source_contains="IC3", population=IC3_POPULATION,
        category="all crime types", metric="reported_losses", year=year)
    types = table[~table["is_descriptor"]]
    table["share_of_crime_type_losses"] = np.where(
        table["is_descriptor"], np.nan,
        table["reported_losses"] / types["reported_losses"].sum())
    table["share_of_headline_losses"] = (
        table["reported_losses"] / headline_losses)
    table["share_of_headline_complaints"] = (
        table["complaints"] / headline_complaints)
    table["mean_loss_per_complaint"] = (
        table["reported_losses"] / table["complaints"])
    table.attrs["headline_complaints"] = headline_complaints
    table.attrs["headline_losses"] = headline_losses
    table.attrs["crime_type_complaints_sum"] = float(types["complaints"].sum())
    table.attrs["crime_type_losses_sum"] = float(types["reported_losses"].sum())
    return table.sort_values("reported_losses", ascending=False).reset_index(drop=True)


# ------------------------------------------------------- grouped severity fit
_FAMILIES = ("lognormal", "weibull", "gamma", "burr12")


def _family_cdf(name: str, params: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Closed-form CDFs (fast enough for grouped-likelihood optimization)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    positive = x > 0
    finite = positive & np.isfinite(x)
    out[np.isinf(x)] = 1.0
    if name == "lognormal":
        mu, sigma = params
        z = (np.log(x[finite]) - mu) / (sigma * np.sqrt(2.0))
        out[finite] = 0.5 * (1.0 + special.erf(z))
    elif name == "weibull":
        shape, scale = params
        out[finite] = 1.0 - np.exp(-((x[finite] / scale) ** shape))
    elif name == "gamma":
        shape, scale = params
        out[finite] = special.gammainc(shape, x[finite] / scale)
    elif name == "burr12":
        c, d, scale = params
        out[finite] = 1.0 - (1.0 + (x[finite] / scale) ** c) ** (-d)
    else:
        raise ValueError(f"unknown family: {name}")
    return out


def _family_ppf(name: str, params: np.ndarray, q: float) -> float:
    if name == "lognormal":
        return float(stats.lognorm.ppf(q, s=params[1], scale=np.exp(params[0])))
    if name == "weibull":
        return float(stats.weibull_min.ppf(q, c=params[0], scale=params[1]))
    if name == "gamma":
        return float(stats.gamma.ppf(q, a=params[0], scale=params[1]))
    return float(stats.burr12.ppf(q, c=params[0], d=params[1], scale=params[2]))


def _family_mean(name: str, params: np.ndarray) -> float:
    if name == "lognormal":
        return float(np.exp(params[0] + params[1] ** 2 / 2.0))
    if name == "weibull":
        return float(stats.weibull_min.mean(c=params[0], scale=params[1]))
    if name == "gamma":
        return float(params[0] * params[1])
    c, d, scale = params
    return float(stats.burr12.mean(c=c, d=d, scale=scale))


def _family_rvs(name: str, params: np.ndarray, size: int,
                rng: np.random.Generator) -> np.ndarray:
    if name == "lognormal":
        return rng.lognormal(params[0], params[1], size)
    if name == "weibull":
        return stats.weibull_min.rvs(c=params[0], scale=params[1], size=size,
                                     random_state=rng)
    if name == "gamma":
        return stats.gamma.rvs(a=params[0], scale=params[1], size=size,
                               random_state=rng)
    return stats.burr12.rvs(c=params[0], d=params[1], scale=params[2],
                            size=size, random_state=rng)


@dataclass(frozen=True)
class GroupedFit:
    """One severity family fitted to grouped (interval-censored) counts."""

    family: str
    parameters: dict[str, float]
    log_likelihood: float
    n_observations: int
    band_edges: tuple[float, ...]
    observed_shares: tuple[float, ...]
    fitted_shares: tuple[float, ...]

    @property
    def _params_array(self) -> np.ndarray:
        order = {
            "lognormal": ("mu", "sigma"),
            "weibull": ("shape", "scale"),
            "gamma": ("shape", "scale"),
            "burr12": ("c", "d", "scale"),
        }[self.family]
        return np.array([self.parameters[k] for k in order], dtype=float)

    def cdf(self, x: float | np.ndarray) -> np.ndarray:
        return _family_cdf(self.family, self._params_array,
                           np.asarray(x, dtype=float))

    def quantile(self, q: float) -> float:
        return _family_ppf(self.family, self._params_array, q)

    @property
    def mean(self) -> float:
        return _family_mean(self.family, self._params_array)

    def dollar_share_above(self, threshold: float) -> float:
        """Model-implied share of total dollars from losses above a threshold.

        Computed by numerical integration of the survival function,
        E[X 1(X>t)] = t*S(t) + integral_t^inf S(x) dx.  Returns NaN when the
        fitted mean is infinite (Burr XII with c*d <= 1).
        """
        mean = self.mean
        if not np.isfinite(mean) or mean <= 0:
            return float("nan")
        grid = np.geomspace(max(threshold, 1.0), 1e10, 800)
        survival = 1.0 - self.cdf(grid)
        integral = np.trapezoid(survival, grid)
        tail_dollars = threshold * (1.0 - float(self.cdf(threshold))) + integral
        return float(tail_dollars / mean)


def fit_grouped_severity(
    band_edges: np.ndarray,
    band_counts: np.ndarray,
    families: tuple[str, ...] = _FAMILIES,
) -> list[GroupedFit]:
    """Maximum-likelihood fits to interval-censored (grouped) counts.

    ``band_edges`` are the interior cut points; bands are
    [0, e1), [e1, e2), ..., [ek, inf).  With few bands, flexible families
    can saturate the grouped likelihood while implying very different
    unobserved quantities -- compare ``mean`` / ``dollar_share_above``
    across families rather than trusting any single fit.
    """
    edges = np.asarray(band_edges, dtype=float)
    counts = np.asarray(band_counts, dtype=float)
    if counts.size != edges.size + 1 or np.any(counts < 0) or counts.sum() <= 0:
        raise ValueError("band_counts must have one more entry than band_edges")
    if np.any(np.diff(edges) <= 0) or np.any(edges <= 0):
        raise ValueError("band_edges must be positive and increasing")
    bounds = np.concatenate(([0.0], edges, [np.inf]))
    observed = counts / counts.sum()
    median_guess = float(edges[len(edges) // 2]) if edges.size else 1_000.0

    starts = {
        "lognormal": [np.array([np.log(900.0), 2.0]),
                      np.array([np.log(median_guess), 1.2])],
        "weibull": [np.log([0.6, 5_000.0]), np.log([0.4, 2_000.0])],
        "gamma": [np.log([0.3, 20_000.0]), np.log([0.5, 5_000.0])],
        "burr12": [np.log([1.0, 1.0, 2_000.0]), np.log([2.0, 0.7, 5_000.0]),
                   np.log([0.7, 2.0, 1_000.0])],
    }
    param_names = {
        "lognormal": ("mu", "sigma"), "weibull": ("shape", "scale"),
        "gamma": ("shape", "scale"), "burr12": ("c", "d", "scale"),
    }

    fits: list[GroupedFit] = []
    for family in families:
        if family not in _FAMILIES:
            raise ValueError(f"unknown family: {family}")

        def unpack(theta: np.ndarray, family: str = family) -> np.ndarray:
            # Lognormal mu is unconstrained; every other parameter is
            # fitted in logs to keep it positive.
            if family == "lognormal":
                return np.array([theta[0], np.exp(theta[1])])
            return np.exp(theta)

        def negative_log_likelihood(theta: np.ndarray,
                                    family: str = family) -> float:
            params = unpack(theta)
            cdf_at_bounds = _family_cdf(family, params, bounds)
            probs = np.diff(cdf_at_bounds)
            if np.any(probs <= 0) or not np.all(np.isfinite(probs)):
                return np.inf
            return -float(np.sum(counts * np.log(probs)))

        theta_starts = []
        for start in starts[family]:
            if family == "lognormal":
                theta_starts.append(np.array([start[0], np.log(start[1])]))
            else:
                theta_starts.append(start)
        candidates = [
            optimize.minimize(negative_log_likelihood, theta,
                              method="Nelder-Mead",
                              options={"maxiter": 1_500, "xatol": 1e-7,
                                       "fatol": 1e-7})
            for theta in theta_starts
        ]
        best = min(candidates, key=lambda r: r.fun)
        if not np.isfinite(best.fun):
            raise RuntimeError(f"grouped fit failed for {family}")
        params = unpack(best.x)
        fitted = np.diff(_family_cdf(family, params, bounds))
        fits.append(GroupedFit(
            family=family,
            parameters={k: float(v) for k, v in zip(param_names[family], params)},
            log_likelihood=float(-best.fun),
            n_observations=int(counts.sum()),
            band_edges=tuple(float(e) for e in edges),
            observed_shares=tuple(float(v) for v in observed),
            fitted_shares=tuple(float(v) for v in fitted),
        ))
    return sorted(fits, key=lambda f: -f.log_likelihood)


def lognormal_sigma_from_median_and_mean(median: float, mean: float) -> float:
    """Lognormal sigma implied by matching a published median and mean."""
    if median <= 0 or mean <= median:
        raise ValueError("requires 0 < median < mean")
    return float(np.sqrt(2.0 * np.log(mean / median)))


def lognormal_sigma_from_median_and_tail(median: float, threshold: float,
                                         tail_probability: float) -> float:
    """Lognormal sigma implied by matching a median and P(X > threshold)."""
    if median <= 0 or threshold <= median or not 0 < tail_probability < 0.5:
        raise ValueError("requires threshold > median and tail prob in (0, 0.5)")
    z = stats.norm.ppf(1.0 - tail_probability)
    return float((np.log(threshold) - np.log(median)) / z)


def pareto_alpha_from_tail_ratio(threshold_low: float, threshold_high: float,
                                 prob_above_low: float,
                                 prob_above_high: float) -> float:
    """Pareto tail index implied by exceedance probabilities at two points."""
    if not (0 < prob_above_high < prob_above_low < 1):
        raise ValueError("requires 0 < prob_above_high < prob_above_low < 1")
    if threshold_high <= threshold_low:
        raise ValueError("thresholds must be increasing")
    return float(-np.log(prob_above_high / prob_above_low)
                 / np.log(threshold_high / threshold_low))


# ------------------------------------------------------------- underreporting
def ftc_underreporting_estimate(
    reported_under_1000: float,
    reported_1000_or_more: float | None = None,
    reported_1000_to_10000: float | None = None,
    reported_10000_or_more: float | None = None,
    method: str = "high",
    rate_under_1000: float = 0.020,
    rate_1000_or_more: float = 0.067,
) -> float:
    """Replicate the FTC's underreporting arithmetic from published inputs.

    ``method="high"``: Sentinel captures 2.0% of losses under $1,000 and
    6.7% of losses of $1,000 or more (Raval 2020 reporting rates, via FTC).
    ``method="conservative"``: additionally assumes 100% reporting of losses
    of $10,000 or more.  These are the FTC's published methods, replicated
    here as a check -- not this project's estimates.
    """
    if method == "high":
        if reported_1000_or_more is None:
            raise ValueError("high method needs reported_1000_or_more")
        return float(reported_under_1000 / rate_under_1000
                     + reported_1000_or_more / rate_1000_or_more)
    if method == "conservative":
        if reported_1000_to_10000 is None or reported_10000_or_more is None:
            raise ValueError("conservative method needs both upper brackets")
        return float(reported_under_1000 / rate_under_1000
                     + reported_1000_to_10000 / rate_1000_or_more
                     + reported_10000_or_more)
    raise ValueError(f"unknown method: {method}")


def underreporting_scenario_grid(
    reported_total: float,
    reporting_rates: tuple[float, ...] = (0.50, 0.25, 0.10, 0.05, 0.02),
) -> pd.DataFrame:
    """Assumption grid: implied total if a flat share of dollars were reported.

    This is a sensitivity display, not an estimate.  A flat dollar reporting
    rate is known to be wrong in shape (reporting rises with loss size in
    the studies the FTC cites); the grid exists to show how much of any
    "true total" claim is assumption rather than data.
    """
    if reported_total <= 0:
        raise ValueError("reported_total must be positive")
    rows = []
    for rate in reporting_rates:
        if not 0 < rate <= 1:
            raise ValueError("reporting rates must lie in (0, 1]")
        rows.append({
            "assumed_flat_dollar_reporting_rate": float(rate),
            "reported_total": float(reported_total),
            "implied_total_scenario": float(reported_total / rate),
            "multiplier_vs_reported": float(1.0 / rate),
            "status": "assumption, not an estimate",
        })
    return pd.DataFrame(rows)


# -------------------------------------------------------------- reimbursement
def reimbursement_scenarios_from_fits(
    fits: list[GroupedFit],
    designs: list[dict[str, float]] | None = None,
    size: int = 400_000,
    seed: int = 20261215,
) -> pd.DataFrame:
    """Mechanical reimbursement scenarios under each grouped severity fit.

    Each family fitted to the same published band counts implies a different
    severity distribution, so results are reported per family: the spread
    across families is model uncertainty that the aggregates cannot resolve.
    Eligibility is assumed universal and behavior does not respond; these
    are accounting scenarios on a calibrated distribution, not forecasts.
    """
    if designs is None:
        designs = [
            {"coverage_rate": 0.8, "deductible": 250.0, "cap": 25_000.0},
            {"coverage_rate": 1.0, "deductible": 0.0, "cap": 25_000.0},
            {"coverage_rate": 0.8, "deductible": 250.0, "cap": 100_000.0},
            {"coverage_rate": 0.5, "deductible": 0.0, "cap": 10_000.0},
        ]
    rng = np.random.default_rng(seed)
    rows = []
    for fit in fits:
        losses = _family_rvs(fit.family, fit._params_array, size, rng)
        losses = losses[np.isfinite(losses)]
        for design in designs:
            reimbursed = np.minimum(
                design["cap"],
                design["coverage_rate"]
                * np.maximum(losses - design["deductible"], 0.0))
            rows.append({
                "severity_family": fit.family,
                **design,
                "simulated_mean_loss": float(np.mean(losses)),
                "share_of_dollars_reimbursed": float(
                    np.sum(reimbursed) / np.sum(losses)),
                "mean_reimbursement_per_loss_report": float(np.mean(reimbursed)),
                "share_receiving_any": float(np.mean(reimbursed > 0)),
                "status": "scenario on grouped-fit distribution; "
                          "not an empirical estimate",
            })
    return pd.DataFrame(rows)
