import re
import sys
import unittest
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class SiteBuilder(unittest.TestCase):

    def test_home_offers_three_short_routes_into_the_connected_labs(self):
        from test_course import Links

        home = (ROOT / 'index.html').read_text()
        shortlist = home.split('id="shortlist"', 1)[1].split('</section>', 1)[0]
        routes = re.findall(r'<h3>[^<]+</h3>(.*?)</div>', shortlist, re.S)
        self.assertEqual(len(routes), 3)
        for route, last in zip(routes, (151, 152, 153), strict=True):
            node = Links()
            node.feed(route)
            self.assertGreater(len(node.targets), 1)
            self.assertEqual(len(set(node.targets)), len(node.targets))
            self.assertEqual(int(Path(node.targets[-1]).stem.split('_')[0]), last)

    def test_review_matches_every_executable_lesson_and_output_field(self):
        import build_site
        from financial_checks import CHECKS

        course = build_site.load_course()
        review = (ROOT / 'docs/financial-lab-review.md').read_text()
        self.assertEqual(set(CHECKS), {lesson.path.stem for lesson in course})
        self.assertEqual(len({note for _, note in CHECKS.values()}), len(course))
        for lesson in course:
            field, note = CHECKS[lesson.path.stem]
            with self.subTest(lab=lesson.number):
                self.assertIn(field, lesson.result.columns)
                self.assertIn(f'(../examples/{lesson.path.name})', review)
                self.assertIn(f'(../{lesson.url})', review)
                self.assertIn(note, review)
                self.assertIn(escape(note), (ROOT / lesson.url).read_text())

    def test_load_course_includes_lessons_beyond_legacy_metadata(self):
        import build_site

        course = build_site.load_course()

        self.assertEqual([lesson.number for lesson in course], list(range(1, 154)))
        expected = {
            1: ("Ticker.history", "OHLCV bars", 2),
            12: ("yf.download + to_csv", "Dated watchlist CSV", 3),
            13: ("get_income_stmt", "Fiscal sales & YoY growth", 2),
            50: (
                "yf.download + coverage gate",
                "Benchmark-relative ETF research CSV",
                3,
            ),
        }
        for number, metadata in expected.items():
            with self.subTest(lesson=number):
                lesson = course[number - 1]
                self.assertEqual((lesson.api, lesson.output, lesson.source), metadata)

    def test_each_walkthrough_shows_real_code_before_interpreting_the_replay(self):
        import inspect
        import runpy
        import build_site
        from financial_meaning import FINANCIAL_MEANING

        course = build_site.load_course()
        self.assertEqual(set(FINANCIAL_MEANING), {lesson.path.stem for lesson in course})
        self.assertEqual(len(set(FINANCIAL_MEANING.values())), len(course))
        for lesson in course:
            with self.subTest(lesson=lesson.path.stem):
                page = build_site.lesson_page(lesson, course)
                self.assertIn('href="#financial-meaning"', page)
                self.assertEqual(page.count('id="financial-meaning"'), 1)
                self.assertLess(page.index('id="financial-meaning"'), page.index('id="walkthrough"'))
                meaning = page.split('id="financial-meaning"', 1)[1].split('</section>', 1)[0]
                self.assertIn('Financial meaning', meaning)
                for paragraph in FINANCIAL_MEANING[lesson.path.stem]:
                    self.assertTrue(paragraph.strip())
                    self.assertIn(escape(paragraph), meaning)
                self.assertNotIn('<pre', meaning)
                self.assertTrue('href="#terminology"' in page, 'Missing terminology navigation')
                self.assertLess(page.index('id="terminology"'), page.index('id="visual"'))
                terms = page.split('id="terminology"', 1)[1].split('</section>', 1)[0]
                self.assertIn('New terminology', terms)
                self.assertIn('<dl', terms)
                self.assertGreaterEqual(terms.count('<dt>'), 2)
                self.assertEqual(terms.count('<dt>'), terms.count('<dd>'))
                self.assertEqual(len({t for t, _ in lesson.model_terms}), len(lesson.model_terms))
                self.assertTrue(all(t.strip() and meaning.strip() for t, meaning in lesson.model_terms))
                html = page.split('id="walkthrough"', 1)[1].split('id="result"', 1)[0]
                guide = unescape(re.sub(r"<[^>]+>", "", html))
                module = runpy.run_path(str(lesson.path))
                for name in (("fetch", "explore", "decide") if lesson.decision_code else ("fetch", "explore")):
                    self.assertIn(inspect.getsource(module[name]).rstrip(), guide)
                self.assertIn("Preview the input", guide)
                self.assertIn("Follow one result row", page)
                self.assertIn('class="language-python"', html)
                self.assertIn('<span class="k">def</span>', html)
                self.assertIn('id="visual"', page)
                self.assertIn("<figcaption", page)
                self.assertIn("Inspect visual data", page)

    def test_worked_reading_uses_the_current_result_not_a_transcribed_number(self):
        import build_site

        course = build_site.load_course()
        first = course[0]
        first.result.loc[first.result.index[0], "Range USD"] = 12.345
        page = build_site.lesson_page(first, course)
        reading = page.split("Follow one result row", 1)[1].split("</section>", 1)[0]
        self.assertIn("12.345", reading)

    def test_beta_scatter_uses_the_same_adjacent_pairs_as_the_lesson(self):
        from types import SimpleNamespace
        import pandas as pd
        from lesson_visuals import VIEWS, visual_data

        sample = pd.DataFrame(
            {
                "Date": ["a", "b", "c", "d", "e"],
                "SPY": [10, 11, 12, 13, 14],
                "QQQ": [100, 110, None, 120, 126],
            }
        )
        points = visual_data(SimpleNamespace(sample=sample, result=None), VIEWS[41])
        self.assertEqual(points["Date"].tolist(), ["b", "e"])
        self.assertAlmostEqual(points.iloc[-1]["QQQ return %"], 5.0)

    def test_missing_and_zero_are_distinct_in_the_embedded_scorecard_chart(self):
        import base64
        from types import SimpleNamespace
        from xml.etree import ElementTree
        import pandas as pd
        from build_site import table
        from lesson_visuals import VIEWS, lesson_visual

        frame = pd.DataFrame(
            {"Ticker": ["SPY", "QQQ"], "Excess vs SPY pp": [0.0, None]}
        )

        def labels():
            page = lesson_visual(
                SimpleNamespace(number=50, result=frame), VIEWS[50], table
            )
            image = re.search(r'data:image/svg\+xml;base64,([^" ]+)', page)
            assert image is not None, "Expected an embedded SVG chart"
            svg = ElementTree.fromstring(base64.b64decode(image.group(1)))
            return [node.text for node in svg.findall(".//{*}text")]

        self.assertEqual(labels().count("n/a"), 1)
        frame.loc[1, "Excess vs SPY pp"] = 0.0
        self.assertNotIn("n/a", labels())
