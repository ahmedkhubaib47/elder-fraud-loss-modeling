# Data-source register

**Status: research in progress.** This register lists the public aggregates
actually ingested, with provenance for every figure, plus candidate sources
not yet used. The machine-readable table is
[`data/public_aggregates.csv`](../data/public_aggregates.csv) (356 rows),
built by
[`scripts/build_public_aggregates.py`](../scripts/build_public_aggregates.py);
every row carries source, report, reference year, population, category,
metric, value, unit, precision, URL, and access date (2026-12-15). Values
the publisher rounded (e.g. "about $600 million", "over $3 billion") are
stored at face value with a `precision` label saying so and must not be
quoted as exact.

## Sources ingested

### FBI Internet Crime Complaint Center (IC3)

Annual Internet Crime Reports and Elder Fraud reports, downloaded as PDFs
from ic3.gov and read with `pdftotext -layout`:

| Report | URL |
|---|---|
| 2019 Internet Crime Report | https://www.ic3.gov/AnnualReport/Reports/2019_IC3Report.pdf |
| 2020 IC3 Elder Fraud Report | https://www.ic3.gov/AnnualReport/Reports/2020_IC3ElderFraudReport.pdf |
| 2021 IC3 Elder Fraud Report | https://www.ic3.gov/AnnualReport/Reports/2021_IC3ElderFraudReport.pdf |
| 2022 IC3 Elder Fraud Report | https://www.ic3.gov/AnnualReport/Reports/2022_IC3ElderFraudReport.pdf |
| 2023 IC3 Elder Fraud Report | https://www.ic3.gov/AnnualReport/Reports/2023_IC3ElderFraudReport.pdf |
| 2024 IC3 Annual Report (Elder Fraud section) | https://www.ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf |
| 2025 IC3 Annual Report (Elder Fraud and AI sections) | https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf |

Ingested: 60+ complaint counts and reported losses 2019-2025; complainants
losing over $100,000 (2022-2025); published average loss (2022-2025, with a
caveat below); crime-type counts and losses for complainants 60+,
2022-2025 (2022 from the 2024 report's three-year comparison, 2023-2025
from the 2025 report's); Cryptocurrency and AI Related *descriptor* rows;
all-ages AI-related totals for 2025.

Limitations and reconciliation notes:

- Complaint-based and internet-crime focused. Only complaints where age was
  provided enter the 60+ figures; a 60+ complainant may be reporting on
  behalf of a business (notably Business Email Compromise). Complaints are
  not incidence and stated losses are not verified or recovered amounts.
- Crime-type rows do not sum to the headline totals: in 2025 they sum to
  83% of headline complaints and 96% of headline losses, while in 2022
  crime-type losses exceed the headline total. Some complaints apparently
  carry multiple or no crime type. Composition shares are therefore
  reported against both denominators.
- Descriptors (Cryptocurrency, AI Related, Crimes Against Children) overlap
  crime types and must never be added to them.
- "AI Related" was first captured in 2025; absence in earlier years means
  *not measured*, not zero. The 2025 report itself notes many victims do
  not realize AI was involved, so the descriptor is a floor on AI
  involvement among reported complaints, not a measure of AI-enabled fraud.
- The 2024 report's "$83,000 average loss" does not equal total losses /
  complaints ($33,203) and its denominator is not documented; it is stored
  with that caveat and not used. The 2022, 2023, and 2025 published
  averages do reconcile with total/complaints.
- Two cells differ trivially between the 2025 report's single-year and
  three-year tables (Tech/Customer Support count 21,333 vs 21,334; Threats
  of Violence loss $394,040 vs $244,840). The three-year table is used
  consistently.
- Category labels change: "Tech Support" became "Tech/Customer Support" in
  2025; Phishing/Spoofing counts jump in 2024-2025 in a way that likely
  reflects classification/reporting changes as well as behavior, so
  type-level growth rates need that caveat.

### Federal Trade Commission (FTC)

| Report | URL |
|---|---|
| Protecting Older Consumers 2023-2024 (Oct 18, 2024) | https://www.ftc.gov/system/files/ftc_gov/pdf/federal-trade-commission-protecting-older-adults-report_102024.pdf |
| Protecting Older Consumers 2023-2024, press release | https://www.ftc.gov/news-events/news/press-releases/2024/10/ftc-issues-annual-report-congress-agencys-actions-protect-older-adults |
| Protecting Older Consumers 2024-2025 (Dec 1, 2025) | https://www.ftc.gov/system/files/ftc_gov/pdf/P144400-OlderAdultsReportDec2025.pdf |
| Protecting Older Consumers 2025-2026 (Oct 19, 2026) | https://www.ftc.gov/system/files/ftc_gov/pdf/2026-older-adults-report-10192026.pdf |
| Consumer Sentinel Network Data Book 2024 (Mar 2025) | https://www.ftc.gov/system/files/ftc_gov/pdf/csn-annual-data-book-2024.pdf |

Access note: ftc.gov returned HTTP 404 to this project's scripted download
client for every FTC URL above, so FTC figures were read from the
publisher's own PDF/press-release text as rendered by a text-extraction
reader. Only figures stated in prose, footnotes, or tables are transcribed;
values that appear only inside chart images were not guessed. (This is why,
for example, fraud-type dollar totals for older adults are ingested for
2023, where the press release and report text state them, but not read off
the 2024/2025 report charts.)

Ingested: older-adult (60+) reported fraud losses 2020, 2023, 2024, 2025
(publisher-rounded); fraud-report and loss-report counts 2024-2025;
loss-size band counts (<$10k / $10k-$100k / >$100k) for 2020, 2024, 2025;
share of aggregate losses from losses over $100k (2024-2025); median
reported losses by year, age band, and contact method; 2023 fraud-type
losses stated in text; the FTC's underreporting-adjusted overall-cost
estimates for older adults and all ages (2023-2025) and the published
reporting-rate inputs behind them (Raval 2020; Anderson 2021, as cited by
the FTC); the all-age reported-loss brackets footnoted as inputs to that
calculation; and from the CSN Data Book 2024, the age-band table and the
20-band all-ages amount-lost distribution.

Limitations:

- Consumer Sentinel is self-reported, not a survey. Only about 45-46% of
  2024-2025 fraud reports included age, so older-adult figures cover the
  age-known subset. IC3-contributed reports are excluded from the FTC age
  analysis. FTC and IC3 totals overlap in coverage and must never be added.
- Headline older-adult loss totals are rounded by the publisher ("about
  $600 million" in 2020, "more than $1.9 billion" in 2023, "nearly
  $2.4 billion" in 2024, "over $3 billion" in 2025); growth rates computed
  from them are approximate.
- The FTC took no consumer reports from October 1 to November 13, 2025
  (funding lapse), so 2025 reported figures are depressed relative to a
  full year; the FTC's underreporting calculation imputes the missing
  period, the headline reported total does not.
- CSN Data Book dollar calculations use reports indicating losses between
  $1 and $999,999, which truncates the extreme tail. Whether the same cap
  binds every figure in the Protecting Older Consumers reports is not
  stated there, so tail comparisons carry that uncertainty.
- Round-number heaping is visible in the amount-lost bands (e.g. more
  reports at $901-$1,000 than $801-$900), as expected for self-reported
  amounts.
- The CSN Data Book age table sums to 420,159 reports aged 60+ in 2024
  versus 421,031 in Protecting Older Consumers 2024-2025; the small gap
  (different extracts/exclusions) is documented, not forced to reconcile.
- The underreporting estimates are model-based ranges, not measurements:
  the high method assumes Sentinel captures 2.0% of losses under $1,000 and
  6.7% of losses of $1,000 or more (from nine enforcement cases, none with
  average losses of $10,000 or more); the conservative method assumes 100%
  reporting at $10,000 or more. The FTC stresses the scale of
  underreporting at high losses is not well understood.

## Candidate sources not yet ingested

| Source | What it could provide | Main limitations |
|---|---|---|
| Consumer Financial Protection Bureau (CFPB) reports and complaint data | Financial-product complaints, older-adult financial exploitation analyses | Complaints measure problems brought to the CFPB, not all fraud; loss amounts inconsistently structured |
| Financial Crimes Enforcement Network (FinCEN) advisories and SAR-derived analyses | Typologies of elder financial exploitation | SARs are confidential; published analyses are selective |
| Bureau of Justice Statistics victimization resources | Survey-based fraud/identity-theft context | Recall error, category mismatch, rare severe losses hard to measure |
| State attorneys general / adult protective services | Local patterns, enforcement actions | Jurisdiction-specific; selected cases |
| Academic and nonprofit studies | Reporting behavior, mechanisms | Samples/instruments vary; transportability to national totals unclear |

## Fields recorded for every extracted figure

Source and exact report; reference year; population (including the age
definition and whether age had to be provided); category; metric; value and
unit; precision (exact vs publisher-rounded vs lower bound); URL; access
date; and notes on definitions, exclusions, and reconciliation gaps. The
loader in `src/elder_fraud/public_data.py` rejects any table that breaks
this contract.

## Attribution rule

A loss is described as AI-enabled only when the source supports that
classification (currently: the IC3 "AI Related" descriptor, first captured
in 2025, with the under-detection caveat above). Broader elder-fraud totals
are never relabeled as AI-enabled losses.
