"""Check the relationships between generated outputs and submission entry points."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.slides = [], set(), 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        for key in ['src', 'href']:
            if key in a:
                self.links.append(a[key])
        if tag == 'meta' and a.get('http-equiv', '').lower() == 'refresh':
            self.links.append(a['content'].split('url=', 1)[1])
        if tag == 'section' and 'slide' in a.get('class', '').split():
            self.slides += 1


class ArtifactChecks(unittest.TestCase):
    def test_local_links_and_fragments(self):
        for path in [*(ROOT/'docs').glob('*.html'), *(ROOT/'presentations').glob('*.html')]:
            page = Page(); page.feed(path.read_text())
            for link in page.links:
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                target = path.parent/unquote(url.path) if url.path else path
                self.assertTrue(target.is_file(), f'{path.name}: {link}')
                if url.fragment and target.suffix == '.html':
                    linked = Page(); linked.feed(target.read_text())
                    self.assertIn(url.fragment, linked.ids, f'{path.name}: {link}')

    def test_published_data_matches_results(self):
        for source in (ROOT/'results').iterdir():
            if source.is_file():
                self.assertEqual(source.read_bytes(), (ROOT/'docs/data'/source.name).read_bytes(), source.name)
        self.assertEqual((ROOT/'data/processed/monthly.csv').read_bytes(), (ROOT/'docs/data/monthly.csv').read_bytes())

    def test_presentation_counts_and_timing(self):
        for minutes, count in [(20,16), (3,2)]:
            page = Page(); page.feed((ROOT/f'docs/slides-{minutes}.html').read_text())
            self.assertEqual(page.slides, count)
            notes = (ROOT/f'presentations/speaker-notes-{minutes}.txt').read_text()
            durations = [int(n) for n in re.findall(r'\((\d+) seconds\)', notes)]
            self.assertEqual(len(durations), count)
            self.assertEqual(sum(durations), minutes*60)
            if minutes == 20:
                presenters = re.findall(r'^PRESENTER: (.+)$', notes, re.MULTILINE)
                self.assertEqual(presenters, ['Mridul']*5 + ['Arya']*5 + ['Ayush']*6)
        self.assertFalse((ROOT/'docs/slides-5.html').exists())
        self.assertFalse((ROOT/'presentations/5-minute.html').exists())

    def test_headline_results_match_generated_text(self):
        summary = json.loads((ROOT/'results/summary.json').read_text())
        article = (ROOT/'docs/index.html').read_text()
        live = (ROOT/'docs/slides-3.html').read_text()
        for model in ['CAPM','FF3','FF5']:
            value = f'{summary["mean_industry_rmse"][model]:.3f}'
            self.assertIn(value, article)
            self.assertIn(value, live)
        import csv
        with (ROOT/'results/grs.csv').open() as source:
            for row in csv.DictReader(source):
                self.assertIn(f'{float(row["p"]):.4f}', article)
                self.assertIn(f'{float(row["mean_abs_alpha_pp"]):.3f}', article)
        self.assertIn('lagged FF5 loses to the historical mean in all 10 industries', live)
        self.assertNotIn('we do not conduct a joint GRS', article)
        for name in ['docs/index.html','docs/slides-20.html','docs/slides-3.html','presentations/speaker-notes-20.txt','presentations/speaker-notes-3.txt']:
            contents = (ROOT/name).read_text()
            self.assertNotIn('slides-5.html', contents)
            self.assertNotIn('becomes nominally nonsignificant', contents)
            self.assertNotIn('p rises to 0.052', contents)


if __name__ == '__main__':
    unittest.main()
