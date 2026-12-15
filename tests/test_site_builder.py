import re
import sys
import unittest
from html import escape, unescape
from pathlib import Path

from lab_ids import new_id

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class SiteBuilder(unittest.TestCase):
    def test_result_trace_reconciles_before_rounding_and_skips_missing_rows(self):
        from types import SimpleNamespace

        import pandas as pd

        from build_site import result_trace

        rows = pd.DataFrame(
            {"High": [None, 3.0004], "Low": [1, 2.9996], "Range USD": [None, 0.0008]}
        )
        lab = SimpleNamespace(number=1, path=Path("01_first_bars.py"), result=rows)
        trace = result_trace(lab, 2)
        self.assertIn("Row 2", trace)
        self.assertIn("3.0004", trace)
        self.assertIn("2.9996", trace)
        self.assertIn("No reported value", result_trace(lab, 1))
        rows.loc[1, "Range USD"] = 1.0
        with self.assertRaisesRegex(ValueError, "Range USD"):
            result_trace(lab, 2)

    def test_result_position_ignores_pivot_axis_and_preserves_integer_counts(self):
        from types import SimpleNamespace

        import pandas as pd

        from build_site import result_trace, table

        rows = pd.DataFrame({"Correlation": [0.2], "Pairs": [10200]}).rename_axis(
            columns="Measure"
        )
        lab = SimpleNamespace(
            number=59, path=Path("59_serial_dependence.py"), result=rows
        )
        self.assertIn("<strong>10200</strong>", result_trace(lab, 1))
        self.assertIn("<td>10200</td>", table(rows, "Result"))
        self.assertEqual(table(rows, "Result").count("<th>"), 2)

    def test_reader_tools_cover_both_editions_without_losing_term_context(self):
        import build_site as site
        from curriculum import STAGES
        from student_edition import build

        course = site.load_course()
        for home in (site.home(course), build.start_page(course)):
            self.assertEqual(home.count('class="chapter-flow"'), len(STAGES))
            self.assertIn('id="glossary"', home)
            for lab in course:
                self.assertIn(f'href="{lab.url}#terminology"', home)
        for lab in course:
            trace = site.calculation_path(lab)
            self.assertIn(escape(site.CHECKS[lab.path.stem][0]), trace)
            self.assertIn('href="#calculation-source"', trace)

    def test_topic_briefs_and_reading_position_follow_the_guided_route(self):
        from build_site import topic_position
        from curriculum import TRACKS
        from reading_notes import TOPIC_BRIEFS

        self.assertEqual(set(TOPIC_BRIEFS), set(TRACKS))
        self.assertEqual(topic_position(80), "Step 1 of 2")
        self.assertEqual(topic_position(81), "Optional comparison")
        self.assertEqual(topic_position(82), "Step 2 of 2")
        self.assertEqual(topic_position(96), "Step 1 of 3")

    def test_cover_pairs_one_saved_bar_with_chapter_links(self):
        import json

        from curriculum import STAGES

        home = (ROOT / "index.html").read_text()
        self.assertEqual(home.count('class="feature"'), 1)
        toc = home.split('id="chapter-list"')[1].split("</ol>")[0]
        self.assertEqual(
            re.findall(r'href="#stage-([^"]+)"', toc), [s.slug for s in STAGES]
        )
        pages = [start for stage in STAGES for start in stage.tracks]
        self.assertEqual(
            re.findall(r'rel="next" href="#track-(\d+)"', home),
            [f"{start:02d}" for start in pages[1:]],
        )
        self.assertEqual(
            re.findall(r'rel="prev" href="#track-(\d+)"', home),
            [f"{start:02d}" for start in pages[:-1]],
        )
        feature = home.split('class="feature"')[1].split("</article>")[0]
        self.assertIn('href="lessons/01_first_bars.html"', feature)
        sample = json.loads((ROOT / "samples/01_first_bars.json").read_text())
        row = dict(zip(sample["columns"], sample["rows"][0], strict=True))
        for field in ("Open", "High", "Low", "Close"):
            self.assertIn(f"{field}  ${row[field]:.2f}", feature)
        self.assertIn(f"Range ${row['High'] - row['Low']:.2f}", feature)

    def test_published_theory_matches_each_numbered_example(self):
        import ast

        from build_site import theory_paragraph

        seen = set()
        for path in sorted((ROOT / "examples").glob("[0-9]*_*.py")):
            doc = ast.get_docstring(ast.parse(path.read_text())) or ""
            theory = doc.partition("\n\nTheory\n------\n")[2].strip()
            self.assertTrue(theory, f"{path.name}: missing Theory section")
            self.assertRegex(theory, r"^\*\*[^*]+\*\*\s", path.name)
            self.assertNotIn(theory, seen, f"{path.name}: reused theory")
            seen.add(theory)
            page = (ROOT / "lessons" / f"{path.stem}.html").read_text()
            self.assertEqual(page.count('id="theory"'), 1, path.name)
            self.assertIn('href="#theory"', page, path.name)
            section = page.split('id="theory"', 1)[1].split("</section>", 1)[0]
            for paragraph in theory.split("\n\n"):
                self.assertIn(
                    f"<p>{theory_paragraph(paragraph)}</p>", section, path.name
                )

    def test_straddle_theory_caption_and_plot_share_the_saved_payoff_points(self):
        from base64 import b64decode
        from types import SimpleNamespace
        from unittest.mock import Mock

        import pandas as pd

        from build_site import sample_theory_note, theory_section
        from lesson_visuals import VIEWS, lesson_visual, straddle_landmarks

        result = pd.DataFrame(
            {
                "Strike USD": 728.0,
                "Spot USD": 728.32,
                "Call ask/share": 16.02,
                "Put ask/share": 15.72,
                "Entry fees USD": 1.30,
                "Max loss USD": 3175.30,
                "Lower break-even USD": 696.247,
                "Upper break-even USD": 759.753,
                "Scenario spot USD": [696.247, 728.0, 759.753],
                "Straddle P/L USD": [0.0, -3175.30, 0.0],
            }
        )
        lab = SimpleNamespace(
            number=new_id(163),
            original_number=163,
            result=result,
            theory="Separate fictional illustration.",
            source_mode="Saved Yahoo sample",
        )
        figure = lesson_visual(lab, VIEWS[new_id(163)], Mock(return_value=""))
        theory = sample_theory_note(lab)
        for value in ("$728.00", "$728.32", "$3,175.30", "$696.247", "$759.753"):
            self.assertIn(value, theory)
            self.assertIn(value, figure)
        svg = b64decode(
            figure.split("data:image/svg+xml;base64,", 1)[1].split('"', 1)[0]
        )
        for label in (b"Lower break-even", b"Strike", b"Upper break-even"):
            self.assertIn(label, svg)
        for label, x, y in straddle_landmarks(result):
            self.assertEqual(
                result.loc[
                    result["Scenario spot USD"].eq(x), "Straddle P/L USD"
                ].item(),
                y,
            )
        result["Lower break-even USD"] = float("nan")
        self.assertNotIn(
            "Lower break-even", [point[0] for point in straddle_landmarks(result)]
        )
        self.assertIn("no attainable lower break-even", sample_theory_note(lab))
        self.assertNotIn("$728.00", theory_section(lab))
        lab.source_mode = "Original synthetic teaching data"
        self.assertNotIn(
            "$728.00", lesson_visual(lab, VIEWS[new_id(163)], Mock(return_value=""))
        )

    def test_dividend_worked_case_renders_as_html(self):
        page = (ROOT / "lessons" / "02_prices_and_dividends.html").read_text()
        theory = page.split('id="theory"', 1)[1].split("</section>", 1)[0]
        self.assertIn(
            "<strong>Worked case: a dividend receivable is not spendable cash.</strong>"
            " Run <code>--settlement-case</code>",
            theory,
        )
        self.assertIn('display="block"', theory)
        self.assertNotIn("**Worked case:", theory)
        self.assertNotIn("`--settlement-case`", theory)

    def test_dividend_input_preview_shows_the_first_three_saved_price_rows(self):
        from examples import lab

        stem = "02_prices_and_dividends"
        sample, _, _ = lab.unpack_sample(
            (ROOT / "samples" / f"{stem}.json").read_bytes(), stem, lab.YAHOO
        )
        page = (ROOT / "lessons" / f"{stem}.html").read_text()
        preview = page.split(
            "<details><summary>Preview the input to <code>explore()</code>", 1
        )[1]
        preview = preview.split("</details>", 1)[0]
        self.assertGreater(len(sample), 3)
        self.assertIn(
            f"3 of {len(sample)} rows × {len(sample.columns)} columns", preview
        )
        body = preview.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
        self.assertEqual(body.count("<tr>"), 3)
        for date in sample["Date"].head(3):
            self.assertIn(f"<td>{date}</td>", body)
        self.assertNotIn(f"<td>{sample['Date'].iloc[3]}</td>", body)

    def test_theory_paragraph_escapes_html_and_preserves_math(self):
        from build_site import theory_paragraph

        html = theory_paragraph(r"**Label <b>:** Use `x < y` to check \(x\).")
        self.assertTrue(
            html.startswith(
                "<strong>Label &lt;b&gt;:</strong> Use <code>x &lt; y</code>"
            )
        )
        self.assertIn("<math ", html)
        self.assertEqual(theory_paragraph("Unclosed **label"), "Unclosed **label")

    def test_liquidity_walkthrough_leads_with_the_snapshot_formulas(self):
        import inspect

        from test_course import load

        lab = load(ROOT / "examples" / "26_liquidity.py")
        lines = inspect.getsource(lab.explore)
        self.assertLess(
            lines.index("assets - liabilities"), lines.index("annual_bridge(")
        )
        self.assertLess(
            lines.index("liabilities.where(liabilities > 0)"),
            lines.index("annual_bridge("),
        )
        self.assertNotIn("prior_dates", lines)
        page = (ROOT / "lessons" / "26_liquidity.html").read_text()
        section = page.split('id="walkthrough"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Start with one balance sheet", section)
        self.assertIn("<code>annual_bridge()</code>", section)

    def test_manual_setup_covers_both_replaying_and_rebuilding_the_release(self):
        import shlex
        import tomllib

        manifest = tomllib.loads((ROOT / "pyproject.toml").read_text())
        setup = (
            (ROOT / "index.html")
            .read_text()
            .partition('id="pip-setup"')[2]
            .partition("</details>")[0]
        )
        commands = [
            shlex.split(unescape(cmd))
            for cmd in re.findall(
                r'<code class="language-shell">(.*?)</code>', setup, re.S
            )
        ]
        installs = [
            cmd[4:] for cmd in commands if cmd[:4] == ["python", "-m", "pip", "install"]
        ]
        self.assertEqual(
            installs,
            [manifest["project"]["dependencies"], manifest["dependency-groups"]["dev"]],
        )
        self.assertIn("student_edition/build.py", setup)

    def test_home_offers_short_routes_into_the_connected_labs(self):
        from test_course import Links

        home = (ROOT / "index.html").read_text()
        shortlist = home.split('id="shortlist"', 1)[1].split("</section>", 1)[0]
        routes = re.findall(r"<h3>[^<]+</h3>(.*?)</div>", shortlist, re.S)
        for route, last in zip(
            routes, (151, 152, 153, 157, 161, 165, 200, 220, 223), strict=True
        ):
            node = Links()
            node.feed(route)
            self.assertGreater(len(node.targets), 1)
            self.assertEqual(len(set(node.targets)), len(node.targets))
            self.assertEqual(
                int(Path(node.targets[-1]).stem.split("_")[0]), new_id(last)
            )

    def test_review_matches_every_executable_lesson_and_output_field(self):
        import build_site
        from financial_checks import CHECKS

        course = build_site.load_course()
        review = (ROOT / "docs/financial-lab-review.md").read_text()
        self.assertEqual(set(CHECKS), {lesson.path.stem for lesson in course})
        self.assertEqual(len({note for _, note in CHECKS.values()}), len(course))
        for lesson in course:
            field, note = CHECKS[lesson.path.stem]
            with self.subTest(lab=lesson.number):
                self.assertIn(field, lesson.result.columns)
                self.assertIn(f"(../examples/{lesson.path.name})", review)
                self.assertIn(f"(../{lesson.url})", review)
                self.assertIn(note, review)
                self.assertIn(escape(note), (ROOT / lesson.url).read_text())

    def test_load_course_includes_lessons_beyond_legacy_metadata(self):
        import build_site

        course = build_site.load_course()

        self.assertEqual([lesson.number for lesson in course], list(range(1, 224)))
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
                lesson = course[new_id(number) - 1]
                self.assertEqual((lesson.api, lesson.output, lesson.source), metadata)

    def test_each_walkthrough_shows_real_code_before_interpreting_the_replay(self):
        import inspect
        import runpy

        import build_site
        from financial_meaning import FINANCIAL_MEANING

        course = build_site.load_course()
        self.assertEqual(
            set(FINANCIAL_MEANING), {lesson.path.stem for lesson in course}
        )
        self.assertEqual(len(set(FINANCIAL_MEANING.values())), len(course))
        questions = [entry[0] for entry in FINANCIAL_MEANING.values()]
        self.assertEqual(len(set(questions)), len(course))
        for lesson in course:
            with self.subTest(lesson=lesson.path.stem):
                page = build_site.lesson_page(lesson, course)
                self.assertIn('href="#financial-meaning"', page)
                self.assertEqual(page.count('id="financial-meaning"'), 1)
                self.assertLess(
                    page.index('id="financial-meaning"'), page.index('id="walkthrough"')
                )
                meaning = page.split('id="financial-meaning"', 1)[1].split(
                    "</section>", 1
                )[0]
                self.assertIn("Financial meaning", meaning)
                question = FINANCIAL_MEANING[lesson.path.stem][0]
                self.assertTrue(question.endswith("?"))
                self.assertIn(
                    f'<h2 id="financial-meaning-title">{escape(question)}</h2>', meaning
                )
                self.assertIn("<summary>Check your reasoning</summary>", meaning)
                if lesson.number == 16:
                    self.assertIn("median", build_site.OPENINGS[lesson.path.stem])
                    self.assertIn("median", meaning)
                for paragraph in FINANCIAL_MEANING[lesson.path.stem]:
                    self.assertTrue(paragraph.strip())
                    self.assertIn(escape(paragraph), meaning)
                self.assertNotIn("<pre", meaning)
                self.assertTrue(
                    'href="#terminology"' in page, "Missing terminology navigation"
                )
                self.assertLess(
                    page.index('id="terminology"'), page.index('id="visual"')
                )
                terms = page.split('id="terminology"', 1)[1].split("</section>", 1)[0]
                self.assertIn("New terminology", terms)
                self.assertIn("<dl", terms)
                self.assertGreaterEqual(terms.count("<dt>"), 2)
                self.assertEqual(terms.count("<dt>"), terms.count("<dd>"))
                self.assertEqual(
                    len({t for t, _ in lesson.model_terms}), len(lesson.model_terms)
                )
                self.assertTrue(
                    all(
                        t.strip() and meaning.strip()
                        for t, meaning in lesson.model_terms
                    )
                )
                html = page.split('id="walkthrough"', 1)[1].split('id="result"', 1)[0]
                guide = unescape(re.sub(r"<[^>]+>", "", html))
                module = runpy.run_path(str(lesson.path))
                for name in (
                    ("fetch", "explore", "decide")
                    if lesson.decision_code
                    else ("fetch", "explore")
                ):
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
        row = first.result.index[0]
        first.result.loc[row, "High"] = first.result.loc[row, "Low"] + 12.345
        first.result.loc[row, "Range USD"] = 12.345
        page = build_site.lesson_page(first, course)
        reading = page.split("Follow one result row", 1)[1].split("</section>", 1)[0]
        self.assertIn("12.345", reading)

    def test_beta_scatter_uses_the_same_adjacent_pairs_as_the_lesson(self):
        from types import SimpleNamespace

        import pandas as pd

        from lesson_visuals import VIEWS, visual_data

        sample = pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-01-06", periods=5).strftime("%Y-%m-%d"),
                "SPY": [10, 11, 12, 13, 14],
                "QQQ": [100, 110, None, 120, 126],
            }
        )
        points = visual_data(
            SimpleNamespace(sample=sample, result=None), VIEWS[new_id(41)]
        )
        self.assertEqual(points["Date"].tolist(), ["2025-01-07", "2025-01-10"])
        self.assertAlmostEqual(points.iloc[-1]["QQQ return %"], 5.0)

    def test_ema_chart_and_crossing_tickets_include_a_signal_that_did_not_fill(self):
        import base64
        from types import SimpleNamespace
        from xml.etree import ElementTree

        from test_strategy_labs import ema_tie_bars, lesson

        import build_site as guide
        from lesson_visuals import visual_section

        bars = ema_tie_bars()
        bars.loc[32, ["Open", "High"]] = 114.0  # above the pre-sized limit
        mod = lesson(147)
        assert mod.__file__ is not None
        lab = SimpleNamespace(
            number=new_id(147),
            original_number=147,
            path=Path(mod.__file__),
            result=mod.explore(bars),
            decision_code=True,
            output="Crossover audit",
            title="EMA",
            captured="test",
        )
        preview = guide.result_preview(lab, "Synthetic test")
        for label, count in [
            ("Positive EMA spreads", 2),
            ("Bullish crossovers", 1),
            ("Opening orders submitted", 1),
            ("Filled round trips", 0),
        ]:
            self.assertRegex(preview, rf"{label}</th><td>.*?<span>{count}</span>")
        visual = visual_section(lab, guide.table)
        first_figure = visual.split("</figure>", 1)[0]
        self.assertIn("Signal date", first_figure)
        self.assertIn("EMA 10", first_figure)
        self.assertIn("EMA 30", first_figure)
        self.assertIn('href="#crossover-tickets"', first_figure)
        image = re.search(r'data:image/svg\+xml;base64,([^" ]+)', first_figure)
        assert image is not None, "Missing EMA chart"
        markers = ElementTree.fromstring(base64.b64decode(image.group(1))).find(
            './/*[@id="bullish-crossovers"]'
        )
        assert markers is not None, "Missing signal markers"
        self.assertEqual(len(markers.findall(".//{*}use")), 1)
        self.assertIn("Benchmark USD", visual.split("</figure>", 1)[1])
        self.assertIn("Requested", visual.split("</figure>")[2])
        self.assertIn("Shares", visual.split("</figure>")[2])
        ticket = guide.trading_ticket(lab)
        self.assertIn('id="crossover-tickets"', ticket)
        self.assertIn(bars.Date.iloc[31], ticket)
        self.assertIn(bars.Date.iloc[32], ticket)
        self.assertIn("No order filled", ticket)

    def test_scorecard_uses_signed_bars_and_distinguishes_missing_from_zero(self):
        from types import SimpleNamespace

        import pandas as pd

        from build_site import table
        from lesson_visuals import VIEWS, lesson_visual

        frame = pd.DataFrame(
            {"Ticker": ["SPY", "QQQ"], "Excess vs SPY pp": [0.0, None]}
        )

        lab = SimpleNamespace(number=new_id(50), result=frame)
        chart = lesson_visual(lab, VIEWS[lab.number], table).split("<details>")[0]
        self.assertEqual(chart.count('class="bar-zero"'), 1)
        self.assertEqual(chart.count("n/a"), 1)
        frame["Excess vs SPY pp"] = [-3.0, 1.0]
        chart = lesson_visual(lab, VIEWS[lab.number], table).split("<details>")[0]
        self.assertIn("--origin:75.000%", chart)
        self.assertIn("width:25.000%", chart)
        self.assertNotIn("n/a", chart)

    def test_rebalance_detail_excludes_only_the_initial_purchase(self):
        from types import SimpleNamespace

        import pandas as pd

        from lesson_visuals import SECOND_VIEWS, visual_data

        spec = SECOND_VIEWS[126]
        trades = pd.DataFrame(
            {"Date": ["a", "b", "c"], **{f: [100, 0, 2] for f in spec.fields}}
        )
        detail = visual_data(SimpleNamespace(result=trades), spec)
        pd.testing.assert_frame_equal(detail, trades.iloc[1:])

    def test_output_preview_scales_signed_bars_from_zero_and_leaves_missing_values_blank(
        self,
    ):
        from types import SimpleNamespace

        import pandas as pd

        from build_site import result_preview

        lab = SimpleNamespace(
            path=Path("18_research_scorecard.py"),
            output="Excess return",
            result=pd.DataFrame(
                {
                    "Ticker": ["A", "B", "C", "D"],
                    "Excess vs SPY pp": [-2.0, 6.0, None, 100.0],
                }
            ),
        )
        preview = result_preview(lab, "Synthetic classroom sample")
        self.assertIn("First 3 of 4 rows", preview)
        self.assertIn("--zero:25.000%;--left:0.000%;--size:25.000%", preview)
        self.assertIn("--zero:25.000%;--left:25.000%;--size:75.000%", preview)
        self.assertIn("<span>—</span>", preview)
        self.assertEqual(preview.count('class="sample-bar"'), 2)
