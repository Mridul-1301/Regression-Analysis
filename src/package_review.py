"""Create the clean TA-review ZIP from current files, including uncommitted edits.

Run after regeneration, PDF export, and tests. Uses an explicit project-file
allowlist so environments, Git internals, and previous ZIPs cannot enter it.
"""
import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = ['requirements.txt', 'package.json']
DIRECTORIES = ['src', 'tests', 'data', 'results', 'docs', 'presentations']
EXCLUDED = {
    'src/package_review.py',
    'data/raw/challenge.html',
    'presentations/speaker-notes-20.txt',
    'presentations/speaker-notes-3.txt',
}
REVIEW_README = '''# Beyond Beta — Team 14

Arya Desai, Ayush Mehrotra, and Mridul Iyer

TA-review draft for Data Challenge 10: industry returns and financial factor models.
Extract the complete ZIP before opening files. The report and slides work offline.

- [Research report](docs/index.html): methods, results, limitations, references, and AI-use disclosure.
- [20-minute PowerPoint](presentations/Team_14_Twenty_Minute_Presentation.pptx).
- [Three-minute PowerPoint](presentations/Team_14_Three_Minute_Presentation.pptx).
- [Two-page live presentation PDF](presentations/Team_14_Three_Minute_Presentation.pdf).
- [Three-minute HTML deck](presentations/3-minute.html).
- [20-minute recording deck](presentations/20-minute.html).

PowerPoints contain audience slides only. HTML decks include full speaker scripts (press N) and arrow-key navigation.
The recording deck is not a video recording.

## Reproduce the analysis

Use Python 3.11 or later. From the extracted project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyze.py
python src/build_report.py
python src/build_slides.py
python -m unittest discover -s tests -v
```

On Windows, activate with `.venv\\Scripts\\activate` instead.
Run the slide generator before the tests: it also recreates the separate rehearsal notes.
Exact observed versions are recorded in `results/summary.json`; numerical rounding
and font rendering may vary across environments.

`data/raw/` contains the original data archives and their checksum manifest;
`data/processed/` contains the aligned monthly panel. `src/` rebuilds the analysis,
report, figures, and presentations. `results/` contains the numerical outputs;
`docs/data/` contains matching copies used by the report's download links.
`tests/` contains numerical and artifact verification checks.

To regenerate the PowerPoints, install Node.js 20 or later and Chrome/Chromium,
then run `npm install` and `npm run slides:pptx`. Set CHROME_PATH if needed.
This optional export uses the same HTML content and result tables.

To regenerate the PDF with installed Chrome or Chromium, run
`python src/export_slides_pdf.py`. Alternatively use Print / Save PDF in the live
deck, enable backgrounds, disable browser headers/footers, and verify two pages.

AI assistance and the team's verification are disclosed in the report's
[AI integration section](docs/index.html#ai).
'''


def submission_files():
    files = [ROOT/name for name in ROOT_FILES]
    for name in DIRECTORIES:
        files.extend(p for p in (ROOT/name).rglob('*')
                     if p.is_file() and not p.is_symlink()
                     and p.relative_to(ROOT).as_posix() not in EXCLUDED
                     and '__pycache__' not in p.parts and 'node_modules' not in p.parts and p.suffix != '.pyc'
                     and p.name != '.DS_Store')
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT.parent/'Beyond_Beta_Team14_TA_Draft.zip')
    args = parser.parse_args()
    files = submission_files()
    required = ['docs/index.html', 'docs/slides-20.html', 'docs/slides-3.html',
                'presentations/Team_14_Three_Minute_Presentation.pdf']
    for name in required:
        if ROOT/name not in files:
            parser.error('Missing required deliverable: '+name)
    output = args.output.resolve()
    if output.is_relative_to(ROOT):
        parser.error('Write the ZIP outside the repository to avoid packaging it later.')
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('Beyond_Beta_Team14/README.md', REVIEW_README)
        for source in files:
            archive.write(source, 'Beyond_Beta_Team14/'+source.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        assert archive.read('Beyond_Beta_Team14/README.md') == REVIEW_README.encode('utf-8')
        for source in files:
            assert archive.read('Beyond_Beta_Team14/'+source.relative_to(ROOT).as_posix()) == source.read_bytes()
    print(f'{output}\n{len(files)+1} files, {output.stat().st_size:,} bytes; all archived bytes verified.')


if __name__ == '__main__':
    main()
