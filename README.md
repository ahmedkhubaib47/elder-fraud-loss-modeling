# Elder Fraud Loss Modeling

Ahmed Khubaib — MS in Quantitative Risk Analysis and Management, Georgia State University (expected May 2027); BSc (Hons) Management Science, LUMS

## Abstract

**Research in progress.** This repository analyzes published Federal
Trade Commission (FTC) and FBI Internet Crime Complaint Center (IC3)
aggregates on fraud losses reported by older adults (ages 60+) in the
United States, and asks what those aggregates can and cannot
identify. IC3 reported losses for complainants 60+ rose from $835
million (2019) to $7.748 billion (2025), with mean reported loss per
complaint roughly tripling, so growth is severity-led. Grouped
severity fits show that the FTC's three published loss-size bands
cannot identify the severity distribution: four standard families
fit the bands exactly while implying medians from $208 to $2,639.
Underreporting ranges and reimbursement results are reported as
labeled scenarios under stated assumptions, and a separate synthetic
demonstration exercises the microdata severity toolkit. No estimate
of true incidence is claimed.

## Research question and contribution

**Question.** What do published complaint aggregates establish about
the level, composition, and severity distribution of elder-fraud
losses, and where does identification fail?

**Contribution.** A provenance-tracked table of 356 cited public
figures with per-row source, URL, and access date; reconciliation of
FTC and IC3 coverage so the two overlapping totals are never added;
grouped (interval-censored) severity calibration showing
non-identification across families; replication of the FTC
underreporting arithmetic from its footnoted inputs; and
reimbursement scenario analysis that separates well-pinned capped
per-victim costs from unidentified aggregate dollar shares.

**Status: research in progress.** Descriptive analysis of published FTC and
FBI IC3 aggregates on fraud losses reported by older adults (60+) in the
United States, with severity-distribution calibration, underreporting
sensitivity, and reimbursement scenarios. No novel empirical findings about
true incidence are claimed: complaint aggregates measure reported losses,
and this repository is explicit about what they can and cannot identify.
A separate synthetic-data demonstration exercises the microdata severity
toolkit and is labeled synthetic wherever it appears.

## Data

[`data/public_aggregates.csv`](data/public_aggregates.csv) contains 356
figures transcribed from primary publications, each row cited with source,
report, reference year, population, category, metric, value, precision,
URL, and access date (2026-12-15). It is built by
[`scripts/build_public_aggregates.py`](scripts/build_public_aggregates.py)
and validated on load by `elder_fraud.public_data`. Full provenance,
definitions, and reconciliation notes are in
[`docs/data_sources.md`](docs/data_sources.md); methods are in
[`docs/methodology.md`](docs/methodology.md).

Sources: FBI IC3 annual and elder-fraud reports 2019-2025 (downloaded PDFs,
e.g. [2025 IC3 Annual Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf));
FTC *Protecting Older Consumers* 2023-2024, 2024-2025, and 2025-2026
reports and the Consumer Sentinel Network Data Book 2024 (e.g.
[Protecting Older Consumers 2025-2026](https://www.ftc.gov/system/files/ftc_gov/pdf/2026-older-adults-report-10192026.pdf)).
FTC headline totals are publisher-rounded ("about $600 million", "over
$3 billion") and are labeled as such in the data; FTC and IC3 totals cover
different, overlapping populations and must never be added together.

## Methods

Trends and composition are computed directly from the cited
aggregates, with publisher rounding and denominator differences
retained and flagged. Severity families (lognormal, Weibull, gamma,
Burr XII) are fitted by grouped maximum likelihood to published
loss-size bands and checked against published medians, means, and
top-band dollar shares; disagreement across families is reported as
the finding, not averaged away. Underreporting analysis replicates
the FTC's published calculation and adds a labeled flat-rate scenario
grid. Reimbursement scenarios apply stated coverage designs to each
fitted family with universal eligibility and no behavioral response.
The synthetic demonstration (20,000 losses; seed 20261214) exercises
distribution fitting, peaks-over-threshold generalized Pareto
estimation, and concentration measures, and is not empirical.
Details are in [`docs/methodology.md`](docs/methodology.md).

**Access and reuse.** The source reports are public FTC and FBI IC3
publications, accessed 2026-12-15 at the URLs recorded per row in
`data/public_aggregates.csv` and in
[`docs/data_sources.md`](docs/data_sources.md). This repository
redistributes transcribed aggregate figures with citation, not the
source reports; no reuse license for the source publications is
claimed here, and users should cite the original FTC/IC3 reports for
any figure they reuse.

## Results: reported losses are rising, driven by large losses

All figures below are outputs of `scripts/run_public_analysis.py`
(`results/public_summary.json` and the `results/public_*.csv` tables),
computed from the cited aggregates.

**FBI IC3, complainants 60+.** Complaints rose from 68,013 in 2019 to
201,266 in 2025 (19.8% compound annual growth), and reported losses from
$835 million to $7.748 billion (45.0% CAGR; 2024-2025 totals rounded to the
nearest million by IC3). Mean reported loss per complaint roughly tripled,
from $12,279 to $38,496 — growth is severity-led, not just volume-led:
complaints actually fell in 2021-2022 while losses rose 74% and 84%.
In 2025, 12,444 complainants (6.2%) reported losing over $100,000.

![IC3 trend](results/figures/public_ic3_trend.svg)

**FTC Consumer Sentinel, consumers 60+ (age-known subset, IC3 reports
excluded).** Reported losses rose from about $600 million in 2020 to over
$3 billion in 2025 (publisher-rounded; the FTC took no consumer reports
Oct 1-Nov 13, 2025 during a funding lapse). The loss-size composition
shifted sharply: reports of losses over $100,000 grew from 1,136 (1.6% of
loss reports) in 2020 to 5,125 (4.7%) in 2024 and 6,769 (5.5%) in 2025,
and those reports accounted for 68% of aggregate reported losses in 2024
and 70% in 2025. The median reported loss for ages 60+ was $650 in 2023
and $900 in 2024 and 2025; for ages 80+ it rose from $1,450 (2023) to
$1,650 (2024) to $2,000 (2025). In the CSN Data Book 2024 age table,
older bands report a loss less often (29% of reports at 60-69, 24% at
70-79, 21% at 80+) but lose more when they do (medians $691 / $1,000 /
$1,650).

![FTC bands](results/figures/public_ftc_bands.svg)

**Composition (IC3, 2025).** Investment fraud dominates reported dollars:
$3.52 billion, 47.1% of crime-type losses, followed by Tech/Customer
Support ($1.04 billion) and Confidence/Romance ($0.58 billion); the top
three types are 68.9% of crime-type losses. Phishing/Spoofing is the most
common complaint type (48,064) but a small share of dollars. The
Cryptocurrency descriptor (overlapping crime types) covers 56.1% of
headline reported losses. Crime-type rows sum to only 96% of headline
losses (83% of complaints) in 2025, so shares are reported against both
denominators in `results/public_ic3_composition_2025.csv`.

**AI-enabled fraud: a floor, not a measure.** IC3 first captured an
"AI Related" descriptor in 2025. Among complainants 60+, 3,143 complaints
(1.6% of headline complaints) carried it, with $352.5 million in reported
losses (4.5% of headline losses; mean $112,153 per such complaint). IC3
notes many victims do not realize AI was involved, and earlier years were
not measured, so this is a lower bound on AI involvement in *reported*
complaints — not an estimate of AI-enabled elder-fraud incidence, and no
trend can be computed from one year. Broader elder-fraud totals in this
repository are never relabeled as AI-enabled.

## Results: aggregates do not identify the severity distribution

Fitting lognormal, Weibull, gamma, and Burr XII families by grouped
(interval-censored) maximum likelihood to the FTC's three published
loss-size bands for older adults gives an exact fit for every
two-parameter family — three bands contain only two free shares — while
the families disagree sharply on quantities the bands do not pin down
(2024 shown; 2025 is similar):

| Family | Implied median | Implied mean | Implied $ share >$100k |
|---|---:|---:|---:|
| Lognormal | $1,546 | $34,002 | 0.79 |
| Weibull | $883 | $21,519 | 0.67 |
| Gamma | $208 | $16,498 | 0.55 |
| Burr XII | $2,639 | infinite (fitted c·d < 1) | — |
| **Published checks** | **$900** | **≈$21,902** | **0.68** |

The Weibull happens to match all three published checks closely in 2024,
but that is a calibration observation, not identification: the same bands
are equally consistent with the other rows. Closed-form checks tell the
same story — the lognormal sigma implied by the published median and mean
(2.53 in 2024) differs from the sigma implied by the median and the
over-$100k share (2.81), and the Pareto alpha implied by the $10k/$100k
exceedance ratio (0.68) would imply an infinite tail mean, contradicting
the finite published top-band dollar share. With the finer 20-band CSN
2024 amount-lost distribution (all ages, not just older adults), Burr XII
fits the grouped counts best and lognormal recovers the published median
($499 vs $497) with mean $10,823 vs the published $12,696, while Weibull
and gamma fit poorly — finer grouping disciplines the body, but the tail
beyond the top band ($10,000+) remains model-driven, and CSN dollar
calculations truncate at $999,999.

![Grouped severity fits](results/figures/public_grouped_severity_ftc_2024.svg)

## Underreporting: published ranges and labeled scenarios

The FTC estimates the overall cost of fraud to older adults in 2025 at
**$13.3 billion to $119.5 billion**, versus over $3 billion reported — an
implied multiplier of roughly 4.4x to 39.8x. The width is methodological:
the high end assumes Sentinel captures 2.0% of losses under $1,000 and
6.7% of losses of $1,000 or more (reporting rates from nine FTC
enforcement cases, none with average losses of $10,000 or more); the low
end assumes 100% reporting of losses of $10,000 or more. This repository
replicates the FTC's all-age arithmetic from its footnoted inputs
($195.76bn vs the published $195.9bn for 2024; $261.14bn vs $261.5bn for
2025; $31.31bn vs $31.3bn conservative 2024 — all within 0.14%), which
validates the method as understood, without endorsing either endpoint.
A flat-rate scenario grid (reported ≈$3bn scaled at assumed dollar
reporting rates of 50% / 25% / 10% / 5% / 2% → $6bn / $12bn / $30bn /
$60bn / $150bn) is provided in
`results/public_underreporting_scenarios.csv` explicitly as an assumption
display, not an estimate; reporting is known to rise with loss size, so a
flat rate is the wrong shape.

![Underreporting scenarios](results/figures/public_underreporting_scenarios.svg)

## Reimbursement scenarios (model-based, labeled)

Applying coverage designs to the four severity families fitted to the FTC
2024 bands (universal eligibility, no behavioral response): an 80%
coverage / $250 deductible / $25,000 cap design reimburses a mean of
$5,237-$5,729 per loss report across families — comparatively stable —
while the *share of total dollars* reimbursed ranges from 0.8% to 31.8%,
because the denominator is dominated by the tail the aggregates cannot
identify (one fitted family has infinite mean). Raising the cap to
$100,000 raises mean reimbursement to $10,091-$10,321 per loss report.
The policy-relevant lesson is about identification: capped per-victim
costs are much better pinned down by published aggregates than aggregate
dollar shares. Full table: `results/public_reimbursement_scenarios.csv`.

## Synthetic demonstration (separate, not empirical)

`scripts/run_demo_analysis.py` runs the microdata severity toolkit
(distribution fits, peaks-over-threshold GPD, concentration, scenario
grids) on 20,000 synthetic losses from documented parameters (lognormal
body with an 8% Pareto tail component). Outputs in
`results/demo_summary.json` are **not empirical estimates** of elder-fraud
losses. On that synthetic sample: median $1,502, mean $3,738, 99th
percentile $28,862; lognormal best by AIC; GPD shape ξ = 0.67 at the 95th
percentile; Gini 0.658, with the largest 1% of losses accounting for 23.0%
of dollars.

## Repository layout

- `data/public_aggregates.csv` — cited public aggregates (356 rows).
- `src/elder_fraud/public_data.py` — loader/validator enforcing the
  citation and schema contract.
- `src/elder_fraud/aggregate.py` — trend, composition, grouped severity
  calibration, underreporting replication/scenarios, reimbursement
  scenarios.
- `src/elder_fraud/distributions.py`, `evt.py`, `concentration.py`,
  `scenarios.py`, `synthetic.py`, `plotting.py` — microdata severity
  toolkit and synthetic demonstration.
- `scripts/build_public_aggregates.py` — rebuilds the cited table from
  transcribed source values.
- `scripts/run_public_analysis.py` — public-aggregate analysis, tables,
  figures, `results/public_summary.json`.
- `scripts/run_demo_analysis.py` — synthetic demonstration.
- `tests/` — 29 unit tests: citation/schema validation, reconciliation identities,
  grouped-fit recovery on synthetic bands, sensitivity arithmetic, and
  estimator-recovery tests.
- `docs/data_sources.md`, `docs/methodology.md` — provenance and methods.

## Reproducibility

Environment: Python with [`requirements.txt`](requirements.txt)
(NumPy, pandas, SciPy, Matplotlib); no network access is needed
because the cited aggregates are committed. The synthetic
demonstration uses seed 20261214 and scenario/bootstrap routines use
fixed seeds recorded in code (20261214/20261215), so reruns reproduce
the committed tables and figures.


```bash
python -m pip install -r requirements.txt
python scripts/build_public_aggregates.py   # rebuild cited table
python -m unittest discover -s tests -v
python scripts/run_public_analysis.py       # public aggregates
python scripts/run_demo_analysis.py         # synthetic demonstration
```

## Limitations

- Reported losses are not incidence. Both systems are complaint-based;
  reporting propensity varies by loss size, age, channel, and resources,
  and most fraud is never reported to either.
- FTC older-adult figures cover only reports that included age (about
  45-46% of fraud reports) and exclude IC3-contributed reports; IC3 60+
  figures cover only complaints that included age and may include
  business losses reported by a 60+ complainant. The two totals overlap
  and must not be added.
- Headline FTC totals are publisher-rounded; 2025 FTC reporting was
  interrupted for six weeks by a funding lapse. IC3 crime-type rows do not
  sum to headline totals, category labels change over time, and one
  published IC3 average (2024) has an undocumented denominator and is not
  used.
- Three published loss-size bands cannot identify a severity distribution;
  grouped fits are calibration exercises with explicit disagreement across
  families, not estimates of the true distribution.
- AI attribution rests on a single year of an under-detected IC3
  descriptor. Nothing here estimates total AI-enabled elder-fraud losses.
- Underreporting ranges and reimbursement results are scenario arithmetic
  under stated assumptions, except where the FTC's published estimates are
  reported or replicated as such.

## References

- Federal Bureau of Investigation, Internet Crime Complaint Center.
  *Internet Crime Reports* and *Elder Fraud Reports*, 2019–2025.
  https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf
  (earlier years at the same path pattern; full register in
  [`docs/data_sources.md`](docs/data_sources.md)).
- Federal Trade Commission. *Protecting Older Consumers*,
  2023–2024, 2024–2025, and 2025–2026 reports.
  https://www.ftc.gov/system/files/ftc_gov/pdf/2026-older-adults-report-10192026.pdf
- Federal Trade Commission. *Consumer Sentinel Network Data Book
  2024*. https://www.ftc.gov/system/files/ftc_gov/pdf/csn-annual-data-book-2024.pdf

## Citation

If you use this work, please cite it using the metadata in
[`CITATION.cff`](CITATION.cff):

> Khubaib, A. (2026). *Elder Fraud Loss Modeling* (Version 0.1.0) [Software].
> https://github.com/ahmedkhubaib47/elder-fraud-loss-modeling

```bibtex
@software{khubaib_2026_elder_fraud_loss_modeling,
  author  = {Khubaib, Ahmed},
  title   = {Elder Fraud Loss Modeling},
  version = {0.1.0},
  year    = {2026},
  url     = {https://github.com/ahmedkhubaib47/elder-fraud-loss-modeling}
}
```

## Author

**Ahmed Khubaib** — MS in Quantitative Risk Analysis and Management, Georgia State University (expected May 2027); BSc (Hons) Management Science, LUMS. LinkedIn: [linkedin.com/in/ahmed-khubaib47](https://www.linkedin.com/in/ahmed-khubaib47)
