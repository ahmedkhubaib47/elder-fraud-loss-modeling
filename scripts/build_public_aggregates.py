#!/usr/bin/env python3
"""Build ``data/public_aggregates.csv`` from transcribed public aggregates.

Every value below was transcribed from the cited primary source (FTC or FBI
IC3 publication) and carries that source's URL and the access date.  Values
the publisher rounded (e.g. "$2.4 billion") are stored at face value with
``precision`` saying so; they must not be quoted as exact.  Nothing in this
file is estimated by this project: derived quantities are computed later, in
``elder_fraud.aggregate``, from this table.

Transcription notes
-------------------
* IC3 annual/elder reports for 2019-2025 were downloaded as PDFs and read
  with ``pdftotext -layout``.  Headline 60+ complaint/loss totals come from
  each year's age-group table or elder-fraud section.  Crime-type counts and
  losses for 2022 come from the three-year comparison table in the 2024
  report; 2023-2025 come from the three-year comparison tables in the 2025
  report (which agree with the 2024 report for 2023-2024).  Two cells differ
  trivially between the 2025 report's single-year and three-year tables
  (Tech/Customer Support count 21,333 vs 21,334; Threats of Violence loss
  $394,040 vs $244,840); the three-year table is used consistently here.
* FTC PDFs could not be downloaded directly from the build environment
  (ftc.gov returned HTTP 404 to the scripted client), so FTC figures were
  read from the publisher's own PDF/press-release text as rendered by a
  text-extraction reader.  Only figures stated in prose or footnotes are
  transcribed; values that appear only inside chart images are not guessed.
* "AI Related" and "Cryptocurrency" in IC3 tables are *descriptors*
  (medium/tool), not crime types; they overlap the crime-type rows and must
  never be added to them.  Crime-type rows themselves do not sum exactly to
  the headline totals (see docs/data_sources.md), so shares are reported
  against both denominators in the analysis.
"""

from __future__ import annotations

import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ACCESS_DATE = "2026-12-15"

IC3 = "FBI Internet Crime Complaint Center (IC3)"
FTC = "Federal Trade Commission (FTC)"

URLS = {
    "ic3_2019": "https://www.ic3.gov/AnnualReport/Reports/2019_IC3Report.pdf",
    "ic3_elder_2020": "https://www.ic3.gov/AnnualReport/Reports/2020_IC3ElderFraudReport.pdf",
    "ic3_elder_2021": "https://www.ic3.gov/AnnualReport/Reports/2021_IC3ElderFraudReport.pdf",
    "ic3_elder_2022": "https://www.ic3.gov/AnnualReport/Reports/2022_IC3ElderFraudReport.pdf",
    "ic3_elder_2023": "https://www.ic3.gov/AnnualReport/Reports/2023_IC3ElderFraudReport.pdf",
    "ic3_2024": "https://www.ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf",
    "ic3_2025": "https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf",
    "ftc_older_2023_press": (
        "https://www.ftc.gov/news-events/news/press-releases/2024/10/"
        "ftc-issues-annual-report-congress-agencys-actions-protect-older-adults"
    ),
    "ftc_older_2023": (
        "https://www.ftc.gov/system/files/ftc_gov/pdf/"
        "federal-trade-commission-protecting-older-adults-report_102024.pdf"
    ),
    "ftc_older_2024": (
        "https://www.ftc.gov/system/files/ftc_gov/pdf/"
        "P144400-OlderAdultsReportDec2025.pdf"
    ),
    "ftc_older_2025": (
        "https://www.ftc.gov/system/files/ftc_gov/pdf/"
        "2026-older-adults-report-10192026.pdf"
    ),
    "ftc_csn_2024": "https://www.ftc.gov/system/files/ftc_gov/pdf/csn-annual-data-book-2024.pdf",
}

FIELDS = [
    "source", "report", "reference_year", "population", "category", "metric",
    "value", "unit", "precision", "url", "access_date", "notes",
]

ROWS: list[dict[str, object]] = []


def add(source, report, year, population, category, metric, value, unit,
        precision, url_key, notes=""):
    ROWS.append({
        "source": source, "report": report, "reference_year": year,
        "population": population, "category": category, "metric": metric,
        "value": value, "unit": unit, "precision": precision,
        "url": URLS[url_key], "access_date": ACCESS_DATE, "notes": notes,
    })


# ---------------------------------------------------------------- IC3 totals
# (year, complaints 60+, reported losses USD, precision, url_key, report)
IC3_TOTALS = [
    (2019, 68_013, 835_164_766, "exact", "ic3_2019",
     "2019 Internet Crime Report (age-group table)"),
    (2020, 105_301, 966_062_236, "exact", "ic3_elder_2020",
     "2020 IC3 Elder Fraud Report"),
    (2021, 92_371, 1_685_017_829, "exact", "ic3_elder_2021",
     "2021 IC3 Elder Fraud Report"),
    (2022, 88_262, 3_098_100_121, "exact", "ic3_elder_2022",
     "2022 IC3 Elder Fraud Report"),
    (2023, 101_068, 3_427_717_654, "exact", "ic3_elder_2023",
     "2023 IC3 Elder Fraud Report"),
    (2024, 147_127, 4_885_000_000, "rounded_to_nearest_million", "ic3_2024",
     "2024 IC3 Annual Report, Elder Fraud section"),
    (2025, 201_266, 7_748_000_000, "rounded_to_nearest_million", "ic3_2025",
     "2025 IC3 Annual Report, Elder Fraud section"),
]
for year, complaints, losses, precision, key, report in IC3_TOTALS:
    add(IC3, report, year, "complainants aged 60+", "all crime types",
        "complaints", complaints, "complaints", "exact", key,
        "Only complaints where age was provided; a complainant may report "
        "on behalf of a business.")
    add(IC3, report, year, "complainants aged 60+", "all crime types",
        "reported_losses", losses, "USD", precision, key,
        "Losses as stated in complaints; not verified or recovered amounts.")

# IC3 complainants losing more than $100k, and published average loss.
for year, value, key, report in [
    (2022, 5_456, "ic3_elder_2022", "2022 IC3 Elder Fraud Report"),
    (2023, 5_920, "ic3_elder_2023", "2023 IC3 Elder Fraud Report"),
    (2024, 7_500, "ic3_2024", "2024 IC3 Annual Report, Elder Fraud section"),
    (2025, 12_444, "ic3_2025", "2025 IC3 Annual Report, Elder Fraud section"),
]:
    add(IC3, report, year, "complainants aged 60+", "all crime types",
        "complainants_losing_over_100k", value, "complainants", "exact", key)

for year, value, key, report, note in [
    (2022, 35_101, "ic3_elder_2022", "2022 IC3 Elder Fraud Report",
     "Published as average loss per victim; equals total losses / complaints."),
    (2023, 33_915, "ic3_elder_2023", "2023 IC3 Elder Fraud Report",
     "Published as average loss per complaint; equals total losses / complaints."),
    (2024, 83_000, "ic3_2024", "2024 IC3 Annual Report, Elder Fraud section",
     "Published as 'average loss' with no denominator stated. It does NOT "
     "equal total losses / complaints ($33,203); the denominator is not "
     "documented in the report, so this figure is not used in analysis."),
    (2025, 38_500, "ic3_2025", "2025 IC3 Annual Report, Elder Fraud section",
     "Published as average loss; equals total losses / complaints to rounding."),
]:
    add(IC3, report, year, "complainants aged 60+", "all crime types",
        "published_average_loss", value, "USD", "rounded", key, note)

# ------------------------------------------------- IC3 crime types 2022-2025
# category -> {year: (count, losses)}; None = not captured that year.
# "descriptor:" rows overlap crime types and must not be summed with them.
IC3_TYPES: dict[str, dict[int, tuple[int, int] | None]] = {
    "Advanced Fee": {2022: (3_153, 49_322_099), 2023: (1_951, 67_923_263),
                     2024: (1_897, 41_622_868), 2025: (2_020, 65_877_660)},
    "Business Email Compromise": {2022: (3_938, 477_342_728), 2023: (3_080, 382_372_731),
                                  2024: (3_300, 385_001_099), 2025: (4_566, 568_048_472)},
    "Botnet": {2022: (33, 120_621), 2023: (17, 23_142),
               2024: (23, 14_852), 2025: (36, 945_812)},
    "Charity": {2022: None, 2023: None, 2024: None, 2025: (126, 3_474_668)},
    "Confidence/Romance": {2022: (7_166, 419_768_142), 2023: (6_740, 356_888_968),
                           2024: (7_626, 389_312_356), 2025: (10_188, 584_032_745)},
    "Credit Card/Check Fraud": {2022: (4_956, 61_649_198), 2023: (3_182, 37_862_023),
                                2024: (3_226, 33_813_267), 2025: (5_200, 71_880_416)},
    "Data Breach": {2022: (333, 17_681_749), 2023: (336, 23_913_130),
                    2024: (300, 28_546_213), 2025: (350, 48_555_751)},
    "Employment": {2022: (1_286, 6_403_021), 2023: (1_079, 6_835_684),
                   2024: (1_928, 37_882_347), 2025: (2_853, 78_712_899)},
    "Extortion": {2022: (4_285, 15_555_047), 2023: (5_396, 23_093_451),
                  2024: (12_618, 24_901_693), 2025: (9_111, 54_309_050)},
    "Government Impersonation": {2022: (3_425, 136_500_338), 2023: (3_517, 179_646_103),
                                 2024: (4_521, 208_096_366), 2025: (8_628, 413_206_251)},
    "Harassment/Stalking": {2022: (754, 254_659), 2023: (568, 1_930_347),
                            2024: (696, 713_693), 2025: (1_160, 3_134_436)},
    "Identity Theft": {2022: (4_825, 42_653_578), 2023: (3_010, 34_551_900),
                       2024: (4_064, 28_463_106), 2025: (5_359, 48_546_133)},
    "Investment": {2022: (4_661, 990_235_119), 2023: (6_443, 1_243_010_600),
                   2024: (9_448, 1_834_242_515), 2025: (16_926, 3_519_296_354)},
    "IPR/Copyright and Counterfeit": {2022: (235, 203_140), 2023: (152, 183_169),
                                      2024: (163, 1_076_710), 2025: (316, 4_493_512)},
    "Lottery/Sweepstakes/Inheritance": {2022: (2_388, 69_845_106), 2023: (1_771, 67_396_206),
                                        2024: (1_711, 75_897_926), 2025: (2_785, 136_328_519)},
    "Malware": {2022: (125, 1_851_421), 2023: (67, 261_144),
                2024: (45, 187_911), 2025: (138, 3_433_325)},
    "Non-Payment/Non-Delivery": {2022: (7_985, 51_531_615), 2023: (6_693, 59_018_965),
                                 2024: (7_646, 76_794_753), 2025: (9_743, 127_041_813)},
    "Other": {2022: (2_016, 31_410_237), 2023: (1_447, 72_707_042),
              2024: (2_017, 111_300_637), 2025: (3_001, 153_412_996)},
    "Overpayment": {2022: (1_183, 10_977_231), 2023: (698, 7_496_049),
                    2024: (527, 5_900_921), 2025: (477, 8_045_862)},
    "Personal Data Breach": {2022: (7_849, 127_736_607), 2023: (7_333, 109_724_027),
                             2024: (9_827, 254_187_196), 2025: (11_705, 324_470_413)},
    "Phishing/Spoofing": {2022: (8_369, 36_715_205), 2023: (2_856, 3_355_436),
                          2024: (23_252, 20_202_521), 2025: (48_064, 77_020_936)},
    "Ransomware": {2022: (215, 210_052), 2023: (175, 635_548),
                   2024: (208, 43_199), 2025: (358, 5_644_789)},
    "Real Estate": {2022: (1_862, 135_239_020), 2023: (1_498, 65_634_851),
                    2024: (1_765, 76_324_236), 2025: (2_473, 123_671_936)},
    "SIM Swap": {2022: (301, 19_515_629), 2023: (174, 15_148_072),
                 2024: (205, 6_342_329), 2025: (222, 6_741_791)},
    # Labeled "Tech Support" through 2024, "Tech/Customer Support" in 2025.
    "Tech/Customer Support": {2022: (17_810, 587_831_698), 2023: (17_696, 589_759_770),
                              2024: (16_777, 982_440_006), 2025: (21_334, 1_040_879_243)},
    "Threats of Violence": {2022: (166, 376_458), 2023: (115, 5_128_768),
                            2024: (111, 300_488), 2025: (348, 244_840)},
    "descriptor: Cryptocurrency": {2022: (9_991, 1_088_330_051), 2023: (16_968, 1_653_484_444),
                                   2024: (33_369, 2_839_333_197), 2025: (42_271, 4_347_081_557)},
    "descriptor: AI Related": {2022: None, 2023: None, 2024: None,
                               2025: (3_143, 352_496_231)},
    "descriptor: Crimes Against Children": {2022: (84, 48_373), 2023: (26, 1_159_939),
                                            2024: (25, 231_600), 2025: (94, 5_806_300)},
}
for category, by_year in IC3_TYPES.items():
    for year, pair in by_year.items():
        if pair is None:
            continue
        count, losses = pair
        key = "ic3_2024" if year == 2022 else "ic3_2025"
        report = ("2024 IC3 Annual Report, Elder Fraud three-year comparison"
                  if year == 2022 else
                  "2025 IC3 Annual Report, Elder Fraud three-year comparison")
        note = ("Descriptor (medium/tool); overlaps crime types, do not add."
                if category.startswith("descriptor:") else
                "Crime-type rows do not sum exactly to headline totals.")
        if category == "descriptor: AI Related":
            note += (" First captured in 2025; absence in earlier years means "
                     "not measured, not zero. Victims often do not know AI "
                     "was involved (2025 report, AI section).")
        add(IC3, report, year, "complainants aged 60+", category,
            "complaints", count, "complaints", "exact", key, note)
        add(IC3, report, year, "complainants aged 60+", category,
            "reported_losses", losses, "USD", "exact", key, note)

# IC3 AI-related complaints, all ages, 2025 (context for the 60+ descriptor).
add(IC3, "2025 IC3 Annual Report, AI section", 2025, "all ages",
    "descriptor: AI Related", "complaints", 22_364, "complaints", "exact",
    "ic3_2025", "Complaints reporting AI-related information.")
add(IC3, "2025 IC3 Annual Report, AI section", 2025, "all ages",
    "descriptor: AI Related", "reported_losses", 893_346_472, "USD", "exact",
    "ic3_2025", "Adjusted losses of AI-related complaints.")

# ------------------------------------------------------------------ FTC rows
FTC_POP = "consumers aged 60+ reporting to Consumer Sentinel (age provided)"
# Headline reported losses (publisher-rounded) and report counts.
for year, losses, precision, key, report, note in [
    (2020, 600_000_000, "approximate_rounded", "ftc_older_2025",
     "Protecting Older Consumers 2025-2026",
     "Published as 'about $600 million'."),
    (2023, 1_900_000_000, "approximate_lower_bound", "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)",
     "Published as 'more than $1.9 billion'."),
    (2024, 2_400_000_000, "approximate_rounded", "ftc_older_2024",
     "Protecting Older Consumers 2024-2025",
     "Published as 'nearly $2.4 billion'."),
    (2025, 3_000_000_000, "approximate_lower_bound", "ftc_older_2025",
     "Protecting Older Consumers 2025-2026",
     "Published as 'over $3 billion' / 'about $3 billion'. FTC took no "
     "consumer reports 2025-10-01 to 2025-11-13 (funding lapse)."),
]:
    add(FTC, report, year, FTC_POP, "all fraud types", "reported_losses",
        losses, "USD", precision, key, note)

for year, reports, loss_reports, key, report in [
    (2024, 421_031, 109_580, "ftc_older_2024", "Protecting Older Consumers 2024-2025"),
    (2025, 469_597, 123_000, "ftc_older_2025", "Protecting Older Consumers 2025-2026"),
]:
    add(FTC, report, year, FTC_POP, "all fraud types", "fraud_reports",
        reports, "reports", "exact", key,
        "Reports including age information only (about 45-46% of fraud "
        "reports included age). IC3-contributed reports excluded from the "
        "FTC age analysis.")
    add(FTC, report, year, FTC_POP, "all fraud types", "loss_reports",
        loss_reports, "reports",
        "exact" if year == 2024 else "approximate_rounded", key,
        "Reports indicating a monetary loss." +
        (" Published as 'about 123,000'; loss-size bands sum to 122,559."
         if year == 2025 else ""))

# Loss-size band counts (exact, from footnotes in the two latest reports).
for year, bands, key, report in [
    (2020, [("<10000", 60_930), ("10000_to_100000", 6_965), ("over_100000", 1_136)],
     "ftc_older_2025", "Protecting Older Consumers 2025-2026"),
    (2024, [("<10000", 84_776), ("10000_to_100000", 19_679), ("over_100000", 5_125)],
     "ftc_older_2024", "Protecting Older Consumers 2024-2025"),
    (2025, [("<10000", 93_135), ("10000_to_100000", 22_655), ("over_100000", 6_769)],
     "ftc_older_2025", "Protecting Older Consumers 2025-2026"),
]:
    for band, count in bands:
        add(FTC, report, year, FTC_POP, f"loss size band {band}",
            "loss_reports", count, "reports", "exact", key,
            "Band boundaries as published: under $10,000; $10,000-$100,000; "
            "over $100,000.")

# Share of aggregate reported losses from losses over $100k.
for year, share, key, report in [
    (2024, 0.68, "ftc_older_2024", "Protecting Older Consumers 2024-2025"),
    (2025, 0.70, "ftc_older_2025", "Protecting Older Consumers 2025-2026"),
]:
    add(FTC, report, year, FTC_POP, "loss size band over_100000",
        "share_of_reported_losses", share, "share", "rounded", key,
        "Published as a whole percentage.")

# Median reported individual losses.
for year, population, category, value, key, report in [
    (2023, FTC_POP, "all fraud types", 650, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2023, "consumers aged 70-79 reporting to Consumer Sentinel",
     "all fraud types", 804, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2023, "consumers aged 80+ reporting to Consumer Sentinel",
     "all fraud types", 1_450, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2024, FTC_POP, "all fraud types", 900, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2024, "consumers aged 80+ reporting to Consumer Sentinel",
     "all fraud types", 1_650, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2024, FTC_POP, "contact method: phone call", 2_210, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2024, FTC_POP, "contact method: social media", 650, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2025, FTC_POP, "all fraud types", 900, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
    (2025, "consumers aged 80+ reporting to Consumer Sentinel",
     "all fraud types", 2_000, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
    (2025, FTC_POP, "contact method: phone call", 3_000, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
    (2025, FTC_POP, "contact method: social media", 599, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
]:
    add(FTC, report, year, population, category, "median_reported_loss",
        value, "USD", "rounded", key,
        "Median among reports indicating a monetary loss.")

# FTC fraud-type losses for older adults, 2023 (press release) and the one
# 2024 type figure stated in prose (tech support, press release).
for year, category, value, key, report in [
    (2023, "investment scams", 538_000_000, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2023, "business imposters", 311_000_000, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2023, "romance scams", 277_000_000, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2023, "government impersonation", 254_000_000, "ftc_older_2023",
     "Protecting Older Consumers 2023-2024"),
    (2023, "friends and family impersonation", 36_000_000, "ftc_older_2023",
     "Protecting Older Consumers 2023-2024"),
]:
    add(FTC, report, year, FTC_POP, category, "reported_losses", value,
        "USD", "rounded_to_nearest_million", key)

# FTC underreporting-adjusted overall-cost estimates for older adults.
for year, low, high, key, report in [
    (2023, 7_100_000_000, 61_500_000_000, "ftc_older_2023_press",
     "Protecting Older Consumers 2023-2024 (press release)"),
    (2024, 10_100_000_000, 81_500_000_000, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2025, 13_300_000_000, 119_500_000_000, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
]:
    if low is not None:
        add(FTC, report, year, "consumers aged 60+ (estimated, incl. unreported)",
            "all fraud types", "estimated_total_cost_conservative", low, "USD",
            "rounded", key,
            "FTC conservative method: assumes 100% reporting of losses of "
            "$10,000 or more (plus published reporting rates below that).")
    add(FTC, report, year, "consumers aged 60+ (estimated, incl. unreported)",
        "all fraud types", "estimated_total_cost_high", high, "USD", "rounded",
        key,
        "FTC high method: assumes Sentinel captures 2.0% of losses under "
        "$1,000 and 6.7% of losses of $1,000 or more (Raval 2020, via FTC).")

# Published reporting-rate inputs used by the FTC (cited studies, via FTC).
add(FTC, "Protecting Older Consumers 2024-2025 (citing Raval 2020)", 2024,
    "mass-market fraud victims in nine FTC enforcement cases",
    "loss under $1,000 (case average)", "reporting_rate", 0.020, "share",
    "rounded", "ftc_older_2024",
    "Average reporting rate in cases with average losses under $1,000; "
    "none of the nine cases had average losses of $10,000 or more.")
add(FTC, "Protecting Older Consumers 2024-2025 (citing Raval 2020)", 2024,
    "mass-market fraud victims in nine FTC enforcement cases",
    "loss $1,000 or more (case average)", "reporting_rate", 0.067, "share",
    "rounded", "ftc_older_2024",
    "Average reporting rate in cases with average losses over $1,000.")
add(FTC, "Protecting Older Consumers 2024-2025 (citing Anderson 2021)", 2024,
    "mass-market consumer fraud victims (survey)", "all fraud types",
    "reporting_rate_to_government_or_bbb", 0.048, "share", "rounded",
    "ftc_older_2024",
    "Share who said they complained to a government entity or a Better "
    "Business Bureau; surveyed frauds generally had low losses (median $100 "
    "in the 2017 survey).")

# All-age reported-loss brackets the FTC used for its underreporting
# arithmetic (footnotes; includes IC3-contributed subset).  These allow an
# exact replication check of the FTC's published all-age estimates.
for year, brackets, key, report in [
    (2024, [("under_1000", 154_000_000), ("1000_or_more", 12_600_000_000),
            ("1000_to_10000", 791_000_000), ("10000_or_more", 11_800_000_000)],
     "ftc_older_2024", "Protecting Older Consumers 2024-2025"),
    (2025, [("under_1000", 178_000_000), ("1000_or_more", 16_900_000_000)],
     "ftc_older_2025", "Protecting Older Consumers 2025-2026"),
]:
    for band, value in brackets:
        add(FTC, report, year, "all ages reporting to Consumer Sentinel "
            "(incl. IC3-contributed subset)", f"loss size band {band}",
            "reported_losses", value, "USD", "rounded", key,
            "Input to the FTC underreporting calculation, as footnoted." +
            (" Includes FTC estimate for the 2025 funding-lapse period."
             if year == 2025 else ""))
for year, low, high, key, report in [
    (2023, 23_700_000_000, 158_300_000_000, "ftc_older_2023",
     "Protecting Older Consumers 2023-2024"),
    (2024, 31_300_000_000, 195_900_000_000, "ftc_older_2024",
     "Protecting Older Consumers 2024-2025"),
    (2025, 38_100_000_000, 261_500_000_000, "ftc_older_2025",
     "Protecting Older Consumers 2025-2026"),
]:
    add(FTC, report, year, "all ages (estimated, incl. unreported)",
        "all fraud types", "estimated_total_cost_conservative", low, "USD",
        "rounded", key, "FTC conservative underreporting method.")
    add(FTC, report, year, "all ages (estimated, incl. unreported)",
        "all fraud types", "estimated_total_cost_high", high, "USD",
        "rounded", key, "FTC high underreporting method (2.0% / 6.7%).")

# CSN Data Book 2024: age-band table (all fraud reports with age provided).
CSN_AGE = [
    # band, reports, total lost USD (rounded $M), % reporting a loss, median
    ("19 and under", 30_330, 55_000_000, 0.51, 189),
    ("20-29", 155_346, 430_000_000, 0.44, 417),
    ("30-39", 203_764, 810_000_000, 0.40, 450),
    ("40-49", 191_508, 971_000_000, 0.38, 500),
    ("50-59", 175_898, 1_006_000_000, 0.35, 520),
    ("60-69", 208_896, 1_180_000_000, 0.29, 691),
    ("70-79", 159_550, 887_000_000, 0.24, 1_000),
    ("80 and over", 51_713, 319_000_000, 0.21, 1_650),
]
for band, reports, losses, share_loss, median in CSN_AGE:
    pop = f"consumers aged {band} reporting to Consumer Sentinel"
    report = "Consumer Sentinel Network Data Book 2024"
    add(FTC, report, 2024, pop, "all fraud types", "fraud_reports", reports,
        "reports", "exact", "ftc_csn_2024",
        "45% of 2024 fraud reports included usable age information "
        "(1,177,005 of 2,600,678).")
    add(FTC, report, 2024, pop, "all fraud types", "reported_losses", losses,
        "USD", "rounded_to_nearest_million", "ftc_csn_2024",
        "Dollar calculations in the Data Book use reports indicating losses "
        "between $1 and $999,999.")
    add(FTC, report, 2024, pop, "all fraud types", "share_reporting_a_loss",
        share_loss, "share", "rounded", "ftc_csn_2024")
    add(FTC, report, 2024, pop, "all fraud types", "median_reported_loss",
        median, "USD", "rounded", "ftc_csn_2024",
        "Median among reports indicating a monetary loss.")

# CSN Data Book 2024: all-age amount-lost distribution (grouped severity).
CSN_BANDS = [
    ("1_to_100", 243_174), ("101_to_200", 114_336), ("201_to_300", 67_064),
    ("301_to_400", 44_982), ("401_to_500", 46_752), ("501_to_600", 26_702),
    ("601_to_700", 19_271), ("701_to_800", 19_664), ("801_to_900", 14_019),
    ("901_to_1000", 28_146), ("1001_to_2000", 97_799),
    ("2001_to_3000", 42_845), ("3001_to_4000", 25_466),
    ("4001_to_5000", 22_667), ("5001_to_6000", 12_607),
    ("6001_to_7000", 9_348), ("7001_to_8000", 8_770),
    ("8001_to_9000", 6_372), ("9001_to_10000", 12_828),
    ("over_10000", 124_708),
]
for band, count in CSN_BANDS:
    add(FTC, "Consumer Sentinel Network Data Book 2024", 2024,
        "all ages reporting to Consumer Sentinel", f"loss size band {band}",
        "loss_reports", count, "reports", "exact", "ftc_csn_2024",
        "Amount lost based on reports indicating $1-$999,999. Round-number "
        "heaping is visible (e.g. $901-$1,000 exceeds $801-$900).")
add(FTC, "Consumer Sentinel Network Data Book 2024", 2024,
    "all ages reporting to Consumer Sentinel", "all fraud types",
    "fraud_reports", 2_600_678, "reports", "exact", "ftc_csn_2024")
add(FTC, "Consumer Sentinel Network Data Book 2024", 2024,
    "all ages reporting to Consumer Sentinel", "all fraud types",
    "loss_reports", 987_520, "reports", "exact", "ftc_csn_2024",
    "38% of fraud reports indicated money was lost.")
add(FTC, "Consumer Sentinel Network Data Book 2024", 2024,
    "all ages reporting to Consumer Sentinel", "all fraud types",
    "reported_losses", 12_537_194_708, "USD", "exact", "ftc_csn_2024",
    "Total fraud losses; dollar calculations use $1-$999,999 reports.")
add(FTC, "Consumer Sentinel Network Data Book 2024", 2024,
    "all ages reporting to Consumer Sentinel", "all fraud types",
    "median_reported_loss", 497, "USD", "rounded", "ftc_csn_2024")


def main() -> None:
    out = REPO_ROOT / "data" / "public_aggregates.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(ROWS, key=lambda r: (str(r["source"]), int(r["reference_year"]),
                                       str(r["population"]), str(r["category"]),
                                       str(r["metric"])))
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
