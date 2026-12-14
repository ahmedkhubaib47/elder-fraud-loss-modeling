"""Research infrastructure for elder-fraud loss-severity modeling.

The package contains estimators and scenario tools.  It does not contain
empirical estimates for the United States; demonstrations use synthetic data
unless a caller supplies a documented public dataset.
"""

from .distributions import FitResult, fit_all, fit_burr, fit_lognormal, fit_pareto
from .evt import GPDResult, fit_gpd_pot, hill_estimator, mean_excess
from .concentration import concentration_summary, gini, lorenz_curve, top_share
from .scenarios import (
    reimbursement_grid,
    reimbursement_simulation,
    underreporting_sensitivity,
)
from .synthetic import SyntheticLossConfig, generate_synthetic_losses

__all__ = [
    "FitResult",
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
