# Methodology

## 1. Source

We collect fact-check articles published on `https://www.faktisk.no/`. Each
article contains:

- A **claim** (a short quote from a politician, outlet, or social media post).
- A **target** (the person/organisation that made the claim).
- A **verdict** — faktisk.no's rating of the claim (see §3).
- Article text explaining the verdict.

The scraper (`src/faktisk/scraper.py`) walks the article index and extracts
these fields from the rendered HTML. It respects `robots.txt` and uses a
short polite delay between requests.

## 2. Political-lean coding (left / center / right)

Actors are mapped to political blocks via **party affiliation**, the
standard approach in Norwegian political science (see e.g. Allern & Karlsen,
*The Media and Politics in Norway*). The assignment follows the
conventional left–right placement of the Storting parties:

| Block   | Parties                             |
|---------|-------------------------------------|
| left    | Rødt (R), SV, Arbeiderpartiet (AP), Miljøpartiet De Grønne (MDG) |
| center  | Senterpartiet (Sp), Venstre (V), Kristelig Folkeparti (KrF) |
| right   | Høyre (H), Fremskrittspartiet (FrP) |

`src/faktisk/actors.py` keeps an explicit lookup of party names, party
abbreviations, and named individuals (current and recent party leaders,
cabinet members, parliamentary-group leaders). Lookups are
case-insensitive and accept common spelling variants. Actors that cannot
be placed — media outlets, foreign politicians, private individuals,
organisations — are coded as `other` and excluded from the left/center/right
comparison.

**Caveats.**
- MDG's left/center placement is contested in the Norwegian literature; we
  place it on the left following the convention used by e.g. the
  Norwegian Citizen Panel. A `--mdg-as-center` flag is provided to test
  robustness.
- Individuals shift parties; the lookup is a snapshot and should be
  reviewed when the coding changes.

## 3. Verdict → stance mapping

faktisk.no uses a fixed Norwegian-language verdict scale. We map it to an
ordinal *stance* that captures how much support the article gives to the
claim:

| Verdict (Norwegian)           | Stance        | Score |
|-------------------------------|---------------|-------|
| Faktisk helt sant             | supports      |  +2   |
| Delvis sant                   | partly supports | +1   |
| Ikke sikkert / Uavgjort       | neutral       |   0   |
| Delvis feil                   | partly refutes | -1   |
| Faktisk helt feil / Faktisk feil | refutes    |  -2   |

This is **stance detection by proxy**: faktisk.no's verdict *is* the
article's stance toward the claim. It does not require a separate NLP
model, which makes the measurement transparent and reproducible. The
scaffolding in `src/faktisk/stance.py` also exposes a hook for an
embedding-based classifier on the article body, which can be swapped in
for robustness checks.

## 4. What "political lean of faktisk.no" means here

We operationalise it via two observables:

1. **Target asymmetry** — If one block is fact-checked systematically more
   often than another, faktisk.no's *attention* is asymmetric. Computed
   as the share of articles per block after excluding `other`.
2. **Verdict asymmetry** — For articles whose target has a left/right
   placement, is the distribution of verdicts different across blocks?
   Tested with a chi-square test of independence on the 2D table
   (block × verdict) and summarised as a mean stance per block.

Neither of these, on its own, proves editorial bias — a block can be
fact-checked more simply because it makes more fact-checkable claims, or
because it currently holds government. The pipeline reports both numbers
and leaves interpretation to the reader.

## 5. Limitations

- Actor dictionary is a snapshot; re-run with an updated list for current
  analyses.
- Non-politician targets (media, foreign leaders, online rumours) are a
  substantial share of faktisk.no's output and are deliberately excluded
  from the lean analysis.
- The verdict→stance map is ordinal but the gap between "Delvis sant" and
  "Delvis feil" is not necessarily equal to the gap between "Delvis feil"
  and "Faktisk helt feil"; treat the mean stance as a rank statistic, not
  an interval measurement.
- The synthetic fixture in `data/sample/` is **not** representative of
  faktisk.no's real output and is included only so the code is runnable in
  environments without network access.

## 6. References

- Allern, S., & Karlsen, R. (2024). *Political Journalism in Norway*.
- Aalberg, T., & Jenssen, A. T. (2007). Partisan and Structural Biases in
  News Coverage of the 2005 Norwegian Election Campaign.
- Graves, L. (2016). *Deciding What's True: The Rise of Political
  Fact-Checking in American Journalism*. Columbia University Press.
