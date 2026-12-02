# AI assistance record

## AI-assisted project development

Codex retrieved the assignment page and Kenneth French source files; proposed the fixed 2000–2025 sample with all ten industries; wrote and executed the parser, statistical analysis, tests, figures, blog, and presentation material; and interpreted the actual numerical outputs.

No simulated returns substitute for source observations. No literature discovery, human review, presentation recording, or GitHub deployment is claimed unless actually completed.

## A documented correction

The first implementation asserted that market and risk-free series in the FF3 and FF5 files matched. That assertion failed. Inspection found matching RF and HML series in the fixed sample but market differences as large as 0.06 percentage points and SMB differences as large as 3.51 points. The revised implementation keeps published FF3 inputs and adds an FF3_common comparison using the FF5 input columns. The latter isolates the incremental RMW/CMA contribution within a truly nested model.

## Verification performed

Six automated tests cover:

1. Fixed 312-month calendar, complete cases, and excess-return arithmetic.
2. Monthly industry panel parsing and date uniqueness.
3. Independent least-squares reconstruction of every full-sample FF5 coefficient.
4. Temporal ordering and independent reconstruction of the first conditional and lagged prediction for each industry.
5. SHA-256 integrity of archived source ZIPs.
6. Nested-model fit and recalculation of every evaluation RMSE.

These tests are implementation checks. They do not independently establish causality, an optimal model, or the truth of all narrative interpretations. The model choices are exploratory and were not externally preregistered.

## Review on December 1, 2026

Codex reviewed the analysis snapshot at commit `b3be1d4` on the `Arya` branch and performed the following checks:

- Reran the analysis, report generator, and slide generator in a temporary copy using the existing project environment. Every regenerated result, processed-data file, figure, report, and presentation file matched the committed version byte for byte. This was not a fresh dependency installation on another machine.
- Ran all six existing automated tests successfully on the original outputs and again on the regenerated outputs.
- Compared all processed industry returns and factor inputs against their corresponding archived source columns; they matched within numerical tolerance.
- Checked 30 local file links in the report, decks, and presentation launchers; all targets existed. The published copies of the result tables also matched the analysis outputs. These file checks do not establish that the public website has been deployed or that every browser interaction works.

Two findings remain pending correction or incorporation into the report as of this review:

1. **Influence sensitivity and calendar spacing.** The sensitivity fit removes influential months before applying ordinary time-series HAC covariance estimation. That implementation treats retained rows as consecutive, equally spaced periods despite the calendar gaps. Revise this covariance calculation or limit the trimmed-sample discussion to coefficient sensitivity and remove its significance claims. This issue concerns the trimmed sensitivity fit, not the main full-sample estimates.
2. **Bootstrap block-length sensitivity.** An additional exploratory check used 10,000 circular-block bootstrap replications, seed 2026, and block lengths of 6, 12, and 24 months for the FF5-versus-FF3 paired squared-error gains in nondurables and shops. With six-month blocks, the 95% intervals were approximately [-0.078, 1.677] and [-0.060, 1.238] pp², respectively; both included zero. Their intervals remained positive with 12- and 24-month blocks. Add this dependence on block length to the report rather than treating the positive intervals as robust across these choices. This exploratory check has not yet been incorporated into the reproducible analysis pipeline or committed result tables.

## Human review performed

During this review, Arya confirmed the personal checks described below and the statement that all three team members contributed to coding with AI assistance. The human-contribution account is based on that confirmation; the automated checks are documented separately above.

With step-by-step AI guidance, Arya Desai read the January 2000 consumer nondurables return (−4.72%) from the archived monthly value-weighted industry panel and the risk-free rate (0.41%) from the archived FF5 file. Arya subtracted the two and confirmed that −5.13 percentage points matched `excess_NoDur` in `data/processed/monthly.csv`. In the January 2015 timing walkthrough, Arya explained that January’s full-month market return was unknown until month-end, so using it explains a realized return rather than forecasting it at the start of January.

The team reports that Mridul Iyer recomputed Energy’s five-factor RMSE from the monthly errors in `results/predictions.csv`: 5.974 percentage points, matching `results/out_of_sample.csv` after rounding. Ayush Mehrotra checked the recorded training cutoffs: in all 1,320 industry-month rows, `train_end` was the month immediately preceding `month`. This checks the dates recorded in the table; the separate automated lag test checks the calculation.

## Suggested presentation disclosure

“All three members of Beyond Beta contributed to coding with Codex assistance. Codex also helped design the study, retrieve data, produce figures, and draft the text. Arya traced one excess return to the source files; Mridul recalculated Energy’s five-factor error; Ayush checked the training cutoff dates.”
