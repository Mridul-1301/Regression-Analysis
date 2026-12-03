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
- Keep two generated rehearsal-note files because they are needed for presenting. The 20-minute file separates a plain-language spoken script from preparation notes. The same material is available with N in the HTML deck. Explain the models and statistical terms before interpreting results. The three-minute notes retain the question/data/result focus and 30/60/90-second allocation.
- Preserve the 16-slide, 20-minute recording deck and the exactly two-slide, three-minute live deck. HTML remains the source; the live PDF is a two-page submission export. No PowerPoint tooling or obsolete five-minute deck is needed.
- Keep results/ and docs/data/: the latter contains matching files used by the blog's download links. Keep source archives and tests for reproduction.
- Do not send messages to the TA or alter the existing TA ZIP. It is a preserved review snapshot and may differ from the finalized repository. The packaging command is available only for a later explicit request.
- Arya authorized the final cleanup, commit, and push to the existing Arya branch. Do not replace another branch or force-push remote history.

## Verification evidence

The December 3 TA-feedback revision passed 15 tests and reproduced all 49 generated files in a fresh copy with the installed numerical environment. Independent GRS checks used an OLS intercept-covariance calculation, the single-asset squared-t identity, and return-unit scaling. Browser checks covered all 18 slides, report controls, local links, loaded figures, navigation, and notes. Both live-PDF pages were rendered and inspected. All 22 outputs that predated GRS remained byte-identical.

The final documentation and speaking-note revision leaves all numerical outputs unchanged. Final checks passed: all 15 tests, byte-identical regeneration of all 49 generated files from a clean copy, browser navigation and rendering for both decks, exact 20-minute and three-minute target allocations, and an unchanged checksum for the existing ZIP. The 20-minute spoken script contains 2,417 words, plus separate preparation notes. Spoken-script timing is a rehearsal target, not a measured recording duration. A fresh dependency installation on another platform has not been verified.

Yuchen reported independently reproducing the earlier draft's main results from cleaned data. That external check and the automated checks support implementation accuracy; they do not establish causality or an optimal model.

Recording, Canvas submission, and public blog submission remain human actions. A push to Arya alone does not establish that GitHub Pages deploys that branch. Deadlines and deployment instructions are in README.md.
