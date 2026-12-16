"""Figures for severity, concentration, and tail diagnostics."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .concentration import lorenz_curve
from .distributions import FitResult
from .evt import mean_excess


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    fig.savefig(path.with_suffix(".svg"))
    plt.close(fig)


def plot_severity_fits(
    losses: np.ndarray, fits: list[FitResult], path: Path
) -> None:
    """Log-scale histogram with fitted densities."""
    values = np.asarray(losses, dtype=float)
    grid = np.geomspace(np.quantile(values, 0.001), np.quantile(values, 0.999), 500)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(
        values,
        bins=np.geomspace(values.min(), np.quantile(values, 0.999), 70),
        density=True,
        alpha=0.35,
        label="Synthetic demonstration losses",
    )
    for fit in fits:
        ax.plot(grid, fit.pdf(grid), linewidth=1.8, label=fit.name)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Loss severity (USD, log scale)")
    ax.set_ylabel("Density (log scale)")
    ax.set_title("Heavy-tailed severity fits — synthetic demonstration")
    ax.legend()
    ax.grid(alpha=0.25, which="both")
    _save(fig, path)


def plot_lorenz(losses: np.ndarray, path: Path) -> None:
    """Lorenz curve of loss concentration."""
    population, cumulative = lorenz_curve(losses)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(population, cumulative, linewidth=2.2, label="Loss concentration")
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Equal losses")
    ax.set_xlabel("Cumulative share of victims, ordered by loss")
    ax.set_ylabel("Cumulative share of dollars lost")
    ax.set_title("Loss concentration — synthetic demonstration")
    ax.legend()
    ax.grid(alpha=0.25)
    _save(fig, path)


def plot_mean_excess(losses: np.ndarray, path: Path) -> None:
    """Mean-excess diagnostic for peaks-over-threshold modeling."""
    thresholds, means = mean_excess(losses)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(thresholds, means, marker="o", linewidth=1.8)
    ax.set_xlabel("Threshold (USD)")
    ax.set_ylabel("Mean excess above threshold (USD)")
    ax.set_title("Mean-excess diagnostic — synthetic demonstration")
    ax.grid(alpha=0.25)
    _save(fig, path)


def _save_svg_only(fig: plt.Figure, path: Path) -> None:
    """Save a compact SVG (text as text, few points) for public-data figures."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    with plt.rc_context({"svg.fonttype": "none"}):
        fig.savefig(path.with_suffix(".svg"))
    fig.savefig(path.with_suffix(".png"), dpi=150)
    plt.close(fig)


def plot_ic3_trend(trend, path: Path) -> None:
    """IC3 60+ complaints and reported losses by year (published aggregates)."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    years = trend["reference_year"].to_numpy()
    ax.bar(years - 0.2, trend["complaints"] / 1e3, width=0.4,
           label="Complaints, 60+ (thousands)")
    ax.set_xlabel("Reference year")
    ax.set_ylabel("Complaints (thousands)")
    ax2 = ax.twinx()
    ax2.bar(years + 0.2, trend["reported_losses"] / 1e9, width=0.4,
            color="darkorange", label="Reported losses ($bn)")
    ax2.set_ylabel("Reported losses ($ billion)")
    ax.set_title("FBI IC3 elder fraud (60+): complaints and reported losses")
    ax.set_xticks(years)
    handles, labels = ax.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(handles + handles2, labels + labels2, fontsize=8, loc="upper left")
    ax.grid(alpha=0.25, axis="y")
    _save_svg_only(fig, path)


def plot_ftc_bands(trend, path: Path) -> None:
    """FTC older-adult loss reports by loss-size band."""
    data = trend.dropna(subset=["loss_reports_from_bands"])
    years = data["reference_year"].to_numpy()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bottom = np.zeros(len(data))
    for column, label in [
        ("<10000", "Under $10,000"),
        ("10000_to_100000", "$10,000-$100,000"),
        ("over_100000", "Over $100,000"),
    ]:
        values = data[column].to_numpy() / 1e3
        ax.bar(years, values, bottom=bottom, width=0.55, label=label)
        bottom += values
    ax.set_xlabel("Reference year")
    ax.set_ylabel("Loss reports (thousands)")
    ax.set_title("FTC older adults (60+): loss reports by loss size")
    ax.set_xticks(years)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25, axis="y")
    _save_svg_only(fig, path)


def plot_ic3_composition(composition, year: int, path: Path, top_n: int = 10) -> None:
    """Largest IC3 60+ crime types by reported losses for one year."""
    types = composition[~composition["is_descriptor"]].head(top_n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(types["category"], types["reported_losses"] / 1e9)
    ax.set_xlabel("Reported losses ($ billion)")
    ax.set_title(f"FBI IC3 60+ reported losses by crime type, {year} (top {top_n})")
    ax.grid(alpha=0.25, axis="x")
    _save_svg_only(fig, path)


def plot_grouped_fits(fits, band_edges, observed_shares, path: Path,
                      title: str) -> None:
    """Empirical grouped CDF points against fitted severity families."""
    edges = np.asarray(band_edges, dtype=float)
    cumulative = np.cumsum(observed_shares)[:-1]
    grid = np.geomspace(10, 2e6, 200)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for fit in fits:
        ax.plot(grid, fit.cdf(grid), linewidth=1.6, label=fit.family)
    ax.scatter(edges, cumulative, color="black", zorder=5,
               label="Published band shares (cumulative)")
    ax.set_xscale("log")
    ax.set_xlabel("Loss severity (USD, log scale)")
    ax.set_ylabel("Cumulative share of loss reports")
    ax.set_title(title)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25, which="both")
    _save_svg_only(fig, path)


def plot_underreporting_scenarios(grid, ftc_low: float, ftc_high: float,
                                 reported: float, path: Path) -> None:
    """Assumption grid for total cost, with the FTC published range."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    rates = grid["assumed_flat_dollar_reporting_rate"].to_numpy() * 100
    totals = grid["implied_total_scenario"].to_numpy() / 1e9
    ax.plot(rates, totals, marker="o", linewidth=1.8,
            label="Flat-rate scenario grid (assumption)")
    ax.axhspan(ftc_low / 1e9, ftc_high / 1e9, alpha=0.18,
               label="FTC published estimate range")
    ax.axhline(reported / 1e9, linestyle="--", color="grey",
               label="Reported to FTC (approx.)")
    ax.set_xlabel("Assumed flat dollar reporting rate (%)")
    ax.set_ylabel("Implied total cost, older adults ($ billion)")
    ax.set_title("Underreporting sensitivity: assumption, not estimate")
    ax.set_yscale("log")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25, which="both")
    _save_svg_only(fig, path)
