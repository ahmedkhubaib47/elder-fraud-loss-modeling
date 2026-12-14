# AI-Enabled Elder Fraud Loss Modeling

**Status: research in progress.** No findings are claimed until the analysis has been conducted and verified.

Independent research quantifying financial losses from AI-enabled fraud against older adults in the United States, with attention to loss severity distribution and the gap between reported and actual losses.

## Research Components

- Public fraud dataset collection
- Loss severity modeling
- Heavy-tailed distribution analysis
- Extreme value theory
- Fraud loss concentration
- Underreporting sensitivity analysis
- Reimbursement coverage simulations
- Consumer protection implications

## Current implementation

The research infrastructure is implemented and tested:

- `src/elder_fraud/distributions.py` — maximum-likelihood lognormal, Pareto,
  and Burr XII severity fits with AIC/BIC and KS diagnostics.
- `src/elder_fraud/evt.py` — peaks-over-threshold generalized Pareto fitting,
  mean-excess diagnostics, Hill tail-index estimates, return levels, and
  model-based expected shortfall.
- `src/elder_fraud/concentration.py` — Lorenz curves, Gini coefficients, and
  top-share loss concentration.
- `src/elder_fraud/scenarios.py` — underreporting sensitivity tables and
  mechanical reimbursement simulations under deductible/cap/coverage rules.
- `docs/methodology.md` and `docs/data_sources.md` — research design and a
  register of candidate public sources with their limitations.
- `tests/` — estimator-recovery tests on simulated data with known parameters.

### Synthetic demonstration

`scripts/run_demo_analysis.py` runs the full pipeline on 20,000 synthetic
losses generated from documented parameters (a lognormal body with an 8%
Pareto tail component). These parameters are assumptions chosen to exercise
the software; the outputs below are **not empirical estimates** of
elder-fraud losses.

- Synthetic sample median loss: $1,502; mean: $3,738; 99th percentile:
  $28,862.
- Best-fitting candidate by AIC on this synthetic sample: lognormal
  (the full-sample Pareto is included as a deliberately poor whole-distribution
  comparator; Pareto modeling is intended for the tail).
- Peaks-over-threshold GPD at the 95th percentile: shape ξ = 0.67, with a
  model-based 1-in-1,000-observations return level of $133,640 on the
  synthetic data.
- Synthetic loss concentration: Gini = 0.658; the largest 1% of synthetic
  losses account for 23.0% of synthetic dollars lost.

Full machine-readable output is in `results/demo_summary.json`, with tables in
`results/` and figures in `results/figures/`.

### Reproduce

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/run_demo_analysis.py
```

## Data Sources

Verifiable public sources only, such as FTC and FBI IC3 datasets and other appropriate government publications. A data-source register is maintained in this repository.

## Documentation

- Research methodology document
- Data-source register
- Limitations section, updated as the work proceeds

## Limitations

- Fraud loss data are subject to substantial underreporting; sensitivity analysis is integral, not optional.
- Attribution of losses specifically to AI-enabled fraud depends on source classification quality.
