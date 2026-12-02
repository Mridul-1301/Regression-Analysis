# Industry returns and financial factor models

**Beyond Beta · Team 14** · Arya Desai, Mridul Iyer, and Ayush Mehrotra · Rutgers Graduate Regression Analysis (16:960:563)

Recording roles: Arya introduces the question, data, and adjusted R² results; Mridul covers the models, evaluation design, and conditional errors; Ayush covers stability, forecasting, AI assistance, limitations, and conclusions.

A reproducible solution to Regression Analysis Challenge 10. The project compares CAPM, published Fama–French three-factor and five-factor models, a controlled nested comparison, and a separately estimated lagged-factor forecast.

## Start here

- **Research blog:** open `docs/index.html` in a browser.
- **20-minute recorded presentation deck:** open `presentations/20-minute.html` (16 slides).
- **Recording rehearsal notes:** `presentations/speaker-notes-20.txt`.
- **3-minute live presentation:** one or two slides; preparation pending.
- **Superseded 5-minute draft:** `presentations/5-minute.html` and `presentations/speaker-notes-5.txt` remain for reference. They do not meet the updated three-minute limit.
- **Key results and source hashes:** `results/summary.json`.
- **AI assistance and review:** `AI_USAGE.md`.

The existing slide decks use arrow keys, Home/End, and N to toggle presenter notes. Browser printing produces a landscape slide handout. Everything works locally without a JavaScript CDN. The recorded presentation and the live talk are separate deliverables. The newer class announcement replaces the original five-minute live-talk allowance with three minutes total per team; the 20-minute recording requirement remains. The recording notes allocate 20 minutes, but actual spoken duration must be checked through rehearsal.

## Submission requirements and deadlines

These requirements come from the professor's final-project announcement and Yuchen's subsequent in-class presentation update.

| Deliverable | Deadline | Format and submission instructions |
| --- | --- | --- |
| Recorded project presentation | December 4, 2026 | 20-minute video covering the question, data, methods, AI assistance, validation, findings, and limitations. The supplied announcement does not specify the submission destination or cutoff time. |
| Live presentation slides | December 6, 2026, 11:59 p.m. ET | One or two slides. One teammate sends them to Yuchen through Canvas Inbox with **Team 14** in the subject line. |
| In-class presentation | December 8, 2026, at regular class time, after the two-hour exam | Three minutes total in Hill Center 116, Busch Campus. Team 14 speaks 13th. |
| Final research blog | December 11, 2026 | Submit a publicly accessible link to the GitHub-hosted research blog. The supplied announcement does not specify a cutoff time. |

For the live talk, allocate the first 30 seconds to the question and motivation, the next 60 seconds to the data and one important modeling choice, and the final 90 seconds to one result and what it means.

A ZIP containing the report, code, archived data, and results can accompany an early feedback request. It is supplementary and does not replace the required video, slide submission, or public blog link. A traditional PDF report is not the required final-report format.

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

Then open http://localhost:8000. Exact versions used for the delivered run are recorded in `results/summary.json` and `requirements-observed.txt`. The broad constraints in `requirements.txt` allow installation on other systems; exact floating-point results may differ slightly.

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
3. In the repository's **Settings → Pages**, choose **Deploy from a branch**, select **Arya**, and set the folder to **/docs**. If the project is later merged into `main`, update the deployment source to match the reviewed version.
4. Save and wait for deployment. The ordinary project URL is `https://mridul-1301.github.io/Regression-Analysis/`.
5. Open the deployed article, test the industry selector and presentation links, confirm it matches the reviewed version, and submit that verified URL.

For future updates from the local project directory:

```sh
git switch Arya
git add .
git commit -m "Update industry factor model study"
git push origin Arya
```

Publishing instructions follow the [official GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

The static site uses relative links and `.nojekyll`, so it can live under a repository subpath. GitHub account authentication and the actual repository choice remain with the group.

## Required human completion

- Review the analysis and confirm the team contribution statements in `AI_USAGE.md`.
- Publish and verify the draft blog, and request early TA feedback where possible.
- Rehearse, record, and submit the 20-minute video by December 4. Confirm the submission destination and cutoff time through the course channel.
- Prepare one or two slides for the three-minute live talk and rehearse with a timer.
- Have one teammate send the live-talk slides to Yuchen through Canvas Inbox by December 6 at 11:59 p.m. ET, with Team 14 in the subject.
- Deliver the three-minute talk on December 8; Team 14 speaks 13th.
- Complete the final blog review, verify public access, and submit the published link by December 11.
