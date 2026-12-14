# Data-source register

**Status: research in progress.** This register describes candidate public
sources and their limitations. It intentionally contains no copied headline
figures: values will be entered only with a dataset version, access date,
table definition, and reproducible extraction script.

| Source | What it can provide | Main limitations for this research |
|---|---|---|
| Federal Trade Commission (FTC) Consumer Sentinel / fraud reports and older-adult fraud reporting | Consumer-reported fraud categories, age breakdowns in published analyses, reported losses, payment methods in some releases | Voluntary reporting; duplicate and incomplete reports; category definitions change; "AI-enabled" attribution is generally not a clean field; reported losses are not population totals |
| FBI Internet Crime Complaint Center (IC3) annual reports and elder-fraud releases | Internet-crime complaints, victim age groups, reported losses, crime types | Complaint-based and internet-focused; reporting propensity varies by loss size and victim resources; complaint counts are not incidence; public tables are aggregated |
| Consumer Financial Protection Bureau (CFPB) reports and complaint data | Financial-product complaints, narratives in some datasets, older-adult financial exploitation analyses | Complaints measure problems brought to the CFPB, not all fraud; loss amounts are inconsistently structured; product coverage is uneven |
| Financial Crimes Enforcement Network (FinCEN) advisories and SAR-derived analyses | Typologies of elder financial exploitation and payment patterns observed by financial institutions | Suspicious Activity Reports are confidential and not a public victim-level dataset; published analyses are selective and institution-reporting dependent |
| Bureau of Justice Statistics victimization resources | Survey-based context on fraud and identity theft victimization | Survey coverage, recall error, proxy response, and category mismatch with AI-enabled scams; severe rare losses are hard to measure in household surveys |
| State attorneys general and adult protective services publications | Local case patterns, enforcement actions, service-system context | Jurisdiction-specific definitions and coverage; enforcement cases are selected, not representative |
| Academic and nonprofit studies of scams and older adults | Survey instruments, reporting behavior, psychological and social mechanisms | Samples and instruments vary; estimates may not transport to national loss totals; publication and sponsorship bias must be assessed |

## Fields to record for every extracted dataset

- Publisher and exact release/table name
- URL or DOI and access date
- Reference period and population covered
- Age definition for "older adult"
- Fraud/scam category definitions and any AI-enabled flag
- Whether amounts are reported, verified, attempted, or recovered losses
- Unit of observation: complaint, victim, transaction, account, or case
- Duplicate handling and missing-data rules
- Known top-coding, rounding, or suppression
- License or terms of use
- Extraction script and checksum of the downloaded file

## Attribution rule

A loss will be described as AI-enabled only when the source supports that
classification or when a transparent coding protocol is applied and validated.
Broader elder-fraud totals will not be relabeled as AI-enabled losses.
