# AutoKnow — Computational text analysis of political lean on faktisk.no

Pipeline for measuring political lean in the Norwegian fact-checker
[faktisk.no](https://www.faktisk.no/). Produces two quantitative views:

1. **Target distribution** — which political actors are fact-checked, grouped
   into `left` / `center` / `right` using party affiliation.
2. **Stance per target** — the verdict each article assigns to a claim
   (`true` … `false`), treated as the article's *stance* toward the checked
   claim. Aggregated per political block, this shows whether one side is
   fact-checked more harshly than another.

## What this repo is / is not

- **Is:** a reproducible pipeline — scraper, actor classifier, verdict parser,
  stance mapper, aggregator, and a small test suite.
- **Is not:** a finished verdict about bias. The conclusions depend entirely
  on the data produced by `scripts/run_scrape.py`, which must run in an
  environment that can reach `faktisk.no`. The repo ships a tiny synthetic
  fixture (`data/sample/articles.json`) purely so the analysis code can be
  exercised end-to-end; **do not cite its output as evidence of bias**.

## Layout

```
src/faktisk/        scraper, actor/verdict/stance modules, aggregation
scripts/            entry points (run_scrape.py, run_analysis.py)
data/sample/        synthetic fixture (clearly labelled)
results/            written by run_analysis.py
tests/              unit tests for the deterministic parts
METHODOLOGY.md      definitions, coding scheme, limitations
```

## Run it

```bash
pip install -r requirements.txt

# 1. Scrape (needs network access to faktisk.no)
python scripts/run_scrape.py --out data/raw/articles.json --max-pages 50

# 2. Analyse (works offline once data is present)
python scripts/run_analysis.py --in data/raw/articles.json --out results/

# 2b. Or exercise the pipeline on the synthetic fixture
python scripts/run_analysis.py --in data/sample/articles.json --out results/sample/
```

Outputs: `results/summary.json`, `results/actor_counts.csv`,
`results/verdict_by_lean.csv`, plus a plaintext report at
`results/report.txt`.

## Tests

```bash
python -m pytest tests/ -q
```

See [`METHODOLOGY.md`](METHODOLOGY.md) for the coding scheme, known
limitations, and how to extend the actor list.
