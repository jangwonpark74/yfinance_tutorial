import re
import sys
import unittest
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class SiteBuilder(unittest.TestCase):

    def test_first_copyable_command_is_offline_and_the_live_command_is_separate(self):
        for page in (ROOT / 'lessons').glob('*.html'):
            run = page.read_text().split('<section id="run">', 1)[1].split('</section>', 1)[0]
            commands = [unescape(cmd) for cmd in re.findall(r'<code class="language-shell">(.*?)</code>', run, re.S)]
            with self.subTest(page=page.stem):
                self.assertEqual(commands[0], f'uv run --offline --no-sync python examples/{page.stem}.py')
                self.assertTrue(any('--input ' in cmd for cmd in commands))
                self.assertTrue(any(cmd.endswith(' --live') for cmd in commands[1:]))

    def test_published_theory_matches_each_numbered_example(self):
        import ast

        seen = set()
        for path in sorted((ROOT / 'examples').glob('[0-9]*_*.py')):
            doc = ast.get_docstring(ast.parse(path.read_text())) or ''
            theory = doc.partition('\n\nTheory\n------\n')[2].strip()
            self.assertTrue(theory, f'{path.name}: missing Theory section')
            self.assertNotIn(theory, seen, f'{path.name}: reused theory')
            seen.add(theory)
            page = (ROOT / 'lessons' / f'{path.stem}.html').read_text()
            self.assertEqual(page.count('id="theory"'), 1, path.name)
            self.assertIn('href="#theory"', page, path.name)
            section = page.split('id="theory"', 1)[1].split('</section>', 1)[0]
            for paragraph in theory.split('\n\n'):
                self.assertIn(escape(' '.join(paragraph.splitlines())), section, path.name)

    def test_manual_setup_covers_both_replaying_and_rebuilding_the_release(self):
        import shlex
        import tomllib

        manifest = tomllib.loads((ROOT / 'pyproject.toml').read_text())
        setup = (ROOT / 'index.html').read_text().partition('id="pip-setup"')[2].partition('</details>')[0]
        commands = [shlex.split(unescape(cmd)) for cmd in re.findall(r'<code class="language-shell">(.*?)</code>', setup, re.S)]
        installs = [cmd[4:] for cmd in commands if cmd[:4] == ['python', '-m', 'pip', 'install']]
        self.assertEqual(installs, [manifest['project']['dependencies'], manifest['dependency-groups']['dev']])
        self.assertIn('student_edition/build.py', setup)

    def test_home_offers_short_routes_into_the_connected_labs(self):
        from test_course import Links

        home = (ROOT / 'index.html').read_text()
        shortlist = home.split('id="shortlist"', 1)[1].split('</section>', 1)[0]
        routes = re.findall(r'<h3>[^<]+</h3>(.*?)</div>', shortlist, re.S)
        for route, last in zip(routes, (151, 152, 153, 157, 161, 165), strict=True):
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

        self.assertEqual([lesson.number for lesson in course], list(range(1, 166)))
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
                "Date": pd.bdate_range('2025-01-06', periods=5).strftime('%Y-%m-%d'),
                "SPY": [10, 11, 12, 13, 14],
                "QQQ": [100, 110, None, 120, 126],
            }
        )
        points = visual_data(SimpleNamespace(sample=sample, result=None), VIEWS[41])
        self.assertEqual(points["Date"].tolist(), ["2025-01-07", "2025-01-10"])
        self.assertAlmostEqual(points.iloc[-1]["QQQ return %"], 5.0)

    def test_ema_chart_and_crossing_tickets_include_a_signal_that_did_not_fill(self):
        import base64
        from types import SimpleNamespace
        from xml.etree import ElementTree
        import build_site as guide
        from lesson_visuals import visual_section
        from test_strategy_labs import ema_tie_bars, lesson

        bars = ema_tie_bars()
        bars.loc[32, ['Open', 'High']] = 114.  # above the pre-sized limit
        mod = lesson(147)
        assert mod.__file__ is not None
        lab = SimpleNamespace(number=147, path=Path(mod.__file__), result=mod.explore(bars),
                              decision_code=True, output='Crossover audit', title='EMA', captured='test')
        preview = guide.result_preview(lab, 'Synthetic test')
        for label, count in [('Positive EMA spreads', 2), ('Bullish crossovers', 1),
                             ('Opening orders submitted', 1), ('Filled round trips', 0)]:
            self.assertRegex(preview, rf'{label}</th><td>.*?<span>{count}</span>')
        visual = visual_section(lab, guide.table)
        first_figure = visual.split('</figure>', 1)[0]
        self.assertIn('Signal date', first_figure)
        self.assertIn('EMA 10', first_figure)
        self.assertIn('EMA 30', first_figure)
        self.assertIn('href="#crossover-tickets"', first_figure)
        image = re.search(r'data:image/svg\+xml;base64,([^" ]+)', first_figure)
        assert image is not None, 'Missing EMA chart'
        markers = ElementTree.fromstring(base64.b64decode(image.group(1))).find('.//*[@id="bullish-crossovers"]')
        assert markers is not None, 'Missing signal markers'
        self.assertEqual(len(markers.findall('.//{*}use')), 1)
        self.assertIn('Benchmark USD', visual.split('</figure>', 1)[1])
        ticket = guide.trading_ticket(lab)
        self.assertIn('id="crossover-tickets"', ticket)
        self.assertIn(bars.Date.iloc[31], ticket)
        self.assertIn(bars.Date.iloc[32], ticket)
        self.assertIn('No order filled', ticket)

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

    def test_output_preview_scales_signed_bars_from_zero_and_leaves_missing_values_blank(self):
        from types import SimpleNamespace
        import pandas as pd
        from build_site import result_preview

        lab = SimpleNamespace(path=Path("50_research_scorecard.py"), output="Excess return",
                              result=pd.DataFrame({"Ticker": ["A", "B", "C", "D"],
                                                   "Excess vs SPY pp": [-2.0, 6.0, None, 100.0]}))
        preview = result_preview(lab, "Synthetic classroom sample")
        self.assertIn("First 3 of 4 rows", preview)
        self.assertIn("--zero:25.000%;--left:0.000%;--size:25.000%", preview)
        self.assertIn("--zero:25.000%;--left:25.000%;--size:75.000%", preview)
        self.assertIn("<span>—</span>", preview)
        self.assertEqual(preview.count('class="sample-bar"'), 2)
