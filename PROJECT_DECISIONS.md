# Project decisions and final checks

Beyond Beta, Team 14 — Arya Desai, Ayush Mehrotra, Mridul Iyer.
Last reviewed: December 3, 2026.

## Research decisions

- Preserve the fixed January 2000–December 2025 sample, all ten value-weighted industries, archived September 2026 data vintage, and main estimates. The question concerns variation in each industry's returns over time.
- Compare CAPM, published FF3, and FF5. Keep FF3_common to hold the first three FF5 factors identical when evaluating the additional two factors.
- Distinguish later-month explanation using same-month factors from the separately fitted forecast using previous-month factors. The approximate 1.5% error reduction is explanatory; the lagged forecast loses to the expanding historical mean in every industry.
- Preserve HAC inference on consecutive monthly data. After influential-observation trimming, report coefficient changes only: selected calendar gaps and residual-based selection invalidate the original trimmed-sample inference.
- Retain the original 12-month, 2,000-repetition block bootstrap and the all-industry sensitivity checks using 6/12/24-month blocks and 10,000 repetitions. The two positive main intervals depend on block length.
- Following Yuchen's feedback, add classical GRS joint-alpha tests and mean absolute alpha for all four contemporaneous specifications. Both covariance matrices use divisor T. Report the strong distributional/stability assumptions and unadjusted model p-values; a larger p-value does not prove a model better. Methods and references are in the blog.
- Validate archived source hashes before analysis. Never silently refresh or overwrite the trusted manifest.

## Deliverables and documentation

- The research blog is the self-contained report, including the full AI disclosure, team-reported checks, methods, findings, limitations, references, and reproduction instructions. A separate AI_USAGE.md duplicates that content and has been removed.
- README.md owns navigation, reproduction, and submission instructions. This file preserves decisions and verification, as Arya requested. These are the only retained Markdown documents.
- Keep requirements.txt for installation. Exact observed numerical-library versions remain in results/summary.json; the duplicate requirements-observed.txt has been removed.
- Keep two generated rehearsal-note files because they are needed for presenting. Both files now contain full spoken scripts with elapsed-time ranges, following Arya’s latest request. The 20-minute talk teaches the model names and ideas before showing comparisons; separate preparation paragraphs are omitted. The same material is available with N in the HTML deck. Explain the models and statistical terms before interpreting results. The three-minute notes retain the question/data/result focus and 30/60/90-second allocation.
- Preserve the 16-slide, 20-minute recording deck and the exactly two-slide, three-minute live deck. HTML remains the layout source; the live PDF is a two-page submission export. Arya subsequently requested native PowerPoint files too, so both final decks now have reproducible PPTX exports. The obsolete five-minute deck is not needed.
- Keep results/ and docs/data/: the latter contains matching files used by the blog's download links. Keep source archives and tests for reproduction.
- Do not send messages to the TA or alter the existing TA ZIP. It is a preserved review snapshot and may differ from the finalized repository. The packaging command is available only for a later explicit request.
- Arya authorized the final cleanup, commit, and push to the existing Arya branch. Do not replace another branch or force-push remote history.

## Verification evidence

The December 3 TA-feedback revision passed 15 tests and reproduced all 49 generated files in a fresh copy with the installed numerical environment. Independent GRS checks used an OLS intercept-covariance calculation, the single-asset squared-t identity, and return-unit scaling. Browser checks covered all 18 slides, report controls, local links, loaded figures, navigation, and notes. Both live-PDF pages were rendered and inspected. All 22 outputs that predated GRS remained byte-identical.

The final documentation and speaking-note revision leaves all numerical outputs unchanged. Final checks passed: all 15 tests, byte-identical regeneration of all 49 generated files from a clean copy, browser navigation and rendering for both decks, exact 20-minute and three-minute target allocations, and an unchanged checksum for the existing ZIP. That earlier script was superseded by the presentation redesign below. Spoken-script timing is a rehearsal target, not a measured recording duration. A fresh dependency installation on another platform has not been verified.

Yuchen reported independently reproducing the earlier draft's main results from cleaned data. That external check and the automated checks support implementation accuracy; they do not establish causality or an optimal model.

Recording, Canvas submission, and public blog submission remain human actions. A push to Arya alone does not establish that GitHub Pages deploys that branch. Deadlines and deployment instructions are in README.md.

## Presentation redesign and speaker order

Arya requested bullet-led slides, explanatory diagrams, a smoother teaching sequence, and much shorter notes. The 16-slide talk now moves through question, data, CAPM, FF3, FF5, preparation, evaluation timing, measures, results, reliability, AI verification, and limits. Model and timing diagrams replace unexplained equations and dense prose; chart labels come from the numerical outputs. The two-slide live talk retains one question/design slide and one result slide, including the lagged-forecast caveat.

Speaker blocks are fixed: Mridul 1–5 (6:05), Arya 6–10 (7:10), Ayush 11–16 (6:45). The initial redesign used short cues. Arya’s subsequent request supersedes that choice with the full scripts described below. The speaker blocks and time allocations stay fixed.

Redesign verification passed: 15 tests, including the exact speaker order; all 49 generated files reproduced byte-for-byte in a clean copy. All 18 slides were rendered and visually reviewed, with automated checks for footer overlap, navigation, and notes. The refreshed PDF has exactly two pages, both visually inspected. Numerical outputs and the existing TA ZIP remain unchanged.

Installed and read [Anthropic’s official PPTX skill](https://github.com/anthropics/skills/tree/main/skills/pptx) using the skill installer. The reviewed repository had about 204,000 stars, versus about 30,800 for the dedicated Guizang HTML presentation repository; these are repository-wide counts, not individual-skill ratings. Applied its single-message, visual-layout, and rendered-QA guidance to the existing HTML/PDF workflow. Also consulted [Penn State’s message-and-visual-evidence guidance](https://writing.engr.psu.edu/assertion_evidence_EA.html), while honoring the requested bullets. The installed skill is not a dependency for reproducing this project. Chrome’s interactive control was unavailable; research used web/GitHub tools and artifact rendering used local headless Chrome.

## Final PowerPoints and full scripts

Arya explicitly requested final shareable `.pptx` files and full timestamped `.txt` speaker notes. This supersedes the earlier HTML/PDF-only and cue-only choices. Preserve both HTML versions and the two-page PDF for the existing workflow, and provide two audience-only PowerPoints without embedded speaker text. Full scripts are generated from `src/speaker_scripts.py`; reported numbers use the same result tables as the slides. The long script has about 2,330 words, and the live script about 315 words. Elapsed-time blocks allow pauses and handoffs; a timed rehearsal is still necessary.

The optional Node exporter uses the requested PPTX skill’s native-object workflow. HTML supplies layout and comparison-chart values; rolling-chart data come from `results/rolling.csv`. PowerPoint charts have editable worksheets with source notes. Rolling uncertainty uses light boundary lines in PowerPoint and shading in HTML, with identical estimates and interval limits. Local PowerPoint files are required by the request to commit deliverables to the repository. No external presentation service is a dependency. The scientific analysis and the existing TA ZIP remain unchanged.

Final checks passed: 17 tests, including contiguous script timestamps, speaker order, PowerPoint slide counts/titles, absent embedded scripts, and comparison-chart values. A clean copy reproduced all 49 Python-generated files exactly. Both PPTX packages passed structural validation and all 18 exported slides were rendered through LibreOffice and visually reviewed. All 3,036 rolling estimates and interval limits match the result table exactly. Browser navigation and full-script display passed for both HTML decks. The source data, numerical outputs, blog, and existing TA ZIP remain byte-identical. PowerPoint export used the installed pinned Node packages; a fresh installation on another platform was not tested.
