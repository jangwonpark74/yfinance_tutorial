import importlib.util
import json
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'examples'
sys.path.insert(0, str(EXAMPLES))


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag in ('a', 'link', 'script'):
            self.targets.extend(attrs[k] for k in ('href', 'src') if k in attrs)


class Course(unittest.TestCase):
    def test_course_replays_each_sample_without_fetching(self):
        import lab
        scripts = sorted(EXAMPLES.glob('[0-9][0-9]_*.py'))
        self.assertEqual([p.name[:2] for p in scripts], [f'{n:02d}' for n in range(1, 13)])
        for p in scripts:
            with self.subTest(p=p.name):
                module = load(p)
                with patch.object(module, 'fetch', side_effect=AssertionError('network on replay')):
                    result, stamp, mode = lab.evaluate(p, module.fetch, module.explore)
                self.assertEqual(mode, 'Saved Yahoo sample')
                self.assertTrue(stamp.endswith('+00:00'))
                self.assertFalse(result.dropna(how='all').empty)

    def test_missing_live_response_is_not_replaced_by_a_sample(self):
        import lab
        path = EXAMPLES / '01_first_bars.py'
        with self.assertRaisesRegex(ValueError, 'no rows'):
            lab.evaluate(path, pd.DataFrame, lambda f: f, live=True)

    def test_batch_returns_do_not_bridge_gaps(self):
        mod = load(EXAMPLES / '03_batch_returns.py')
        frame = pd.DataFrame({'Date':['a','b','c'], 'SPY':[100,101,102], 'QQQ':[100,None,105]})
        result = mod.explore(frame)
        self.assertTrue(result['QQQ change %'].isna().all())
        self.assertAlmostEqual(result.loc[1,'SPY change %'], 1)

    def test_capstone_csv_from_documented_cli(self):
        with TemporaryDirectory() as d:
            dest = Path(d) / 'watchlist.csv'
            proc = subprocess.run([sys.executable, str(EXAMPLES / '12_watchlist.py'), '--csv', str(dest)], capture_output=True, text=True, check=True)
            self.assertIn('Saved Yahoo sample', proc.stdout)
            rows = pd.read_csv(dest)
            self.assertEqual(set(rows['Ticker']), {'SPY', 'QQQ', 'IWM'})
            self.assertTrue(rows['Last date'].notna().all())
            self.assertTrue(rows['Captured UTC'].notna().all())

    def test_site_navigation_and_local_assets(self):
        docs = [ROOT / 'index.html', ROOT / 'capabilities.html', *sorted((ROOT/'lessons').glob('*.html'))]
        self.assertEqual(len(docs), 14)
        pages = {}
        for doc in docs:
            node = Links()
            node.feed(doc.read_text())
            pages[doc] = node
        for doc, node in pages.items():
            for link in node.targets:
                u = urlsplit(link)
                if u.scheme or u.netloc:
                    continue
                path = (doc.parent / u.path).resolve() if u.path else doc
                self.assertTrue(path.is_file(), (doc, link))
                if u.fragment:
                    self.assertIn(u.fragment, pages[path].ids)
        for p in sorted(EXAMPLES.glob('[0-9][0-9]_*.py')):
            page = ROOT / 'lessons' / (p.stem + '.html')
            for hub in docs[:2]:
                self.assertIn('lessons/' + page.name, pages[hub].targets)
            self.assertIn('../examples/' + p.name, pages[page].targets)
            sample = json.loads((ROOT/'samples'/f'{p.stem}.json').read_text())
            self.assertIn(sample['captured_utc'], page.read_text())
