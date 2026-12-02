# Industry returns and financial factor models

**Beyond Beta** · Arya Desai, Mridul Iyer, and Ayush Mehrotra · Rutgers Graduate Regression Analysis (16:960:563)

Recording roles: Arya introduces the question, data, and adjusted R² results; Mridul covers the models, evaluation design, and conditional errors; Ayush covers stability, forecasting, AI assistance, limitations, and conclusions.

A reproducible solution to Regression Analysis Challenge 10. The project compares CAPM, published Fama–French three-factor and five-factor models, a controlled nested comparison, and a separately estimated lagged-factor forecast.

## Start here

- **Research blog:** open `docs/index.html` in a browser.
- **20-minute presentation:** open `presentations/20-minute.html` (16 slides).
- **5-minute presentation:** open `presentations/5-minute.html` (6 slides).
- **Rehearsal notes:** `presentations/speaker-notes-20.txt` and `presentations/speaker-notes-5.txt`.
- **Key results and source hashes:** `results/summary.json`.
- **AI assistance and review:** `AI_USAGE.md`.

The slide decks use arrow keys, Home/End, and N to toggle presenter notes. Browser printing produces a landscape slide handout. Everything works locally without a JavaScript CDN. The two presentation versions address the assignment's conflicting duration statements. The notes have timed allocations totaling exactly 20 and 5 minutes; actual recording duration depends on rehearsal.

## Central findings

With 312 monthly observations per industry (January 2000–December 2025):

- Average adjusted R² is 0.585 (CAPM), 0.642 (FF3), and 0.665 (FF5).
- In expanding-window conditional evaluation over 2015–2025, the mean industry RMSE falls from 3.460 pp under FF3 to 3.406 pp under FF5. Industry gains vary and most paired bootstrap intervals include zero.
- The midpoint interaction test rejects coefficient stability in eight industries after multiple-testing adjustment.
- No individual FF5 alpha passes the 5% Benjamini–Hochberg threshold.
- A separately fitted model using previous-month factors loses to the expanding historical mean in all ten industries.

**Interpretation:** estimates using the target month's factors explain realized returns. They are not forecasts available before the month begins. All experiments use the archived September 2026 data vintage and therefore do not constitute a point-in-time investment backtest.

## Reproduce

Python 3.11+ is recommended. From this project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyze.py
python src/build_report.py
python src/build_slides.py
python -m unittest discover -s tests -v
python -m http.server 8000 --directory docs
```

Then open http://localhost:8000. On the original machine, the existing parent `../venv/bin/python` already contains the numerical packages. Exact versions used for the delivered run are recorded in `results/summary.json` and `requirements-observed.txt`. The broad constraints in `requirements.txt` allow installation on other systems; exact floating-point results may differ slightly.

The analysis reads archived ZIP files, never automatically downloads replacements, and regenerates results and figures. The report and slides read/cite the computed result snapshot. Some explanatory prose contains rounded numerical findings for this fixed study; if you change the sample or models, review and update that prose and the slides. The automated checks cover calculations, not every sentence in the report.

## Files

```text
data/raw/            Original ZIP snapshots, manifest, assignment-page snapshot
data/processed/      Joined monthly data, returns in percentage points
src/analyze.py       Parsing, OLS/HAC, rolling fits, temporal evaluation, bootstrap, figures
src/build_report.py  Research blog generator and industry explorer
src/build_slides.py  Local slide decks and timed speaker notes
results/             Complete machine-readable estimates, predictions, diagnostics
docs/                Self-contained GitHub Pages site and published result tables
presentations/       Deck launchers, timed notes, recording checklist
tests/               Independent numerical and alignment checks
```

## Publish the research blog on GitHub Pages

Project repository: [Mridul-1301/Regression-Analysis](https://github.com/Mridul-1301/Regression-Analysis). The project files are versioned here; GitHub Pages deployment is a separate step.

1. Review the analysis and AI disclosure. Confirm the Pages source branch contains the version being shared with the TA.
2. Use this repository for the project. Preserve the data-source acknowledgments. The source data remain subject to the provider's terms; no blanket license is asserted over them.
3. In the repository's **Settings → Pages**, choose **Deploy from a branch**, select your main branch, and set the folder to **/docs**.
4. Save and wait for deployment. The ordinary project URL is `https://mridul-1301.github.io/Regression-Analysis/`.
5. Open the deployed article, test the industry selector and both slide links, and submit that verified URL.

For future updates from the local project directory:

```sh
git add .
git commit -m "Update industry factor model study"
git push origin main
```

Publishing instructions follow the [official GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

The static site uses relative links and `.nojekyll`, so it can live under a repository subpath. GitHub account authentication and the actual repository choice remain with the group.

## Required human completion

Verify the public blog and request TA feedback before recording the 20-minute presentation and rehearsing the 5-minute live delivery.
