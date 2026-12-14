# Methodology

**Status: research in progress.** This document describes the planned and
implemented research infrastructure. It does not report empirical findings
about elder-fraud losses in the United States.

## Research question

How large are financial losses from AI-enabled fraud against older adults in
the United States, how are those losses distributed across victims, and how
would reimbursement rules change the losses victims ultimately bear?

Answering that question requires separating four quantities that public
reporting often blends together:

1. **Incidence** — how many victimization events occur.
2. **Severity** — the distribution of dollars lost per event.
3. **Reporting** — the fraction of events and dollars that enter a dataset.
4. **Recovery** — reimbursements, chargebacks, seizures, and other amounts
   returned to victims.

## Severity modeling

The implemented toolkit fits three candidate severity families by maximum
likelihood:

- lognormal, as a transparent baseline;
- Pareto, for power-law tail behavior;
- Burr XII, which allows a flexible body and heavy tail.

Models are compared with AIC/BIC and Kolmogorov–Smirnov diagnostics. Because
parameters are estimated from the same sample, KS p-values are descriptive.
Applied work should add parametric-bootstrap goodness-of-fit, quantile
calibration, and sensitivity to trimming or top-coding in the source data.

## Extreme value analysis

Peaks-over-threshold modeling fits a generalized Pareto distribution to
losses above a high threshold. The repository includes:

- mean-excess diagnostics;
- Hill tail-index estimates at multiple tail sample sizes;
- return levels measured in observations;
- model-based expected shortfall when the fitted shape permits it.

Threshold choice will be justified from diagnostics and stability across
thresholds. Return periods will not be converted to calendar time unless the
observation rate and population coverage are defensible.

## Concentration

Lorenz curves, Gini coefficients, and top-share statistics summarize whether
dollars lost are concentrated among a small share of victims. Concentration
is descriptive: it does not by itself establish why some victims lose more.

## Underreporting sensitivity

Reported totals are scaled under hypothetical reporting rates. This is a
sensitivity analysis, not a correction. It assumes unreported losses have
the same severity distribution as reported losses, which may be false in
either direction. A credible empirical version needs an external reporting
benchmark and a model for severity-dependent reporting.

## Reimbursement simulation

Policy scenarios apply a coverage rate, deductible, cap, and eligibility rate
to a severity sample. The current implementation is mechanical accounting:
it does not model behavioral responses, claim denial patterns, payment-rail
differences, operational cost, or changes in fraudster targeting.

## Synthetic demonstration

`scripts/run_demo_analysis.py` exercises the full pipeline on synthetic data
generated from documented parameters in `src/elder_fraud/synthetic.py`.
Those parameters are assumptions for software demonstration, not estimates.
Outputs are labeled accordingly in `results/demo_summary.json`.

## Validation plan for empirical work

Before any empirical claim is published, the project should:

1. register each dataset's population, period, definitions, and exclusions;
2. harmonize age bands, fraud categories, and loss definitions;
3. examine missingness, duplicate reports, and extreme-value recording errors;
4. compare severity fits across years and data sources;
5. report uncertainty intervals, not only point estimates;
6. separate AI-enabled attribution from broader elder-fraud totals; and
7. archive code, seeds, package versions, and data-access dates.
