"""Print the canonical two-slide HTML to PDF using installed Chrome/Chromium.

No Python packages beyond the standard library are needed. Alternatively open
docs/slides-3.html in a browser and use Print / Save PDF, with headers disabled.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', help='Path to a Chrome or Chromium executable')
    parser.add_argument('--output', type=Path, default=ROOT/'presentations/Team_14_Three_Minute_Presentation.pdf')
    args = parser.parse_args()
    candidates = [args.browser, shutil.which('google-chrome'), shutil.which('chromium'),
                  shutil.which('chromium-browser'),
                  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                  r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                  r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe']
    browser = next((str(p) for p in candidates if p and Path(p).is_file()), None)
    if browser is None:
        parser.error('Chrome/Chromium was not found. Supply --browser or print docs/slides-3.html manually.')
    source = ROOT/'docs/slides-3.html'
    if not source.is_file():
        parser.error('Run python src/build_slides.py first.')
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='beyond-beta-print-') as profile:
        result = subprocess.run([
            browser, '--headless', '--disable-gpu', '--disable-background-networking',
            '--no-first-run', '--no-default-browser-check', '--no-pdf-header-footer',
            '--user-data-dir='+profile, '--print-to-pdf='+str(output), source.as_uri(),
        ], capture_output=True, text=True, timeout=90)
        if result.returncode or not output.is_file():
            raise RuntimeError('Browser PDF export failed: '+result.stderr[-3000:])
    print(output)


if __name__ == '__main__':
    main()
