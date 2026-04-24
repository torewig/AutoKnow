# Synthetic fixture — NOT real faktisk.no data

`articles.json` is a hand-written, 20-row fixture whose sole purpose is to
exercise the analysis code in environments without network access to
faktisk.no. The targets, claims, and verdicts are **fabricated**. Do not
cite any number produced from this file as evidence about faktisk.no's
real editorial output.

For a real analysis run `scripts/run_scrape.py` and then point
`run_analysis.py` at the resulting file.
