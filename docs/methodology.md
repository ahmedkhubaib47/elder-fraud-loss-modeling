# Methodology

**Status: research in progress.** This project does descriptive analysis of
published FTC and FBI IC3 aggregates, plus severity/scenario methodology
developed and tested on synthetic data. It does not claim novel empirical
findings about true elder-fraud incidence in the United States, because
complaint aggregates cannot identify incidence without a reporting model.

## Research question

How large are financial losses from fraud against older adults in the
United States, how are those losses distributed across victims, how much of
the picture is AI-enabled, and how would reimbursement rules change the
losses victims ultimately bear?

Answering that question requires separating four quantities that public
reporting often blends together:

1. **Incidence** — how many victimization events occur.
2. **Severity** — the distribution of dollars lost per event.
3. **Reporting** — the fraction of events and dollars that enter a dataset.
4. **Recovery** — reimbursements, chargebacks, seizures, and other amounts
   returned to victims.

Published aggregates mostly measure (2) and (3) jointly for the reported
subset. The analysis is organized to keep that limitation visible rather
than modeling it away.

## Public-aggregate analysis (`elder_fraud.aggregate`)

Input is the cited table in `data/public_aggregates.csv` (see
`docs/data_sources.md` for provenance and reconciliation notes). The loader
validates schema, citation URLs, access dates, precision labels, share
bounds, and duplicate series rows before any analysis runs.

- **Trend analysis** computes year-over-year growth, compound annual growth
  rates, mean reported loss per complaint/report, and the share of
  complainants/reports above $100,000. FTC headline totals are
  publisher-rounded, so FTC growth figures are approximate; IC3 totals are
  exact through 2023 and rounded to the nearest million in 2024-2025.
  FTC and IC3 series are presented side by side, never summed: different
  populations (age-known Sentinel reports excluding IC3 contributions vs
  IC3 complaints with age provided), overlapping coverage, different
  category systems.
- **Composition analysis** (IC3 crime types, 2022-2025) reports shares
  against both the sum of crime-type rows and the headline total, because
  the two do not reconcile exactly. Descriptor rows (Cryptocurrency,
  AI Related) overlap crime types and are analyzed separately.
- **Grouped severity calibration** fits lognormal, Weibull, gamma, and
  Burr XII families by interval-censored (grouped) maximum likelihood to
  published loss-size band counts: three bands for FTC older adults
  (2024, 2025) and twenty bands for CSN 2024 all ages. Fitted families are
  then checked against quantities *not* used in fitting — the published
  median, the approximate mean (rounded total / loss reports), and the
  published share of dollars from losses over $100,000. With three bands
  there are only two free shares, so every two-parameter family saturates
  the grouped likelihood while implying different medians, means, and tail
  dollar shares; that disagreement is the result, and it is reported as an
  identification limit. Complementary closed-form checks recover the
  lognormal sigma implied by (median, mean) and by (median, tail share),
  and the Pareto alpha implied by the $10k/$100k exceedance ratio; their
  mutual inconsistency is further evidence against reading a single
  severity law off the aggregates.
- **Underreporting** is handled three ways, kept distinct: (i) the FTC's
  own published estimate ranges are reported as published; (ii) the FTC's
  all-age arithmetic is *replicated* from its footnoted bracket inputs and
  published reporting rates (2.0% under $1,000; 6.7% at $1,000 or more;
  conservative variant assuming 100% reporting at $10,000 or more) as a
  check on understanding the method; (iii) a flat-rate scenario grid
  (50% down to 2%) is shown explicitly as an assumption display. A flat
  dollar reporting rate is known to be wrong in shape — reporting rises
  with loss size in the studies the FTC cites — so the grid's purpose is
  to show how much of any "true total" is assumption.
- **Reimbursement scenarios** apply coverage/deductible/cap designs to
  severity distributions fitted to the FTC 2024 bands, separately by
  family. Capped mean reimbursement per loss report is comparatively
  stable across families, while the share of total dollars reimbursed is
  not, because the cap truncates exactly the tail the aggregates cannot
  identify. Eligibility is assumed universal and behavior does not
  respond; these are accounting scenarios, not forecasts.

## Severity toolkit (microdata-ready, tested on synthetic data)

For victim-level data, should a documented public microdataset become
available, the toolkit fits three candidate severity families by maximum
likelihood — lognormal (baseline), Pareto (power-law tail), Burr XII
(flexible body and heavy tail) — compared with AIC/BIC and
Kolmogorov-Smirnov diagnostics (KS p-values descriptive, since parameters
are estimated from the same sample). Peaks-over-threshold modeling fits a
generalized Pareto distribution to exceedances, with mean-excess
diagnostics, Hill tail-index estimates, return levels in observations
(not calendar time), and model-based expected shortfall. Concentration is
summarized with Lorenz curves, Gini coefficients, and top-share statistics.
Estimator recovery is tested on simulated data with known parameters.

## Synthetic demonstration

`scripts/run_demo_analysis.py` exercises the microdata toolkit on synthetic
losses generated from documented parameters in
`src/elder_fraud/synthetic.py`. Those parameters are assumptions for
software demonstration, not estimates, and every synthetic output is
labeled as such. Synthetic results are never mixed with the
public-aggregate results.

## Validation plan for further empirical work

Before any stronger empirical claim is published, the project should:

1. obtain victim-level or finer grouped data with documented definitions,
   or restrict claims to what aggregates identify;
2. model severity-dependent reporting explicitly rather than applying flat
   multipliers, and propagate reporting-model uncertainty;
3. harmonize age bands, fraud categories, and loss definitions across
   sources, and quantify overlap between reporting systems;
4. examine missingness (especially missing age), duplicates, top-coding
   (e.g. the CSN $999,999 dollar-calculation cap), and round-number
   heaping;
5. compare severity calibrations across years and sources, with
   uncertainty intervals; and
6. keep AI-enabled attribution tied to source classification (currently
   only the IC3 AI Related descriptor, from 2025), never relabeling broader
   elder-fraud totals.
