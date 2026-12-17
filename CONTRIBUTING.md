# Contributing

Contributions and corrections are welcome through GitHub issues and
pull requests.

- Keep public-data, synthetic, and model-based results clearly
  separated and labeled; never present synthetic or scenario output
  as an empirical finding.
- Cite the primary source (with URL and access date) for every
  external figure, and do not add confidential, proprietary, or
  personal data.
- Add new aggregate figures only with source, report, reference year, population, URL, access date, and precision recorded per row.
- Run the test suite before submitting:
  `python -m unittest discover -s tests -v`.
- Use American spelling and keep claims proportional to the evidence
  in `results/`.
