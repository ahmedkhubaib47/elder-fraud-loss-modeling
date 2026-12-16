"""Research infrastructure for elder-fraud loss-severity modeling.

The package contains severity estimators, scenario tools, and descriptive
analysis of cited public aggregates (FTC Consumer Sentinel / Protecting
Older Consumers and FBI IC3 reports, in ``data/public_aggregates.csv``).
Public-aggregate results describe reported losses, not incidence; the
synthetic demonstration is labeled synthetic wherever it appears.
"""

from .distributions import FitResult, fit_all, fit_burr, fit_lognormal, fit_pareto
from .evt import GPDResult, fit_gpd_pot, hill_estimator, mean_excess
from .concentration import concentration_summary, gini, lorenz_curve, top_share
from .scenarios import (
    reimbursement_grid,
    reimbursement_simulation,
    underreporting_sensitivity,
)
from .aggregate import (
    GroupedFit,
    cagr,
    fit_grouped_severity,
    ftc_trend,
    ftc_underreporting_estimate,
    ic3_composition,
    ic3_trend,
    reimbursement_scenarios_from_fits,
    underreporting_scenario_grid,
)
from .public_data import (
    PublicDataError,
    load_public_aggregates,
    validate_public_aggregates,
)
from .synthetic import SyntheticLossConfig, generate_synthetic_losses

__all__ = [
    "FitResult",
    "GroupedFit",
    "PublicDataError",
    "cagr",
    "fit_grouped_severity",
    "ftc_trend",
    "ftc_underreporting_estimate",
    "ic3_composition",
    "ic3_trend",
    "load_public_aggregates",
    "reimbursement_scenarios_from_fits",
    "underreporting_scenario_grid",
    "validate_public_aggregates",
    "GPDResult",
    "SyntheticLossConfig",
    "concentration_summary",
    "fit_all",
    "fit_burr",
    "fit_gpd_pot",
    "fit_lognormal",
    "fit_pareto",
    "generate_synthetic_losses",
    "gini",
    "hill_estimator",
    "lorenz_curve",
    "mean_excess",
    "reimbursement_grid",
    "reimbursement_simulation",
    "top_share",
    "underreporting_sensitivity",
]
