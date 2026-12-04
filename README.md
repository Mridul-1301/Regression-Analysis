# Beyond Beta: industry returns and financial factor models

**Team 14:** Arya Desai, Ayush Mehrotra, and Mridul Iyer

Rutgers Graduate Regression Analysis (16:960:563)

A reproducible study for [Data Challenge 10](https://regression-data-challenges.haloru2026.chatgpt.site/#factors). We ask how much additional financial factors explain changes in industry returns over time, whether those relationships stay stable, and whether previous-month factors improve forecasts.

## Study and findings

We use 312 monthly observations for each of ten value-weighted US industry portfolios, January 2000–December 2025, from the archived September 2026 Kenneth French data. The outcome is the industry return minus the risk-free return.

- **CAPM** uses the market excess return. **Fama–French three-factor (FF3)** adds size and value. **Fama–French five-factor (FF5)** adds profitability and investment. A controlled FF3_common comparison holds the first three FF5 inputs fixed.
- Mean adjusted R² rises from **0.585** under CAPM to **0.642** under FF3 and **0.665** under FF5.
- Over the 2015–2025 expanding-window evaluation, mean industry RMSE falls from **3.460** to **3.406 percentage points** between FF3 and FF5, about **1.5%**. Industry gains vary; most paired bootstrap intervals include zero, and the two positive main intervals depend on block length.
- The January 2013 interaction test rejects joint coefficient stability in eight industries after multiple-testing adjustment. No individual FF5 alpha passes the 5% Benjamini–Hochberg threshold.
- Supplementary classical GRS joint-alpha p-values are **0.0893**, **0.0485**, and **0.0738** for CAPM, FF3, and FF5. Mean absolute alpha falls from **0.196** to **0.176** to **0.167 pp/month**. These model p-values are unadjusted and rely on strong assumptions; they do not establish a model ranking.
- The separate lagged-factor forecast loses to the expanding historical mean in **all ten industries**.

The same-month models explain realized returns using the target month's factors. Their improvement is not evidence of a forecast available before that month begins. Revised historical data also do not constitute a point-in-time investment backtest. Influential-observation trimming is a coefficient sensitivity check only.

## Read and present

- **Research blog:** [docs/index.html](docs/index.html), the complete report with methods, evidence, limitations, references, and AI disclosure.
- **20-minute presentation:** [PowerPoint](presentations/Team14_20Minute_Presentation.pptx) · [HTML](docs/slides-20.html).
- **Three-minute presentation:** [two-page PDF](presentations/Team14_Slides.pdf) · [PowerPoint](presentations/Team14_Slides.pptx) · [HTML](docs/slides-3.html).
- **Internal speaker scripts:** [20-minute script](presentations/speaker-notes-20.txt) · [three-minute script](presentations/speaker-notes-3.txt).
- **Project decisions and verification:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md).

PowerPoints contain audience-facing slides only, with editable text, diagrams, tables, and charts. HTML decks work offline, support arrow-key navigation, and show the matching full speaker script with N. The long deck assigns slides 1–5 to Mridul, 6–10 to Arya, and 11–16 to Ayush. Script timings are rehearsal targets.

## Reproduce the analysis and report

Use Python 3.11 or later. The delivered run used Python 3.14.7; exact numerical-library versions are recorded in [results/summary.json](results/summary.json).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyze.py
python src/build_report.py
python src/build_slides.py
python -m unittest discover -s tests -v
```

On Windows, activate with `.venv\Scripts\activate`. Library versions and fonts may affect rounding or rendering across environments.

The analysis verifies archived source hashes before rebuilding the cleaned data, result tables, and six figures. It never downloads replacement inputs. The report generator copies the results into `docs/data` for its download links. The slide generator rebuilds both HTML decks and both scripts. Changing the research design requires reviewing the fixed study-period text and interpretations as well as regenerating outputs.

To export the two-page PDF with installed Chrome or Chromium:

```sh
python src/export_slides_pdf.py
```

If needed, pass `--browser /path/to/chrome`. Alternatively print `docs/slides-3.html` to PDF with background graphics enabled and browser headers/footers disabled. Verify that the output has two pages.

To rebuild the editable PowerPoints after generating the HTML, use Node.js 20 or later and Chrome/Chromium:

```sh
npm install
npm run slides:pptx
```

Set `CHROME_PATH` if the exporter cannot find the browser. These optional JavaScript packages are only for PowerPoint export. The exporter measures the HTML layout and uses the same full-precision result values. Rolling uncertainty appears as boundary lines in PowerPoint and shading in HTML, using identical limits. Chart workbooks include editable data and source references. Office/PDF metadata can vary between exports even when content is unchanged.

To view the report locally, open `docs/index.html` directly or run `python -m http.server 8000 --directory docs` and visit [localhost:8000](http://localhost:8000).

## Repository structure

| Path | Purpose |
| --- | --- |
| `data/raw/` | Original data archives, checksum manifest, assignment reference |
| `data/processed/` | Aligned monthly data in percentage points |
| `src/analyze.py` | Parsing, regressions, evaluation, uncertainty, sensitivity checks, figures |
| `src/build_report.py` | Research-blog generation and published result copies |
| `src/build_slides.py`, `src/live_slides.py`, `src/slide_design.py` | HTML slide content and layout |
| `src/speaker_scripts.py` | Full timed speaker scripts with result-driven values |
| `src/export_slides_pdf.py`, `src/export_powerpoint.cjs` | PDF and native PowerPoint exports |
| `results/` | Estimates, predictions, diagnostics, sensitivity results, environment summary |
| `docs/` | Self-contained research blog, HTML decks, assets, downloadable result tables |
| `presentations/` | Final presentation files and internal speaker scripts |
| `tests/` | Independent numerical, provenance, timing, link, and presentation checks |
| `requirements.txt`, `package.json` | Python dependencies and optional PowerPoint-export dependencies |

## Sources and AI assistance

Data and factor definitions come from the Kenneth French Data Library. The blog includes the research references, Codex assistance disclosure, and team verification. Preserve the source acknowledgments; no blanket license is asserted over the underlying data.
