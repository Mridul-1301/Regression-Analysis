# Industry returns and financial factor models

**Beyond Beta · Team 14** · Arya Desai, Ayush Mehrotra, and Mridul Iyer · Rutgers Graduate Regression Analysis (16:960:563)

A reproducible study for [Data Challenge 10](https://regression-data-challenges.haloru2026.chatgpt.site/#factors). We compare CAPM, published Fama–French three- and five-factor models, a controlled nested comparison, and a separate lagged-factor forecast for ten US industry portfolios over 2000–2025.

## Start here

Extract the complete ZIP before opening any files. The report and HTML slides open in a browser. The shareable PowerPoint files open in PowerPoint or another compatible presentation app. Python is needed to regenerate the analysis.

- **Research blog:** [docs/index.html](docs/index.html).
- **20-minute PowerPoint:** [Team_14_Twenty_Minute_Presentation.pptx](presentations/Team_14_Twenty_Minute_Presentation.pptx), 16 slides. [HTML version](presentations/20-minute.html).
- **Three-minute PowerPoint:** [Team_14_Three_Minute_Presentation.pptx](presentations/Team_14_Three_Minute_Presentation.pptx), exactly two slides. [HTML version](presentations/3-minute.html).
- **Canvas slide attachment:** [Team_14_Three_Minute_Presentation.pdf](presentations/Team_14_Three_Minute_Presentation.pdf), two pages exported from the live HTML deck.
- **Full timestamped speaker scripts:** [20-minute notes](presentations/speaker-notes-20.txt) and [three-minute notes](presentations/speaker-notes-3.txt).
- **AI disclosure and team verification:** [the blog’s AI integration section](docs/index.html#ai).
- **Decisions and verification:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md).

Both decks use short bullets, explanatory diagrams, and charts. The separate `.txt` files provide full spoken scripts, elapsed-time ranges, and speaker handoffs. CAPM, FF3, and FF5 are introduced before the comparisons. The three-minute script follows the required 30/60/90-second structure. Rehearse with a timer: the allocations are targets, and speaking pace determines the actual duration.

The PowerPoints contain audience-facing slides only, with editable text, diagrams, tables, and charts. They have no presenter cues or scripts embedded. The HTML versions work offline, use arrow keys for navigation, and show the matching full script with N. Both formats derive from the same slide content and numerical outputs. The live PDF is a two-page export of the HTML version.

## Central findings

The fixed sample has 312 monthly observations per industry:

- Mean adjusted R² is 0.585 for CAPM, 0.642 for FF3, and 0.665 for FF5.
- In expanding-window conditional evaluation over 2015–2025, mean industry RMSE falls from 3.460 pp under FF3 to 3.406 pp under FF5, approximately 1.5%. Industry gains vary and most paired bootstrap intervals include zero. The positive intervals for nondurables and shops depend on block length.
- The January 2013 interaction test rejects joint coefficient stability in eight industries after multiple-testing adjustment.
- No individual FF5 alpha passes the 5% Benjamini–Hochberg threshold.
- The supplementary classical GRS joint-alpha test gives p = 0.0893 (CAPM), 0.0485 (FF3), and 0.0738 (FF5). Mean absolute alpha falls from 0.196 to 0.176 to 0.167 pp/month. The borderline FF3 rejection is unadjusted across models and relies on stronger assumptions than HAC inference; it does not establish a model ranking. Full results, including FF3_common, are in `results/grs.csv`.
- The separate lagged-factor model loses to the expanding historical mean in all ten industries.

The contemporaneous models explain realized returns using the target month's factors. Their errors are not evidence of forecasts available before that month begins. All experiments use the archived September 2026 data vintage and do not constitute a point-in-time investment backtest. Influential-observation trimming is a coefficient sensitivity check only; trimmed-sample p-values are deliberately absent.

## Reproduce

Use Python 3.11 or later. The delivered numerical run used Python 3.14.7; exact library versions are recorded in `results/summary.json`. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyze.py
python src/build_report.py
python src/build_slides.py
python -m unittest discover -s tests -v
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. The broad dependency constraints support installation across systems; numerical rounding and font rendering may vary across versions. The observed versions are recorded once in `results/summary.json`; `requirements.txt` contains portable installation constraints.

The analysis validates the original ZIPs against `data/raw/manifest.json` before writing results. It never downloads replacements. It regenerates the cleaned data, result tables, and six figures. The report generator copies the result tables into `docs/data` for blog downloads. The slide generator rebuilds both HTML decks and both note files. The study period and interpretive prose are intentionally fixed; changing the research design requires reviewing that prose as well as regenerating the outputs.

To regenerate the Canvas PDF using installed Chrome or Chromium:

```sh
python src/export_slides_pdf.py
```

If browser discovery fails, pass `--browser /path/to/chrome`. Alternatively open `docs/slides-3.html`, select Print / Save PDF, use the page size supplied by the document, enable background graphics, and disable browser headers/footers. Check that the export has exactly two pages. Browser/PDF metadata can vary between runs even when page content is identical.

To rebuild both native PowerPoints after regenerating the HTML, install Node.js 20 or later and Chrome/Chromium, then run:

```sh
npm install
npm run slides:pptx
```

These optional JavaScript dependencies are used only for PowerPoint export. The analysis, blog, HTML slides, and scripts retain their Python workflow. If Chrome is not found, set the `CHROME_PATH` environment variable to its executable. The exporter measures the canonical HTML layout and writes native PowerPoint objects. Comparison charts use the full-precision values embedded by the Python generator; rolling charts use `results/rolling.csv`. PowerPoint shows the rolling uncertainty limits as two light lines, while HTML uses shading between the same limits. Each chart includes editable data and a source reference in its embedded workbook. ZIP timestamps and Office metadata can vary between exports, so compare slide content and chart data rather than binary checksums.

To serve the blog locally, run `python -m http.server 8000 --directory docs` and open [localhost:8000](http://localhost:8000). Direct file opening also works.

The existing TA ZIP is a preserved review snapshot and is not updated by the normal reproduction commands. Only when a new package is wanted, regenerate and check the deliverables, then run:

```sh
python src/package_review.py
```

This creates `Beyond_Beta_Team14_TA_Draft.zip` in the parent directory from the current files, including reviewed uncommitted edits. The ZIP has a short reviewer README and `requirements.txt`, plus the report, decks, PDF, data, analysis code, results, and tests. It omits internal Markdown documents, separate rehearsal notes, the assignment-page snapshot, the packaging script, environments, Git files, and caches. AI disclosure remains in the report, full scripts remain accessible in the HTML versions, and exact library versions remain in `results/summary.json`. The packager verifies every included source file and the generated reviewer README.

## Project files

| Path | Purpose |
| --- | --- |
| `data/raw/` | Original data ZIPs, source manifest, assignment-page snapshot |
| `data/processed/` | Aligned monthly data in percentage points |
| `src/analyze.py` | Parsing, regressions, uncertainty, evaluation, sensitivity checks, figures |
| `src/build_report.py` | Research-blog generation and published result copies |
| `src/build_slides.py`, `src/live_slides.py`, `src/slide_design.py` | Recording and live decks, shared diagrams/layout, and script generation |
| `src/speaker_scripts.py` | Full spoken scripts with timed sections and result-driven numbers |
| `src/export_powerpoint.cjs`, `package.json` | Optional native PowerPoint export and pinned JavaScript dependencies |
| `src/export_slides_pdf.py` | Browser export of the live HTML deck |
| `src/package_review.py` | Clean TA-review ZIP creation |
| `results/` | Estimates, predictions, diagnostics, sensitivity results, environment summary |
| `docs/` | Self-contained GitHub Pages site, slides, assets, and downloadable tables |
| `presentations/` | Shareable PowerPoints, HTML launchers, timestamped scripts, and two-page PDF |
| `tests/` | Independent numerical, provenance, timing, and generated-file checks |

## Submission requirements

The professor's announcement requires a 20-minute recording and a GitHub-hosted research blog. Yuchen's later announcement changes the separate in-class talk from five minutes to three minutes.

| Deliverable | Deadline | Instructions |
| --- | --- | --- |
| Recorded presentation | December 4, 2026 | 20-minute video explaining the question, data, methods, AI use, validation, findings, and limitations. Confirm the submission destination and cutoff time through the course channel. |
| Live-talk slides | December 6, 2026, 11:59 p.m. ET | One teammate sends the two-page slide PDF to Yuchen through Canvas Inbox, with **Team 14** in the subject. |
| Live presentation | December 8, 2026 | Three minutes total, after the two-hour exam at regular class time in Hill Center 116, Busch Campus. Team 14 speaks 13th. |
| Final research blog | December 11, 2026 | Submit a publicly accessible GitHub-hosted blog link. The supplied announcement does not specify a cutoff time. |

For the live talk, allocate 30 seconds to the question and motivation, 60 seconds to the data and one modeling choice, and 90 seconds to one result. Rehearse with a timer, including any speaker handoffs. The notes provide target allocations, not guaranteed spoken durations.

Recording roles: **Mridul covers slides 1–5 (6:05), Arya covers slides 6–10 (7:10), and Ayush covers slides 11–16 (6:45).** The notes include one handoff between each speaker’s block. Confirm contributions and rehearse the substantive explanations before recording. Where possible, request early TA feedback on the blog. A ZIP is a supplementary feedback package, not a substitute for the recording, slides, or public blog link.

## Publish the blog

Repository: [Mridul-1301/Regression-Analysis, Arya branch](https://github.com/Mridul-1301/Regression-Analysis/tree/Arya).

1. Commit and push the reviewed version to `Arya`.
2. In repository **Settings → Pages**, select **Deploy from a branch**, branch **Arya**, folder **/docs**. If the reviewed project is later merged into `main`, align the deployment branch with that version.
3. After deployment, verify the [expected blog URL](https://mridul-1301.github.io/Regression-Analysis/), the industry selector, both presentation links, and result downloads.
4. Submit the verified public blog link. Local generation does not establish that deployment or submission has occurred.

Publishing follows the [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). Preserve the Kenneth French acknowledgments; no blanket license is asserted over the source data.
