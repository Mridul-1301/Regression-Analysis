# Final project decisions

Team 14 — Arya Desai, Ayush Mehrotra, Mridul Iyer. Reviewed December 4, 2026.

## Research choices

- Keep the fixed January 2000–December 2025 sample: 312 months for each of ten value-weighted US industry portfolios, using archived September 2026 data. The main question concerns return variation over time.
- Compare CAPM, published FF3, and FF5. Retain FF3_common to hold the first three FF5 inputs fixed when testing the two additional factors.
- Distinguish same-month explanation from the separately fitted previous-month-factor forecast. The approximately 1.5% error reduction is explanatory; the lagged forecast loses to the expanding historical mean in all ten industries.
- Keep genuine extreme returns. HAC uncertainty uses consecutive monthly observations. After selected influential-month removal, report coefficient changes only.
- Retain the main 12-month, 2,000-repetition block bootstrap and 6/12/24-month sensitivity checks with 10,000 repetitions. The two positive main intervals depend on block length.
- Include the TA-suggested classical GRS joint-alpha test and mean absolute alpha. Both covariance matrices use divisor T. State its strong assumptions and unadjusted model p-values; non-rejection does not establish zero alpha or a model ranking.
- Verify source-file hashes before analysis. Keep the original source archives and manifest.

## Final files

- The blog is the report, including methods, results, limitations, references, AI disclosure, and team verification. Separate AI-use documents are unnecessary.
- README.md describes the project, findings, files, and reproduction. This file retains decisions, verification, and the submission handoff. These are the only project Markdown documents.
- Keep the 16-slide 20-minute PowerPoint, two-slide live PowerPoint, two-page live PDF, and two timestamped speaker scripts. Mridul presents slides 1–5, Arya 6–10, Ayush 11–16. Scripts target 6:05, 7:10, and 6:45 respectively; actual pacing needs rehearsal.
- PowerPoints contain audience content only. HTML decks are the canonical layout source and include the full scripts via N. Editable PowerPoint charts use the same result tables. Rolling uncertainty uses light boundary lines in PowerPoint and shading in HTML, with identical limits.
- Keep the analysis, generators, tests, Python requirements, optional PowerPoint-export dependencies, and result tables. docs/data contains the published download copies and must stay aligned with results.
- Remove the obsolete TA ZIP builder and redundant HTML redirect launchers. The canonical decks remain in docs. Arya explicitly authorized deletion of the old TA draft ZIP on December 4. No replacement ZIP is needed for the announced submission.
- Leave the movie untouched, outside Git. Retain .git and the local Python environment; remove disposable project caches and Finder metadata.

## Submission and publication

- The latest announcement supersedes email and Canvas Inbox instructions. One teammate uploads the recording to the video Drive folder by December 4, uploads Team14_Slides.pdf to the slides Drive folder by December 6 at 11:59 p.m. ET, and submits team 14 plus the public blog URL through the form by December 11. The destinations are listed below.
- Earlier email/Canvas submissions must be submitted again through the new destinations. No uploads or form submissions are performed by this cleanup.
- December 4 live check: the expected GitHub Pages URL returns 404. The repository is private and Pages is disabled. The connected account has push access but no admin access. Mridul or another repository admin must enable public Pages hosting from Arya /docs and verify the URL before submitting the blog.
- Commit and push final project changes to Arya without rewriting another branch or force-pushing.

### Upload handoff

One person submits for Team 14 through the [final project folder](https://drive.google.com/drive/folders/1ui3bZKUmmigMkZYTfpeQI4TQTmNKZzu2), signing in to Google:

- **Video:** upload the existing recording to the [video folder](https://drive.google.com/drive/folders/1x182BtF-1K-HdnJsKP65biusJaz9KjGf) by Friday, December 4, 2026. No cutoff time is stated. The current movie filename includes Team 14; the file is outside Git and unchanged.
- **Live slides:** upload [Team14_Slides.pdf](presentations/Team14_Slides.pdf) to the [slides folder](https://drive.google.com/drive/folders/1GBZ_-wSjmM2mNlKbPAA8tke2FPh63M9G) by Sunday, December 6, 2026, 11:59 p.m. ET. Keep the PowerPoint as the editable/presenting version.
- **Blog:** enter team number **14** and the verified public GitHub-hosted URL in the [blog form](https://docs.google.com/forms/d/e/1FAIpQLSfdcGx9r3T-qyzpSzU46Tac6fwFuIFcK9g_CGCfqqni3n8WvA/viewform) by Friday, December 11, 2026. No cutoff time is stated.

Speaker scripts, internal Markdown files, the project ZIP, code, and the 20-minute slide deck are not requested uploads. Materials previously emailed or sent through Canvas must be resubmitted through these destinations. Both upload filenames must include the team number. Changing a video extension does not convert its format.

The live talk is December 8 after the exam at regular class time in Hill Center 116, Busch Campus. Team 14 speaks 13th. The three-minute allocation is 30 seconds for the question, 60 for data and one modeling choice, and 90 for the result.

### Publish the blog

Mridul or another repository admin needs to enable GitHub Pages for the final `Arya` branch and `/docs` folder, using a repository/account configuration that supports public Pages. The current account cannot change these settings. Follow the [GitHub Pages configuration instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

The expected URL is [mridul-1301.github.io/Regression-Analysis](https://mridul-1301.github.io/Regression-Analysis/). It returned 404 on December 4. After deployment, verify the page without signing in, its industry selector, slides, and downloads. Only then submit the URL through the form. No upload, publication setting change, or form submission was performed during cleanup.

## Verification

The December 3 version passed 17 tests, reproduced all 49 then-generated files in a clean copy, and passed PowerPoint structural and rendered-layout checks. All 3,036 rolling estimates and interval limits matched the result table. Yuchen independently reproduced the earlier draft's main results. These checks support implementation accuracy, not causality or optimality. Fresh dependency installation on another platform has not been tested.

The final cleanup preserves the numerical analysis and presentation content. It changes submission filenames/instructions and removes unnecessary packaging/navigation files. The clean rebuild now covers 47 generated files because the two redirect launchers were removed.

December 4 final verification passed: all 17 tests; byte-identical rebuilding of all 47 remaining generated files; structural checks for both PowerPoints; visual inspection of both submission-PDF pages; and browser checks of the report and all 18 slides. Every retained research/data/presentation file matches its pre-cleanup contents, including renamed files. The recording’s size, modification time, and inode are unchanged. Only submission instructions, navigation/packaging cleanup, filenames, and generated-path references changed.
