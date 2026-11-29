# EWG High-Injury Network Explorer — working prototype

Built by ChiResearch Technologies, LLC for **Solicitation 2026RFP8-HIN**, FY 2027
High-Injury Network Update, East-West Gateway Council of Governments. Provided at
no cost to the Council.

## What this is

Three analytical tasks from the solicitation, run end to end on data the Council
has already published, with the result in a browsable application.

| Task | What is demonstrated here |
|---|---|
| Reproduce the 2024 scoring layer | 180 of 190 scored rows recompute to the published value |
| Quality-check the inherited data | 10 exceptions isolated, with the pattern that explains them |
| A method the single ranked list cannot provide | Convergence Excess, run on all 96 published corridors |
| Accessible public-facing display | The published tier palette measured, and a compliant successor |

## What is real, and what is absent

**Real.** Every location, score, fatal and serious injury count, extent, length,
county and list tag is read from *Gateway to Safer Roadways: St. Louis Regional
Safety Action Plan*, 17 June 2024 — priority lists on pages 65 to 84, methodology
on Appendix B pages 14 and 20. 259 locations across the five published lists.

**Absent.** There is no map, no corridor geometry, no individual crash record and
no AADT. ChiResearch holds none of it. Addendum 2 Question 5 places the state
crash files with MoDOT and IDOT, and the update obtains them after award. A
prototype that drew corridors would be drawing invented lines.

## Findings

**The Appendix B page 14 ambiguity is settled, from the published data alone.**
Page 14 states the formula as `(1.5 × fatal) + serious injury`, then describes one
fatal and two serious injury crashes and prints 4.5, where the formula yields 3.5.
The priority lists answer it. Rank 1, West Florissant Ave: `(1.5 × 9 + 34) ÷ 5 ÷
1.80 = 5.28`, the printed value exactly. The formula stands as written; the 4.5 is
a typographic error. All 71 intersections and all 23 interstate corridors
reproduce without a single exception, which confirms the unnormalised intersection
score and, through the hot spot scores being uniformly divisible by 0.25, the
near-crash divisor of four.

**Ten corridor rows do not reconcile, and the pattern is one-directional.** In
nine of the ten the published score implies a *longer* corridor than the length
printed beside it; one implies shorter. Rank 81 is the clearest case: 14 serious
injury crashes, no fatalities, printed length 2.47, and the published 1.12 is
reproduced exactly by a length of 2.50. That is the signature of corridors scored
on GIS-measured lengths whose length column was afterwards trimmed or re-clipped,
not of arithmetic error. It is the first question to put to the Council at project
onset, because these rows' list positions depend on which length was used.

**Three misspellings and one naming inconsistency.** `St Charels St` (rank 93),
`Chambers Rod` (rank 10), `Kingshigway` (rank 47, spelled correctly in four other
rows). More consequential: the same state route appears as `MO Route 30` in three
rows and `MO 30 (Gravois Rd)` in three others, which will silently split one route
in two on any join to state route data.

**The published display tiers do not meet Section 508.** The yellow sits at
lightness 0.82, outside the 0.43–0.78 band a mark needs on a white surface. Red
and orange are 14.9 apart in perceptual distance in full colour vision, below the
floor of 15, and 11.7 under deuteranopia. Orange and yellow fall below 3:1
contrast against white at 2.99 and 1.76. Survivable on a printed map with a
legend; not in an interactive application where tier is carried by line colour.
A compliant successor preserving the red → orange → amber → blue reading order is
included and measured.

## Convergence Excess

A severity-ordered list answers one question: where are the most weighted fatal
and serious injury crashes per mile. It cannot answer which corridors carry *more
convergence of risk factors than their severity rank predicts*.

1. Rank all 96 published corridors by weighted KSI per year per mile.
2. Cut them into ten equal-count bins. The bin is the control for severity, so no
   comparison is ever between a high-severity corridor and a low-severity one.
3. Within each bin, measure the empirical rate at which each of the nine other
   Top 10 percent lists appears, from the Council's own table.
4. A corridor's expected appearance count is the sum of its own bin's nine rates.
5. **Convergence excess = observed appearances − expected.**

Because expected is a bin mean, excess compares a corridor against its severity
peers and sums to roughly zero within each bin by construction. No crash record is
used, no crash reduction is estimated, and nothing is modelled.

The method agrees with the Council at the very top — MO 367 and Halls Ferry Rd,
published ranks 2 and 3, both carry positive excess — and disagrees in the middle
and the tail, where a severity-only ordering carries least information. Jennings
Station Rd sits at published rank 22 with the largest excess in the region: seven
other Top 10 percent lists against 3.22 expected for its severity bin. US 67 in
St. Charles sits at published rank 93 and carries four appearances against 1.22
expected. Neither is visible in a severity ranking.

## Contents

Everything sits at the repository root, so the GitHub Pages site serves
`index.html` directly.

```
index.html                   the dashboard — five tabs, one application
methodology.html             the Scoring Methodology Reproduction, a written walkthrough
ewg_priority_lists.json      259 locations extracted from the Action Plan
convergence_excess.json      the 96 corridors with bin, observed, expected, excess
extract_priority_lists.py    PDF extraction
reconcile_scoring.py         the interval reconciliation test
convergence_excess.py        the Stage 1 method
```

Live at **https://chiresearchai.github.io/ewg-hin-explorer/**

One application, plus one written exhibit.

`index.html` opens on the **Overview** — the at-a-glance layer for Task #3, laid
out after the two applications the solicitation itself cites as considerations
(the Boston Region MPO Vision Zero dashboard and the DRCOG crash dashboard).
Four tabs carry the corridor-level work, each labelled with the task it answers:

| Tab | Task | What it shows |
|---|---|---|
| Overview | #3 New Safety Dashboard | Region KPIs, KSI by jurisdiction, contributing factors, conditions |
| Priority lists | #4 Updated Regional Priority Lists | All five published lists, searchable and filterable |
| Reproduction check | #2 HIN Data Update | The 2024 scoring layer rebuilt and checked row by row |
| Convergence excess | #4 Regional Critical Road Safety List | The proposed selection method, run on the published corridor table |
| Accessibility | #3 Publicly accessible dashboard | The display tiers measured against Section 508, and a compliant successor |

`methodology.html` is the written walkthrough of how the Appendix B formula was
reproduced and how the one ambiguity on page 14 was closed. Read it for the
reasoning; read the dashboard for the result on all 190 rows.

### Charts

Every chart states its form for a reason and carries three ways to read it: an
axis, a hover and keyboard readout, and a table view. Magnitude across unordered
categories uses ranked bars in a single colour, so bar length is the only channel
carrying the value. Ordered conditions — lighting, road surface — use one hue
stepped light to dark. Unordered parts use distinct hues. Every palette was
checked against the lightness band, the chroma floor, the colour-vision-deficiency
floor and contrast before any chart was drawn; the Accessibility tab shows the
measurements.

Both are self-contained. Nothing is installed and nothing calls out to the
network. Open either file in any browser, or follow the link above.

## Reconciliation method

The length column is printed to two decimals, so a printed 2.34 stands for any
true length in [2.335, 2.345). A row counts as reproducing if some admissible
length in that interval yields the published score, once the score's own
two-decimal rounding is allowed for. A point comparison against the printed
midpoint fails rows that are in fact correct, so it is not used.

## Source

East-West Gateway Council of Governments, *Gateway to Safer Roadways: St. Louis
Regional Safety Action Plan*, 17 June 2024. Priority List: Regional Corridors pp.
65–70; Regional Intersections pp. 72–75; Regional Hot Spots pp. 77–78; Regional
Pedestrian Corridors pp. 80–82; Regional Interstate Corridors p. 84; Appendix B,
High-Injury Network Methodology, pp. 14 and 20.

## About

ChiResearch Technologies, LLC — a Maryland Certified Small Business,
minority-owned and Black-founded, registered and active in SAM.gov as a Small
Disadvantaged Business.

Released under the MIT License.
