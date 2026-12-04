"""Check the relationships between generated outputs and submission entry points."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from build_slides import slides as recording_slides
from live_slides import get_live_slides
from slide_design import render
import xml.etree.ElementTree as ET
from zipfile import ZipFile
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
            page = Page(); page.feed(render(recording_slides if minutes==20 else get_live_slides(),minutes,write_notes=False))
            self.assertEqual(page.slides, count)
            notes = (ROOT/f'notes/speaker-notes-{minutes}.txt').read_text()
            durations = [int(n) for n in re.findall(r'\((\d+) seconds\)', notes)]
            self.assertEqual(len(durations), count)
            self.assertEqual(sum(durations), minutes*60)
            if minutes == 20:
                presenters = re.findall(r'^PRESENTER: (.+)$', notes, re.MULTILINE)
                self.assertEqual(presenters, ['Mridul']*5 + ['Arya']*5 + ['Ayush']*6)
        self.assertEqual(sorted(p.name for p in (ROOT/'presentations').iterdir()), ['Team14_20Minute_Presentation.pptx','Team14_Slides.pptx'])
        self.assertEqual(sorted(p.name for p in (ROOT/'docs').glob('*.html')), ['index.html'])
        self.assertFalse((ROOT/'docs/slides-5.html').exists())
        self.assertFalse((ROOT/'presentations/5-minute.html').exists())

    def test_headline_results_match_generated_text(self):
        summary = json.loads((ROOT/'results/summary.json').read_text())
        article = (ROOT/'docs/index.html').read_text()
        live = render(get_live_slides(),3,write_notes=False)
        script = (ROOT/'notes/speaker-notes-3.txt').read_text()
        for model in ['CAPM','FF3','FF5']:
            value = f'{summary["mean_industry_rmse"][model]:.3f}'
            self.assertIn(value, article)
            self.assertIn(value, live)
            self.assertIn(value, script)
        for model in ['mean','Lagged_FF5']:
            value = f'{summary["mean_industry_rmse"][model]:.3f}'
            self.assertIn(value, live)
            self.assertIn(value, script)
        import csv
        with (ROOT/'results/grs.csv').open() as source:
            for row in csv.DictReader(source):
                self.assertIn(f'{float(row["p"]):.4f}', article)
                self.assertIn(f'{float(row["mean_abs_alpha_pp"]):.3f}', article)
        self.assertIn('Lagged FF5 loses to the historical mean in all 10 industries', live)
        self.assertNotIn('we do not conduct a joint GRS', article)
        for name in ['docs/index.html','notes/speaker-notes-20.txt','notes/speaker-notes-3.txt']:
            contents = (ROOT/name).read_text()
            self.assertNotIn('slides-5.html', contents)
            self.assertNotIn('becomes nominally nonsignificant', contents)
            self.assertNotIn('p rises to 0.052', contents)

    def test_full_scripts_have_contiguous_timestamps(self):
        for minutes, count in [(20, 16), (3, 2)]:
            text = (ROOT/f'notes/speaker-notes-{minutes}.txt').read_text()
            sections = re.split(r'^SLIDE \d+: ', text, flags=re.MULTILINE)[1:]
            self.assertEqual(len(sections), count)
            cursor = 0
            for section in sections:
                duration = int(re.search(r'\((\d+) seconds\)', section)[1])
                start = cursor
                chunks = re.findall(r'\[(\d\d):(\d\d)–(\d\d):(\d\d)\]\n(.+?)(?=\n\n\[|\Z)', section, re.S)
                self.assertTrue(chunks)
                for a,b,c,d,spoken in chunks:
                    self.assertEqual(int(a)*60+int(b), cursor)
                    end = int(c)*60+int(d)
                    self.assertGreater(end, cursor)
                    words = len(spoken.split())
                    self.assertGreater(words, (end-cursor)*1.3)
                    self.assertLess(words, (end-cursor)*2.5)
                    cursor = end
                self.assertEqual(cursor-start, duration)
            self.assertEqual(cursor, minutes*60)
            self.assertNotIn('NEXT:', text)
            self.assertNotIn('Short cues', text)

    def test_powerpoint_content_and_editable_charts(self):
        ns = {'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
              'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
              'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
        summary = json.loads((ROOT/'results/summary.json').read_text())
        for minutes, label, count, chart_count in [(20,'Twenty',16,7),(3,'Three',2,1)]:
            path = ROOT/'presentations'/('Team14_20Minute_Presentation.pptx' if minutes==20 else 'Team14_Slides.pptx')
            with ZipFile(path) as archive:
                names = archive.namelist()
                slides = sorted([n for n in names if re.fullmatch(r'ppt/slides/slide\d+.xml',n)],
                                key=lambda n:int(re.search(r'slide(\d+)',n)[1]))
                self.assertEqual(len(slides), count)
                notes = (ROOT/f'notes/speaker-notes-{minutes}.txt').read_text()
                titles = re.findall(r'^SLIDE \d+: (.+)$', notes, re.MULTILINE)
                for name, title in zip(slides, titles):
                    texts = [e.text or '' for e in ET.fromstring(archive.read(name)).findall('.//a:t',ns)]
                    self.assertIn(title, texts)
                    if minutes==3:
                        for member in ['Arya Desai','Ayush Mehrotra','Mridul Iyer']:
                            self.assertIn(member, ' '.join(texts))
                    self.assertFalse(any('Speaker script' in s or 'NEXT:' in s for s in texts))
                for name in names:
                    if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml',name):
                        root = ET.fromstring(archive.read(name))
                        for shape in root.findall('.//p:sp',ns):
                            ph = shape.find('.//p:ph',ns)
                            if ph is not None and ph.get('type')=='body':
                                self.assertFalse(any(e.text for e in shape.findall('.//a:t',ns)))
                charts = [ET.fromstring(archive.read(n)) for n in names if re.fullmatch(r'ppt/charts/chart\d+.xml',n)]
                self.assertEqual(len(charts), chart_count)
                bars = [r for r in charts if r.find('.//c:barChart',ns) is not None]
                actual = [[float(e.text) for e in r.findall('.//c:ser/c:val/c:numRef/c:numCache/c:pt/c:v',ns)] for r in bars]
                expected = [[summary['mean_industry_rmse'][m] for m in ['CAPM','FF3','FF5']]]
                if minutes==20:
                    expected += [[summary['mean_adjusted_r2'][m] for m in ['CAPM','FF3','FF5']],
                                 [summary['mean_industry_rmse'][m] for m in ['mean','Lagged_FF5']]]
                self.assertCountEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
