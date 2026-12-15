"""Check the actual customer archive, the editable examples and the capstone arithmetic."""

import ast
import hashlib
import inspect
import json
import os
import re
import shlex
import subprocess
import sys
import unittest
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit
from zipfile import ZipFile

import numpy as np
import pandas as pd
from lab_ids import new_id
from practice_data import PROVIDER, SCENARIO, practice_frame
from test_course import ROOT, Links
from test_mpt_walkthrough import VisiblePython

from curriculum import STAGES, TRACKS, learning_order
from essential_guides import GUIDES
from examples import equity_input, quant_input, trade_replay
from student_edition import build, capstone, verify


class StudentEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.unpacked = Path(cls.tmp.name).resolve() / "unpacked"

        # The product must build even when the vendor snapshots are unavailable.
        open_path = Path.open

        def course_source(path, *args, **kwargs):
            if path.is_relative_to(ROOT / "samples"):
                raise AssertionError(
                    f"historical snapshot read by student build: {path}"
                )
            return open_path(path, *args, **kwargs)

        with patch.object(Path, "open", course_source):
            result = build.build(Path(cls.tmp.name) / "student.zip")
        cls.archive = result
        with ZipFile(result) as archive:
            cls.names = archive.namelist()
            archive.extractall(cls.unpacked)

    def test_archive_manifest_matches_packaged_payload_and_verifier_runs(self):
        expected = len(self.names) - 1
        self.assertEqual(verify.verify(self.archive), expected)
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "student_edition/verify.py"),
                str(self.archive),
            ],
            capture_output=True,
            check=True,
            text=True,
            timeout=15,
        )
        self.assertIn(f"Verified internal manifest for {expected} files", proc.stdout)
        self.assertIn(
            hashlib.sha256(self.archive.read_bytes()).hexdigest(), proc.stdout
        )

    def test_archive_verifier_compares_separately_supplied_digest(self):
        command = [
            sys.executable,
            str(ROOT / "student_edition/verify.py"),
            str(self.archive),
            "--expected-sha256",
        ]
        actual = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        ok = subprocess.run(
            [*command, actual.upper()],
            capture_output=True,
            check=True,
            text=True,
            timeout=15,
        )
        self.assertIn("ZIP matches the separately supplied digest.", ok.stdout)
        # This archive's internal manifest is already verified independently.
        different = ("1" if actual[0] == "0" else "0") + actual[1:]
        bad = subprocess.run(
            [*command, different], capture_output=True, text=True, timeout=15
        )
        self.assertEqual(bad.returncode, 1)
        self.assertIn("ZIP SHA-256 does not match the expected digest", bad.stderr)
        malformed = subprocess.run(
            [*command, "not-a-digest"], capture_output=True, text=True, timeout=15
        )
        self.assertEqual(malformed.returncode, 2)
        self.assertIn("64 hexadecimal digits", malformed.stderr)

    def test_student_zip_is_byte_reproducible_with_a_fresh_hash_seed(self):
        rebuilt = Path(self.tmp.name) / "rebuilt.zip"
        code = (
            "from pathlib import Path; from student_edition.build import build; "
            "import sys; build(Path(sys.argv[1]))"
        )
        env = {
            **os.environ,
            "PYTHONHASHSEED": "739" if os.getenv("PYTHONHASHSEED") != "739" else "130",
        }
        subprocess.run(
            [sys.executable, "-c", code, str(rebuilt)],
            cwd=ROOT,
            env=env,
            check=True,
            capture_output=True,
            text=True,
            timeout=180,
        )
        original = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        actual = hashlib.sha256(rebuilt.read_bytes()).hexdigest()
        self.assertEqual(
            actual,
            original,
            "Student ZIP changed across builds in the same locked environment",
        )

    def test_archive_verifier_rejects_changed_or_extra_members(self):
        digest = hashlib.sha256(b"expected").hexdigest()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "edited.zip"
            for payload, extra, problem in (
                (b"changed", False, "content digest mismatch"),
                (b"expected", True, "member lists differ"),
            ):
                with self.subTest(problem=problem):
                    with ZipFile(path, "w") as archive:
                        archive.writestr("example.txt", payload)
                        archive.writestr(
                            verify.MANIFEST, json.dumps({"example.txt": digest})
                        )
                        if extra:
                            archive.writestr("extra.txt", b"unlisted")
                    with self.assertRaisesRegex(ValueError, problem):
                        verify.verify(path)

    def test_artifact_contains_only_teaching_files_and_generated_inputs(self):
        # Keep an independent inventory. An added historical HTML/CSV/screenshot needs review.
        expected = {
            "CONTENTS.sha256.json",
            "START-HERE.txt",
            "index.html",
            "capabilities.html",
            "pyproject.toml",
            "uv.lock",
            "assets/course.css",
            "assets/lab.css",
            "assets/guide.css",
            "assets/guide.js",
            "assets/lab.js",
            "assets/reading.js",
            "assets/capability-graph.css",
            "assets/fonts/dm-sans-latin.woff2",
            "assets/fonts/stix-two-text-latin.woff2",
            "assets/fonts/dm-sans-OFL.txt",
            "assets/fonts/stix-two-text-OFL.txt",
            "student_edition/workbook.html",
            "student_edition/capstone.py",
            "student_edition/trading_path.html",
            "student_edition/desk_practicum.py",
            "student_edition/auction_cases.csv",
            "student_edition/research_record.md",
            "student_edition/fx_hedge_audit.html",
            "student_edition/fx_hedge_audit.py",
            "student_edition/fx_hedge_case.json",
            "student_edition/fx_performance.html",
            "student_edition/fx_performance.py",
            "student_edition/fx_case.csv",
            "student_edition/twr_audit.html",
            "student_edition/twr_audit.py",
            "student_edition/twr_case.csv",
            "student_edition/daily_reset_audit.html",
            "student_edition/daily_reset_audit.py",
            "student_edition/daily_reset_cases.json",
            "student_edition/settlement_audit.html",
            "student_edition/settlement_audit.py",
            "student_edition/settlement_cases.json",
            "student_edition/parity_audit.html",
            "student_edition/parity_audit.py",
            "student_edition/parity_cases.json",
            "student_edition/convexity_audit.html",
            "student_edition/convexity_audit.py",
            "student_edition/convexity_cases.json",
            "student_edition/revenue_vintage_audit.html",
            "student_edition/revenue_vintage_audit.py",
            "student_edition/revenue_vintages.csv",
            "student_edition/macro_vintage_audit.html",
            "student_edition/macro_vintage_audit.py",
            "student_edition/macro_vintages.json",
            "student_edition/feature_selection_audit.html",
            "student_edition/feature_selection_audit.py",
            "student_edition/feature_selection_case.csv",
            "student_edition/universe_audit.html",
            "student_edition/universe_audit.py",
            "student_edition/universe_case.json",
            "docs/option-strategy-desk.md",
            "docs/llm-news-trading.md",
            *(
                "examples/" + name + ".py"
                for name in (
                    "lab",
                    "lab_ids",
                    "practice_data",
                    "quant_input",
                    "ml_input",
                    "equity_input",
                    "chain_input",
                    "option_desk",
                    "trade_replay",
                    "strategy_replay",
                    "holding_period",
                    "tail_risk",
                    "volatility_input",
                    "institutional_desk",
                    "modern_portfolio",
                    "news_input",
                    "llm_news_trading",
                )
            ),
        }
        expected.update(guide.url for guide in GUIDES)
        for n in range(1, 224):
            (path,) = (self.unpacked / "examples").glob(f"{n:02d}_*.py")
            self.assertEqual(
                path.read_bytes(),
                (ROOT / "examples" / path.name).read_bytes(),
                path.name,
            )
            expected.update(
                [
                    f"examples/{path.name}",
                    f"samples/{path.stem}.json",
                    f"lessons/{path.stem}.html",
                ]
            )
            sample = json.loads(
                (self.unpacked / "samples" / f"{path.stem}.json").read_text()
            )
            self.assertEqual(
                (sample["provider"], sample["scenario"], sample["lesson"]),
                (PROVIDER, SCENARIO, path.stem),
            )
            self.assertNotIn("captured_utc", sample)
            # Theory is independent of price provenance; the worked results are not.
            lesson = Path("lessons", f"{path.stem}.html")
            historical = (
                (ROOT / lesson)
                .read_text()
                .split('<section id="theory"', 1)[1]
                .split("</section>", 1)[0]
            )
            shipped = (self.unpacked / lesson).read_text()
            article = shipped.split('id="financial-meaning"', 1)[1].split(
                "</section>", 1
            )[0]
            question, example, reading = build.guide.FINANCIAL_MEANING[path.stem]
            self.assertIn(f"{escape(question)}</h2>", article)
            for paragraph in (example, reading):
                self.assertIn(f"<p>{escape(paragraph)}</p>", article)
            self.assertNotIn('class="cross-check"', article)
            for edition in (shipped, (ROOT / lesson).read_text()):
                contents = edition.split('class="lab-index"')[1].split("</nav>")[0]
                anchors = re.findall(r'href="#([\w-]+)"', contents)
                self.assertEqual(
                    anchors[:8],
                    [
                        "overview",
                        "financial-meaning",
                        "terminology",
                        "theory",
                        "visual",
                        "walkthrough",
                        "result",
                        "evidence",
                    ],
                )
                self.assertEqual(
                    re.findall(r'data-phase="([^"]+)"', contents),
                    ["Understand", "Trace"]
                    + (["Further reading"] if len(anchors) > 8 else []),
                )
                intro = edition.split('id="overview"')[1].split("</section>")[0]
                self.assertIn('class="sample-panel"', intro)
                self.assertNotIn(
                    "?", re.sub("<[^>]+>", "", intro.split('class="sample-panel"')[0])
                )
                self.assertEqual(len(set(anchors)), len(anchors))
                for anchor in anchors:
                    self.assertEqual(edition.count(f'id="{anchor}"'), 1, path.name)
                self.assertIn('class="page-turn"', edition)

            fetch = path.read_text().split("def fetch():")[1].split("\ndef ")[0]
            for call, helper in (
                ("q.adjusted(", quant_input.adjusted),
                ("tr.bars(", trade_replay.bars),
                ("snapshot(", equity_input.snapshot),
            ):
                if call in fetch:
                    for page in (shipped, (ROOT / lesson).read_text()):
                        reader = VisiblePython()
                        reader.feed(
                            page.split('id="walkthrough"')[1].split("</section>")[0]
                        )
                        source = inspect.getsource(helper).rstrip()
                        self.assertIn(source, "".join(reader.chunks), path.name)
            self.assertIn('<section id="theory"' + historical + "</section>", shipped)
            self.assertTrue(
                historical.startswith("><h2>How the example works</h2>"), path.name
            )
            # Read the lesson author's limit, not the renderer that we are testing.
            doc = ast.get_docstring(ast.parse(path.read_text())) or ""
            caution = doc.partition("\n\nTheory\n------")[0].split("\n\n")[-1]
            limits = shipped.partition('<section class="caution" id="limits">')[
                2
            ].partition("</section>")[0]
            self.assertIn("<p>" + escape(caution) + "</p>", limits, path.name)
            self.assertNotIn(
                "These are simulated fills on historical bars", limits, path.name
            )
            actual = pd.DataFrame(sample["rows"], columns=sample["columns"])
            pd.testing.assert_frame_equal(
                actual, practice_frame(n).reset_index(drop=True), check_dtype=False
            )
        self.assertCountEqual(self.names, expected)

    def test_professional_case_directory_lists_every_packaged_case(self):
        index = (self.unpacked / "index.html").read_text()
        self.assertIn('href="#professional-cases"', index)
        case_section = index.split('id="professional-cases"', 1)[1].split(
            "</section>", 1
        )[0]
        parser = Links()
        parser.feed(case_section)
        expected = {
            path
            for path in self.names
            if path.startswith("student_edition/") and path.endswith(".html")
        }
        expected -= {
            "student_edition/workbook.html",
            "student_edition/trading_path.html",
        }
        self.assertCountEqual(parser.targets, expected)
        self.assertIn(
            "index.html#professional-cases",
            (self.unpacked / "START-HERE.txt").read_text(),
        )

    def test_capability_graph_links_every_synthetic_lab_exactly_once(self):
        page = (self.unpacked / "capabilities.html").read_text()
        graph, _ = page.split('<section id="capability-table">', 1)
        self.assertIn("Every lab in this edition uses original synthetic data.", graph)
        self.assertIn('href="assets/capability-graph.css"', graph)
        self.assertNotIn("<script", graph)
        self.assertEqual((len(STAGES), len(TRACKS)), (9, 41))
        # Preserve each hierarchy level when the graph CSS suppresses native markers.
        for markup in (graph, (ROOT / "capabilities.html").read_text()):
            for group, count in (
                ("stages", 1),
                ("tracks", len(STAGES)),
                ("labs", len(TRACKS)),
            ):
                with self.subTest(group=group):
                    self.assertEqual(
                        markup.count(f'<ul class="cap-{group}" role="list">'), count
                    )
                    self.assertEqual(markup.count(f'<ul class="cap-{group}"'), count)
        self.assertEqual(graph.count('<details class="cap-stage"'), len(STAGES))
        self.assertEqual(graph.count('<details class="cap-track"'), len(TRACKS))
        by_number = {
            int(Path(name).stem.split("_")[0]): name
            for name in self.names
            if name.startswith("lessons/")
        }
        self.assertEqual(
            re.findall(r'<a class="cap-leaf" href="([^"]+)">', graph),
            [by_number[number] for number in learning_order()],
        )
        self.assertIn(
            'href="capabilities.html"', (self.unpacked / "index.html").read_text()
        )

    def test_news_labs_run_from_the_extracted_zip_without_market_snapshots(self):
        for number in (221, 222, 223):
            with self.subTest(number=number):
                (path,) = (self.unpacked / "examples").glob(f"{number}_*.py")
                csv = Path(self.tmp.name) / f"news-{number}.csv"
                result = subprocess.run(
                    [sys.executable, str(path), "--csv", str(csv)],
                    cwd=self.unpacked,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=20,
                )
                self.assertIn("Original synthetic teaching data", result.stdout)
                rows = pd.read_csv(csv)
                self.assertEqual(rows["Scenario"].unique().tolist(), [SCENARIO])
                self.assertNotIn("Captured UTC", rows)
                if number == 222:
                    self.assertEqual(
                        rows.loc[:3, "Tone"].tolist(),
                        ["positive", "negative", "mixed", "ambiguous"],
                    )
                if number == 223:
                    self.assertEqual(rows.loc[0, "Scored coverage %"], 40)
                    self.assertEqual(rows.loc[0, "Mean tone"], 0)
        result = subprocess.run(
            [
                sys.executable,
                str(self.unpacked / "examples/llm_news_trading.py"),
                "--practice",
            ],
            cwd=self.unpacked,
            capture_output=True,
            text=True,
            check=True,
            timeout=20,
        )
        self.assertIn(
            "Synthetic classroom labels; no LLM or market request", result.stdout
        )
        self.assertIn("conditional paper buy", result.stdout)
        for page in (
            ROOT / "lessons/223_news_snapshot.html",
            self.unpacked / "lessons/223_news_snapshot.html",
        ):
            self.assertIn("../docs/llm-news-trading.md", page.read_text())

    def test_all_packaged_links_and_fragments_resolve_inside_the_archive(self):
        pages = {}
        for page in self.unpacked.rglob("*.html"):
            parser = Links()
            parser.feed(page.read_text())
            pages[page] = parser
        self.assertEqual(len(pages), 260)
        self.assertIn(
            "fx_hedge_audit.html",
            pages[self.unpacked / "student_edition/fx_performance.html"].targets,
        )
        self.assertIn(
            "daily_reset_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "settlement_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "parity_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "revenue_vintage_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "feature_selection_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "universe_audit.html",
            pages[self.unpacked / "student_edition/trading_path.html"].targets,
        )
        self.assertIn(
            "student_edition/twr_audit.html",
            pages[self.unpacked / "index.html"].targets,
        )
        self.assertIn(
            "twr_audit.html",
            pages[self.unpacked / "student_edition/fx_performance.html"].targets,
        )
        self.assertIn(
            "student_edition/fx_performance.html",
            pages[self.unpacked / "index.html"].targets,
        )
        self.assertIn(
            "student_edition/trading_path.html",
            pages[self.unpacked / "index.html"].targets,
        )
        self.assertIn(
            "trading_path.html",
            pages[self.unpacked / "student_edition/workbook.html"].targets,
        )
        for page, parser in pages.items():
            if page.parent == self.unpacked / "lessons":
                self.assertNotIn("run", parser.ids, page.name)
            for target in parser.targets:
                url = urlsplit(target)
                if url.scheme or url.netloc:
                    continue
                dest = (page.parent / url.path).resolve() if url.path else page
                self.assertTrue(
                    dest.is_relative_to(self.unpacked.resolve()) and dest.is_file(),
                    (page, target),
                )
                if url.fragment:
                    self.assertIn(url.fragment, pages[dest].ids, (page, target))

    def test_dividend_entitlement_and_fx_revaluation_stay_separate_in_extracted_course(
        self,
    ):
        case = subprocess.run(
            [sys.executable, "examples/12_fx_translation.py", "--dividend-fx-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Stronger won at payment[^\n]*1\.0000\s+1\.1200\s+0\.1200"
        )
        self.assertRegex(
            case.stdout, r"Weaker won at payment[^\n]*1\.0000\s+0\.8750\s+-0\.1250"
        )
        self.assertRegex(
            case.stdout, r"Missing FX at payment[^\n]*1400[^\n]*1\.0000\s+NaN\s+NaN"
        )

    def test_dividend_timing_reconciles_across_quarters_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/06_cash_distributions.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"2025Q1\s+0\s+60\s+0\s+60")
        self.assertRegex(case.stdout, r"2025Q2\s+60\s+40\s+80\s+20")
        self.assertRegex(case.stdout, r"2025Q3\s+20\s+0\s+20\s+0")

    def test_cash_inclusive_dividend_return_exports_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "dividends.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/02_prices_and_dividends.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Date")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertEqual(rows.at["2025-03-19", "Cash-inclusive return %"], 0)
        self.assertTrue(pd.isna(rows.at["2025-03-20", "Cash-inclusive return %"]))

    def test_operating_income_bridge_reconciles_in_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "margins.csv"
            subprocess.run(
                [sys.executable, "examples/25_profit_margins.py", "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Fiscal end")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        row = rows.loc["2022-06-30"]
        self.assertAlmostEqual(
            row["Sales effect USD bn"] + row["Margin effect USD bn"], -1
        )
        self.assertTrue(pd.isna(rows.at["2024-06-30", "Op income change USD bn"]))

    def test_start_weight_stress_attribution_exports_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "stress.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/93_stress_attribution.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export)
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertNotEqual(
            rows["Stress date"].iloc[0], rows["Equal-weight worst date"].iloc[0]
        )
        self.assertAlmostEqual(
            rows["Contribution pp"].sum(), rows["Portfolio return %"].iloc[0]
        )
        self.assertAlmostEqual(rows["Cash weight %"].iloc[0], 20)

    def test_hedge_reversal_diagnostics_export_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "hedge.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/70_hedge_validation.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Period")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertAlmostEqual(rows.at["Holdout", "Residual beta"], -2)
        self.assertAlmostEqual(rows.at["Holdout", "Variance removed %"], -300)

    def test_fund_overlap_bounds_export_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "overlap.csv"
            subprocess.run(
                [sys.executable, "examples/40_fund_overlap.py", "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export)
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertAlmostEqual(rows["Documented overlap %"].iloc[0], 30)
        self.assertAlmostEqual(rows["Conditional max overlap %"].iloc[0], 80)

    def test_disjoint_fund_overlap_exports_a_summary_from_edited_student_input(self):
        relative = Path("samples/40_fund_overlap.json")
        tape = json.loads((self.unpacked / relative).read_text())
        tape["rows"] = [["X", 0.60, None], ["Z", None, 0.70]]
        with TemporaryDirectory() as folder:
            edited, export = (
                Path(folder) / name for name in ("disjoint.json", "overlap.csv")
            )
            edited.write_text(json.dumps(tape))
            proc = subprocess.run(
                [
                    sys.executable,
                    "examples/40_fund_overlap.py",
                    "--input",
                    str(edited),
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export)
        self.assertIn("Summary: no jointly disclosed holdings", proc.stdout)
        self.assertEqual(len(rows), 1)
        row = rows.iloc[0]
        self.assertEqual(row["Source mode"], "Local experiment")
        self.assertEqual(row["Parent source"], PROVIDER)
        self.assertTrue(pd.isna(row["Symbol"]))
        self.assertAlmostEqual(row["SPY disclosed %"], 60)
        self.assertAlmostEqual(row["QQQ disclosed %"], 70)
        self.assertEqual(row["Documented overlap %"], 0)
        self.assertAlmostEqual(row["Conditional max overlap %"], 70)

    def test_underwater_open_and_completed_ages_export_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "duration.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/57_underwater_duration.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Asset")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertEqual(rows.at["SPY", "Current spell"], 2)
        self.assertEqual(rows.at["SPY", "Longest recovered spell"], 1)
        self.assertEqual(rows.at["SPY", "Current status"], "Open at sample end")

    def test_target_distance_bridge_reconciles_in_the_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "targets.csv"
            subprocess.run(
                [sys.executable, "examples/35_target_range.py", "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index(["Snapshot date", "Statistic"])
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        row = rows.loc[("2025-02-10", "median")]
        self.assertAlmostEqual(
            row["Distance change pp"], row["Quote effect pp"] + row["Target effect pp"]
        )
        self.assertLess(row["Distance change pp"], 0)
        self.assertGreater(row["Target effect pp"], 0)

    def test_exact_tail_mass_is_exported_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "tail.csv"
            subprocess.run(
                [sys.executable, "examples/55_tail_losses.py", "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Asset")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertEqual(rows.at["SPY", "Exact tail mass (days)"], 1.5)
        self.assertAlmostEqual(
            rows.at["SPY", "Exact ES 5% tail %"], (12.5 + 0.5 * 6.25) / 1.5
        )

    def test_singleton_sales_estimate_is_not_zero_dispersion_in_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "sales.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/30_sales_estimates.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Horizon")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertTrue(pd.isna(rows.at["+1q", "Range / avg %"]))
        self.assertEqual(rows.at["0y", "Range / avg %"], 0)

    def test_paired_iv_normalizes_strike_and_rejects_aliased_duplicate_in_extracted_course(
        self,
    ):
        data = json.loads((self.unpacked / "samples/180_paired_iv.json").read_text())
        strike = data["columns"].index("strike")
        first = data["rows"][0]
        exact = float(first[strike])
        first[strike] = format(exact, ".12f")
        with TemporaryDirectory() as folder:
            edited, export = Path(folder) / "mixed.json", Path(folder) / "paired.csv"
            edited.write_text(json.dumps(data))
            cmd = [sys.executable, "examples/180_paired_iv.py", "--input", str(edited)]
            subprocess.run(
                [*cmd, "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            paired = pd.read_csv(export)
            self.assertEqual(int(paired["strike"].eq(exact).sum()), 1)
            repeat = first.copy()
            repeat[strike] = exact
            data["rows"].append(repeat)
            edited.write_text(json.dumps(data))
            proc = subprocess.run(
                cmd, cwd=self.unpacked, capture_output=True, text=True, timeout=15
            )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate contract key after strike normalization", proc.stderr)

    def test_option_interest_case_has_identical_snapshots_in_extracted_course(self):
        run = subprocess.run(
            [sys.executable, "examples/179_option_activity.py", "--interest-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(run.stdout, r"Fewest both-open\s+10\s+0\s+30\s+40\s+100\s+110")
        self.assertRegex(run.stdout, r"Most both-open\s+25\s+15\s+0\s+40\s+100\s+110")

    def test_option_aggregation_rejects_duplicate_contract_in_extracted_course(self):
        original = self.unpacked / "samples/179_option_activity.json"
        modified = json.loads(original.read_text())
        modified["rows"].append(modified["rows"][0])
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "duplicate.json"
            edited.write_text(json.dumps(modified))
            proc = subprocess.run(
                [
                    sys.executable,
                    "examples/179_option_activity.py",
                    "--input",
                    str(edited),
                ],
                cwd=self.unpacked,
                capture_output=True,
                text=True,
                timeout=15,
            )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate contract key", proc.stderr)

    def test_variance_case_detects_an_absent_observation_in_extracted_course(self):
        original = self.unpacked / "samples/78_vkospi_forward_variance.json"
        modified = json.loads(original.read_text())
        date_col, record_col = (
            modified["columns"].index(name) for name in ("Date", "Record")
        )
        modified["rows"] = [
            row
            for row in modified["rows"]
            if (row[date_col], row[record_col]) != ("2024-06-04", "observation")
        ]
        with TemporaryDirectory() as folder:
            edited, export = Path(folder) / "edited.json", Path(folder) / "variance.csv"
            edited.write_text(json.dumps(modified))
            subprocess.run(
                [
                    sys.executable,
                    "examples/78_vkospi_forward_variance.py",
                    "--input",
                    str(edited),
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            frame = pd.read_csv(export).set_index("Origin")
            row = frame.loc["2024-06-03"]
            closed_expiry = frame.loc["2024-06-07"]
        self.assertEqual(closed_expiry["Expiry"], "2024-07-07")
        self.assertEqual(closed_expiry["Status"], "expiry not a scheduled session")
        self.assertTrue(pd.isna(closed_expiry["Realized var pt²"]))
        self.assertEqual(row["Source mode"], "Local experiment")
        self.assertEqual(row["Implied var pt²"], 400)
        self.assertEqual(row["Status"], "missing expected close")
        self.assertTrue(pd.isna(row["Realized var pt²"]))

    def test_quote_depth_case_reports_partial_fill_in_extracted_course(self):
        run = subprocess.run(
            [sys.executable, "examples/178_option_spreads.py", "--depth-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            run.stdout, r"At top\s+4\.90\s+5\.10\s+10\s+10\s+0\s+5\.10\s+5100"
        )
        self.assertRegex(
            run.stdout,
            r"Sweep within limit\s+4\.90\s+5\.10\s+10\s+10\s+0\s+5\.24\s+5240",
        )
        self.assertRegex(
            run.stdout,
            r"Insufficient within limit\s+4\.90\s+5\.10\s+10\s+5\s+5\s+5\.18\s+2590",
        )

    def test_spread_case_withholds_unavailable_quote_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "spreads.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/178_option_spreads.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("strike")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertEqual(rows.at[105, "Quote time status"], "Side not yet available")
        self.assertTrue(pd.isna(rows.at[105, "Spread / mid %"]))
        self.assertEqual(rows["Usable quote"].sum(), 1)

    def test_surprise_case_excludes_post_cutoff_consensus_from_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "surprise.csv"
            subprocess.run(
                [
                    sys.executable,
                    "examples/33_earnings_surprises.py",
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Quarter")
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertAlmostEqual(rows.at["2024-09-30", "epsEstimate"], 1.8)
        self.assertTrue(pd.isna(rows.at["2025-03-31", "EPS surprise"]))

    def test_ridge_duplicate_feature_changes_shrinkage_in_extracted_course(self):
        run = subprocess.run(
            [sys.executable, "examples/132_ridge_returns.py", "--duplicate-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            run.stdout, r"One feature\s+4\s+1\.0000\s+NaN\s+1\.0000[^\n]*1\.0000"
        )
        self.assertRegex(
            run.stdout, r"Two copies, same alpha\s+4\s+0\.6667\s+0\.6667[^\n]*0\.4444"
        )
        self.assertRegex(
            run.stdout,
            r"Two copies, matched penalty\s+8\s+0\.5000\s+0\.5000[^\n]*1\.0000",
        )

    def test_ridge_case_exports_paired_intervals_from_the_extracted_course(self):
        with TemporaryDirectory() as folder:
            export = Path(folder) / "ridge.csv"
            subprocess.run(
                [sys.executable, "examples/132_ridge_returns.py", "--csv", str(export)],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            rows = pd.read_csv(export).set_index("Forecast")
        baselines = rows.loc[["Zero", "Training mean"]]
        self.assertEqual(set(rows["Source mode"]), {PROVIDER})
        self.assertTrue((baselines["Gain 95% low pp²"] <= 0).all())
        self.assertTrue((baselines["Gain 95% high pp²"] >= 0).all())
        self.assertEqual(
            set(baselines["Paired comparison"]), {"Inconclusive (includes zero)"}
        )
        lesson = (self.unpacked / "lessons/132_ridge_returns.html").read_text()
        self.assertIn("circular block-bootstrap interval", lesson)

    def test_calibration_resolution_case_in_extracted_course(self):
        case = subprocess.run(
            [
                sys.executable,
                "examples/133_direction_calibration.py",
                "--resolution-case",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Constant 50%\s+1\s+0\.0000\s+0\.2500\s+0\.0000")
        self.assertRegex(
            case.stdout, r"Separated 25% / 75%\s+2\s+0\.0000\s+0\.1875\s+0\.0625"
        )

    def test_forecast_decision_case_in_extracted_course(self):
        case = subprocess.run(
            [
                sys.executable,
                "examples/137_forecast_target_audit.py",
                "--decision-case",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("strict hurdle: 10.005 bp", case.stdout)
        self.assertRegex(
            case.stdout, r"Forecast A\s+8\.888\s+1\s+1\s+4\.000\s+9\.802\s+9994\.118"
        )
        self.assertRegex(
            case.stdout, r"Forecast B\s+44\.982\s+1\s+1\s+25\.000\s+9\.712\s+10014\.538"
        )

    def test_attribution_reweight_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/72_tail_contributions.py", "--reweight-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"More TLT\s+59\.00\s+0\.00\s+100\.00\s+0\.00\s+6\.15\s+6\.15"
        )
        self.assertRegex(
            case.stdout, r"Baseline\s+60\.00\s+50\.00\s+50\.00\s+3\.00\s+3\.00\s+6\.00"
        )
        self.assertRegex(
            case.stdout, r"More SPY\s+61\.00\s+100\.00\s+0\.00\s+6\.10\s+0\.00\s+6\.10"
        )

    def test_filtered_tail_scale_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/73_filtered_tail.py", "--scale-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("illustrative 30% tail", case.stdout)
        self.assertRegex(case.stdout, r"Raw\s+4\.000\s+4\.667\s+66\.667\s+33\.333")
        self.assertRegex(
            case.stdout, r"Filtered at 1%\s+2\.000\s+6\.000\s+33\.333\s+66\.667"
        )
        self.assertRegex(
            case.stdout, r"Filtered at 2%\s+4\.000\s+12\.000\s+33\.333\s+66\.667"
        )

    def test_condor_upper_tail_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/184_credit_iron_condor.py", "--wing-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"1\.10\s+-190\.00\s+110\.00\s+-90\.00\s+96\.90\s+103\.10"
        )
        self.assertRegex(
            case.stdout,
            r"2\.00\s+-100\.00\s+200\.00\s+0\.00\s+96\.00\s+At or above 104\.00",
        )
        self.assertRegex(
            case.stdout, r"2\.40\s+-60\.00\s+240\.00\s+40\.00\s+95\.60\s+None"
        )

    def test_joint_tail_score_attribution_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/75_joint_tail_score.py", "--attribution-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Neither breaches\s+19\s+-0\.57213\s+-0\.54353")
        self.assertRegex(case.stdout, r"One breaches\s+0\s+n/a\s+0\.00000")
        self.assertRegex(case.stdout, r"Both breach\s+1\s+22\.76120\s+1\.13806")
        self.assertRegex(case.stdout, r"All dates\s+20\s+0\.59453\s+0\.59453")

    def test_kospi_range_path_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/77_kospi_realized_range.py", "--path-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Between-session jumps\s+16\.206\s+0\.000\s+16\.206"
        )
        self.assertRegex(case.stdout, r"Intraday swings\s+0\.000\s+9\.534\s+-9\.534")

    def test_adjusted_price_basis_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/125_execution_labels.py", "--basis-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"1\.000\s+408\.163\s+-196\.078\s+204\.082\s+408\.163"
        )
        self.assertRegex(
            case.stdout, r"0\.800\s+408\.163\s+-196\.078\s+204\.082\s+3010\.204"
        )

    def test_conditional_breach_adjacency_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/74_breach_clusters.py", "--adjacency-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Spaced\s+20\s+4\s+0\s+2380\s+4845\s+49\.123\s+100\.000"
        )
        self.assertRegex(
            case.stdout, r"Bunched\s+20\s+4\s+3\s+17\s+4845\s+0\.351\s+0\.351"
        )

    def test_daily_entry_and_cash_benchmark_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(152)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--benchmark-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Rule\s+2\s+2\s+1\s+9893\.3\d+\s+-1\.067\s+9\.691"
        )
        self.assertRegex(
            case.stdout, r"Daily entry\s+3\s+3\s+2\s+8924\.2\d+\s+-10\.758\s+0\.000"
        )
        self.assertRegex(case.stdout, r"Cash\s+0\s+0\s+0\s+10000\.000\s+0\.000")

    def test_branch_account_counterfactual_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(150)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--branch-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Breakout\s+107\s+-1080\.165\s+97\s+-979\.215")
        self.assertIn("Combined less booked reversion USD: 8919.835", case.stdout)
        self.assertIn("Breakout-only ending USD: 9020.785", case.stdout)
        self.assertIn("Replay less subtraction USD: 100.950", case.stdout)

    def test_shifted_channel_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(146)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--channel-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Closes at ceiling\s+105\s+100\s+100\.00\s+105\.00\s+Cash\s+False",
        )
        self.assertRegex(
            case.stdout, r"Closes above\s+105\s+103\s+100\.00\s+105\.00\s+Enter\s+False"
        )

    def test_nested_momentum_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(149)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--horizon-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Recent gain overcomes loss\s+-10\.000\s+20\.000\s+8\.000\s+Enter",
        )
        self.assertRegex(
            case.stdout,
            r"Same recent gain falls short\s+-20\.000\s+20\.000\s+-4\.000\s+Cash",
        )
        self.assertRegex(
            case.stdout,
            r"Exactly flat long horizon\s+-20\.000\s+25\.000\s+0\.000\s+Cash",
        )

    def test_narrow_range_confirmation_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(148)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--confirmation-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Touches at close\s+2025-01-14\s+2025-01-15\s+2025-01-16\s+Cash",
        )
        self.assertRegex(
            case.stdout, r"Confirms at close.*Enter\s+3\.000\s+1\.942\s+-0\.952\s+95"
        )

    def test_matched_trend_filter_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(144)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--trend-filter-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Above average\s+-3\.000\s+\d+\.\d+\s+101\s+101\s+192\.102\s+192\.102",
        )
        self.assertRegex(
            case.stdout,
            r"Below average\s+-3\.000\s+-\d+\.\d+\s+0\s+101\s+0\.000\s+192\.102",
        )

    def test_failed_breakdown_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(143)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--reclaim-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Touch only\s+100\.00\s+0\.00\s+1\.00\s+Cash")
        self.assertRegex(case.stdout, r"Closes below\s+100\.00\s+2\.00\s+-1\.00\s+Cash")
        self.assertRegex(
            case.stdout,
            r"Reclaims, fills\s+100\.00\s+2\.00\s+0\.00\s+Enter\s+102\.00\s+101\.00\s+97\s+97",
        )
        self.assertRegex(
            case.stdout,
            r"Reclaims, gaps above\s+100\.00\s+2\.00\s+0\.00\s+Enter\s+102\.00\s+103\.00\s+97\s+0",
        )

    def test_validation_gate_tie_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(132)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--gate-tie-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"48\.00\s+3\s+0\s+10000\.00\s+True\s+97")
        self.assertRegex(case.stdout, r"52\.00\s+2\s+0\s+10000\.00\s+False\s+0")
        self.assertRegex(case.stdout, r"56\.00\s+1\s+0\s+10000\.00\s+False\s+0")

    def test_overlapping_streak_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(138)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--streak-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"2025-01-10\s+2025-01-13\s+3\.000\s+Enter\s+\d+\s+-\d+\.\d+\s+Enter",
        )
        self.assertRegex(
            case.stdout,
            r"2025-01-13\s+2025-01-14\s+3\.000\s+Enter\s+\d+\s+\d+\.\d+\s+Cash\s+0\s+0\.000",
        )
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(138)}_*.html")
        self.assertIn("first-only", page.read_text())

    def test_matched_gate_sizing_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(134)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--sizing-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"1\s+60\.000\s+True\s+50\.000\s+48\s+97")
        self.assertRegex(case.stdout, r"3\s+60\.000\s+True\s+50\.000\s+0\s+0")
        self.assertRegex(case.stdout, r"4\s+50\.000\s+False\s+0\.000\s+0\s+0")
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(134)}_*.html")
        self.assertIn("<mfrac>", page.read_text())

    def test_weighted_ridge_scale_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(133)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--weight-scale-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Unit weights\s+4\.000\s+25\.000\s+6\.250\s+13\.793\s+True"
        )
        self.assertRegex(
            case.stdout,
            r"Quarter weights\s+1\.000\s+25\.000\s+25\.000\s+3\.846\s+False",
        )
        self.assertRegex(
            case.stdout,
            r"Quarter weights and alpha\s+1\.000\s+6\.250\s+6\.250\s+13\.793\s+True",
        )
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(133)}_*.html")
        self.assertIn("<mfrac>", page.read_text())

    def test_rolling_replay_calendar_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(131)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--calendar-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Wednesday closed\s+Dates match")
        self.assertRegex(
            case.stdout, r"Wednesday scheduled\s+Refused.*1 missing: 2025-01-08"
        )

    def test_state_payoff_sensitivity_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(129)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--state-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"All observations\s+4\s+15\.000\s+True")
        self.assertRegex(case.stdout, r"Omit session 1\s+3\s+23\.333\s+True")
        self.assertRegex(case.stdout, r"Omit session 4\s+3\s+-10\.000\s+False")
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(129)}_*.html")
        self.assertIn("<mfrac>", page.read_text())

    def test_isolation_shift_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(128)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--shift-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("Training: 1/10 vetoed", case.stdout)
        self.assertIn("Later with frozen cutoff: 6/10 vetoed", case.stdout)
        self.assertIn(
            "Later with retrospective quota (not tradable): 1/10 vetoed", case.stdout
        )
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(128)}_*.html")
        self.assertIn("<mtable>", page.read_text())

    def test_residual_quantile_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(126)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--buffer-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"90\.000\s+12\s+15\s+50\s+-35\s+100\.000")
        self.assertRegex(case.stdout, r"95\.000\s+12\s+15\s+90\s+-75\s+88\.230")
        (page,) = (self.unpacked / "lessons").glob(f"{new_id(126)}_*.html")
        self.assertIn("<mfrac>", page.read_text())

    def test_payoff_break_even_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/150_payoff_asymmetry.py", "--payoff-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("strict gross hurdle 10.005 bp", case.stdout)
        self.assertRegex(
            case.stdout,
            r"Original gain\s+75\.000\s+40\s+-60\s+70\.005\s+15\.000\s+True",
        )
        self.assertRegex(
            case.stdout, r"Half gain\s+75\.000\s+20\s+-60\s+87\.506\s+0\.000\s+False"
        )
        page = (self.unpacked / "lessons/150_payoff_asymmetry.html").read_text()
        self.assertIn("<mfrac>", page)

    def test_margin_ranking_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/149_calibrated_margin.py", "--ranking-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Original\s+50\.0000\s+0\.6667\s+0\.2242\s+4, 5, 6"
        )
        self.assertRegex(
            case.stdout, r"Rescaled, same cutoff\s+50\.0000\s+0\.6667\s+0\.2607\s+6\b"
        )
        self.assertRegex(
            case.stdout,
            r"Rescaled, equivalent cutoff\s+30\.0000\s+0\.6667\s+0\.2607\s+4, 5, 6",
        )
        page = (self.unpacked / "lessons/149_calibrated_margin.html").read_text()
        self.assertIn("<mfrac>", page)
        self.assertIn("strictly increasing", page)

    def test_boosting_stage_case_in_extracted_course(self):
        (file,) = self.unpacked.glob(f"examples/{new_id(118)}_*.py")
        case = subprocess.run(
            [sys.executable, str(file), "--stage-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("First high-group order: stage 35", case.stdout)
        self.assertRegex(case.stdout, r"30\s+4\.175\s+9\.825\s+False\s+False")
        self.assertRegex(case.stdout, r"60\s+3\.345\s+10\.655\s+False\s+True")

    def test_earnings_case_withholds_gap_if_scheduled_bar_is_absent(self):
        original = self.unpacked / "samples/44_earnings_reaction.json"
        modified = json.loads(original.read_text())
        day_column = modified["columns"].index("Date")
        modified["rows"] = [
            row for row in modified["rows"] if row[day_column] != "2025-12-01"
        ]
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "no-monday.json"
            edited.write_text(json.dumps(modified))
            proc = subprocess.run(
                [
                    sys.executable,
                    "examples/44_earnings_reaction.py",
                    "--input",
                    str(edited),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
        self.assertIn("Local experiment", proc.stdout)
        self.assertIn("Missing scheduled opening row", proc.stdout)
        self.assertIn("2025-12-01", proc.stdout)

    def test_earnings_case_withholds_gap_on_equal_release_and_close_timestamps(self):
        original = self.unpacked / "samples/44_earnings_reaction.json"
        edited = json.loads(original.read_text())
        day = edited["columns"].index("Date")
        event = edited["columns"].index("Event time")
        for row in edited["rows"]:
            if row[day] == "2025-11-28":
                row[event] = "2025-11-28T18:00:00Z"
        with TemporaryDirectory() as folder:
            data, export = Path(folder) / "equal-time.json", Path(folder) / "gap.csv"
            data.write_text(json.dumps(edited))
            subprocess.run(
                [
                    sys.executable,
                    "examples/44_earnings_reaction.py",
                    "--input",
                    str(data),
                    "--csv",
                    str(export),
                ],
                cwd=self.unpacked,
                check=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
            row = pd.read_csv(export).set_index("Date").loc["2025-11-28"]
        self.assertEqual(row["Gap status"], "Release/close order unresolved")
        self.assertFalse(pd.isna(row["EPS surprise %"]))
        self.assertTrue(
            row[["MSFT gap %", "QQQ gap %", "Relative gap pp"]].isna().all()
        )

    def test_fx_case_runs_from_the_extracted_course(self):
        proc = subprocess.run(
            [sys.executable, "student_edition/fx_performance.py", "--csv", "fx.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("Original synthetic teaching data", proc.stdout)
        self.assertIn("-0.15 percentage points", proc.stdout)
        self.assertIn(
            "krw_per_usd_available_utc", (self.unpacked / "fx.csv").read_text()
        )

    def test_fixed_notional_hedge_reconciles_and_refuses_a_late_fixing(self):
        cmd = [sys.executable, "student_edition/fx_hedge_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        text = subprocess.run(cmd, **opts).stdout
        for expected in [
            "Unhedged return: -1.00%",
            "Hedged return: +8.00%",
            "Forward settlement (KRW): +11,700.00",
            "Unhedged USD at maturity: +10.00",
            "Asset change at initial spot (KRW): +13,000.00",
            "Forward-rate difference (KRW): -1,300.00",
            "FX on remaining USD (KRW): -1,300.00",
            "Hedged profit (KRW): +10,400.00",
        ]:
            self.assertIn(expected, text)
        source = self.unpacked / "student_edition/fx_hedge_case.json"
        tape = json.loads(source.read_text())
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "hedge.json"

            def replay():
                edited.write_text(json.dumps(tape))
                return subprocess.run(cmd + ["--input", str(edited)], **opts).stdout

            tape["notional_usd_sold"] = "0"
            self.assertIn("Hedged return: -1.00%", replay())
            tape["fixing"]["available_utc"] = "2025-02-03T21:05:01Z"
            late = replay()
            self.assertIn("Pending: exact maturity fixing", late)
            self.assertNotIn("Hedged return:", late)
            tape["fixing"] = None
            self.assertEqual(replay(), late)

    def test_daily_reset_audit_separates_compounding_from_cost_in_extracted_course(
        self,
    ):
        cmd = [sys.executable, "student_edition/daily_reset_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        rows = subprocess.run(cmd, **opts).stdout
        self.assertIn(
            "round trip | +2x | +0.0000% | +0.0000% | -1.8182% | -1.9163%", rows
        )
        self.assertIn(
            "round trip | -2x | +0.0000% | +0.0000% | -5.4545% | -5.5491%", rows
        )
        self.assertIn(
            "Two gains in a row | +2x | +21.0000% | +42.0000% | +44.0000%", rows
        )
        source = self.unpacked / "student_edition/daily_reset_cases.json"
        tape = json.loads(source.read_text())
        tape["cost_bps_per_session"] = "0"
        tape["cases"].append({"name": "Severe drop", "benchmark_closes": ["100", "50"]})
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "edited.json"
            edited.write_text(json.dumps(tape))
            changed = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
        self.assertIn(
            "round trip | +2x | +0.0000% | +0.0000% | -1.8182% | -1.8182%", changed
        )
        self.assertIn(
            "round trip | -2x | +0.0000% | +0.0000% | -5.4545% | -5.4545%", changed
        )
        self.assertIn(
            "Severe drop | +2x | Withheld: nonpositive daily factor on session 1",
            changed,
        )

    def test_settlement_uses_official_mark_and_the_contract_rule_at_cutoff(self):
        cmd = [sys.executable, "student_edition/settlement_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        lines = subprocess.run(cmd, **opts).stdout.splitlines()
        self.assertTrue(
            lines[2].endswith("DEMO-AM | AM opening SOQ | 4980.00 | USD 0.00")
        )
        self.assertTrue(
            lines[3].endswith(
                "DEMO-PM | PM official close | Pending official mark | Unavailable"
            )
        )
        self.assertTrue(
            lines[5].endswith("DEMO-PM | PM official close | 5040.00 | USD 4000.00")
        )
        source = self.unpacked / "student_edition/settlement_cases.json"
        tape = json.loads(source.read_text())
        tape["marks"] = [
            m
            for m in tape["marks"]
            if m["kind"] != "official" or m["root"] != "DEMO-AM"
        ]
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "marks.json"
            edited.write_text(json.dumps(tape))
            changed = subprocess.run(
                cmd + ["--input", str(edited)], **opts
            ).stdout.splitlines()
            self.assertTrue(changed[2].endswith("Pending official mark | Unavailable"))
            self.assertTrue(changed[4].endswith("Pending official mark | Unavailable"))
            self.assertEqual(changed[5], lines[5])
            tape["marks"][-1]["rule"] = "AM opening SOQ"
            edited.write_text(json.dumps(tape))
            wrong_rule = subprocess.run(
                cmd + ["--input", str(edited)], **opts
            ).stdout.splitlines()
            self.assertTrue(
                wrong_rule[5].endswith("Pending official mark | Unavailable")
            )

    def test_call_convexity_uses_unequal_strikes_exact_bands_and_matched_quotes(self):
        cmd = [sys.executable, "student_edition/convexity_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        output = subprocess.run(cmd, **opts).stdout
        self.assertIn(
            "legs +2/-3/+1; midpoint -1.00; band [-2.50, +0.50]; POSSIBLE", output
        )
        self.assertIn("midpoint -1.60; band [-2.50, -0.70]; INCONSISTENT", output)
        tape = json.loads(
            (self.unpacked / "student_edition/convexity_cases.json").read_text()
        )
        base = tape["cases"][0]
        tape["cases"] = [json.loads(json.dumps(base)) for _ in range(4)]
        tape["cases"][0]["calls"][0]["ask"] = "11.95"
        tape["cases"][1]["calls"][1]["available_utc"] = "2025-02-07T16:00:01Z"
        tape["cases"][2]["calls"][0]["observed_utc"] = "2025-02-07T15:59:50Z"
        tape["cases"][3]["calls"][2]["settlement"] = "AM cash"
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "quotes.json"
            edited.write_text(json.dumps(tape))
            changed = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
        self.assertIn("band [-2.50, +0.00]; POSSIBLE", changed)
        self.assertIn("quote was not usable at the cutoff", changed)
        self.assertIn("quote observations too far apart", changed)
        self.assertIn("call contract terms do not match", changed)

    def test_european_parity_uses_quote_sides_and_withholds_stale_inputs(self):
        cmd = [sys.executable, "student_edition/parity_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        lines = subprocess.run(cmd, **opts).stdout.splitlines()
        self.assertIn("implied [101.0204, 104.0816]", lines[1])
        self.assertIn("midpoint gap +1.5510; OVERLAP; separation 0.0000", lines[1])
        self.assertIn("DISJOINT: investigate; separation 1.0204", lines[2])
        self.assertIn("withheld (call: stale observation)", lines[3])
        source = self.unpacked / "student_edition/parity_cases.json"
        tape = json.loads(source.read_text())
        tape["cases"][0]["call"]["available_utc"] = "2025-02-07T16:00:01Z"
        tape["cases"][1]["call"]["observed_utc"] = "2025-02-07T15:59:40Z"
        tape["cases"][2]["call"]["ask"] = "4"
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "quotes.json"
            edited.write_text(json.dumps(tape))
            changed = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
        self.assertIn("quote was not usable at the cutoff", changed)
        self.assertIn("quote observations too far apart", changed)
        self.assertIn("require positive, uncrossed quotes", changed)
        self.assertNotIn("midpoint gap", changed)

    def test_buyback_share_count_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/43_payout_funding.py", "--share-count-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(
            result, r"Lower issue price.*0\.00\s+5\.00\s+4\.00\s+1\.00\s+101\.00"
        )
        self.assertRegex(
            result, r"Higher issue price.*0\.00\s+2\.50\s+4\.00\s+-1\.50\s+98\.50"
        )

    def test_zero_cash_share_bridge_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/43_payout_funding.py", "--zero-cash-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"No issuance\s+100\.00\s+0\.00\s+4\.00\s+96\.00")
        self.assertRegex(
            case.stdout, r"Missing issue price\s+0\.00\s+NaN\s+4\.00\s+NaN"
        )
        self.assertRegex(case.stdout, r"Missing issue amount\s+NaN\s+NaN\s+4\.00\s+NaN")

    def test_contributor_eps_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/31_eps_vintages.py", "--contributor-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(
            result,
            r"3\s+3\s+2\s+\+4\.00\s+\+5\.00\s+\+1\.00\s+-1\.00\s+-0\.20\s+\+2\.20",
        )

    def test_fiscal_roll_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/19_valuations.py", "--fiscal-roll-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Earlier fiscal end: 2030-12-31", result)
        self.assertIn("Later fiscal end: 2031-12-31", result)
        self.assertIn("Earlier fixed P/E: 12.50", result)
        self.assertIn("Later fixed P/E: 12.50", result)
        self.assertIn("Price effect: 2.00\nFiscal roll: -8.25\nRevision: -1.25", result)

    def test_multiple_bridge_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/19_valuations.py", "--multiple-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(
            result, r"Higher EPS\s+20\.00\s+22\.00\s+15\.00\s+16\.50\s+10\.00\s+-17\.50"
        )
        self.assertRegex(
            result, r"Negative EPS.*22\.00\s+Withheld\s+Withheld\s+10\.00\s+Withheld"
        )

    def test_weekly_coverage_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/04_weekly_bars.py", "--coverage-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(result, r"2026-01-09.*400\.0\s+4\s+4\s+Complete dates")
        self.assertRegex(
            result, r"2026-01-16.*Withheld\s+4\s+5\s+Missing scheduled bar"
        )

    def test_quantile_risk_budget_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/151_quantile_sizing.py", "--risk-budget-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(result, r"At forecast.*46\s+100\.000\s+96\.554\s+No")
        self.assertRegex(result, r"Larger shock.*46\s+100\.000\s+234\.485\s+Yes")

    def test_bayes_duplicate_evidence_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/147_bayes_evidence.py", "--evidence-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(result, r"Single\s+52\.996\s+1\.127\s+No")
        self.assertRegex(result, r"Duplicate\s+55\.971\s+1\.271\s+Yes")

    def test_matched_window_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [
                sys.executable,
                "examples/18_research_scorecard.py",
                "--matched-window-case",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn(
            "Strategy: first source 2019; eligible from 2020 (warm-up)", result
        )
        self.assertIn(
            "Benchmark: first source 2022; eligible from 2022 (source coverage)", result
        )
        self.assertIn("Separate windows (not comparable)", result)
        self.assertIn("Strategy: 2020 to 2024, total +52.77%", result)
        self.assertIn(
            "Matched base 2022 at 100; first return through 2023; last valuation 2024",
            result,
        )
        self.assertIn("Strategy: matched total +6.09%, CAGR +3.00%", result)
        self.assertIn("Matched excess: -10.55 pp", result)

    def test_probability_budget_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/146_logistic_budget.py", "--budget-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(
            result, r"Cheaper open.*24\s+24\s+2449\.224\s+2401\.200\s+24\.012"
        )
        self.assertRegex(result, r"(?m)^\s*Above limit.*24\s+0.*2449\.224$")
        self.assertRegex(result, r"Below one share\s+50\.000\s+0\s+0")

    def test_model_veto_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/145_consensus_entry.py", "--veto-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertIn("Veto: 1/1 wins, total net USD 19.39", result)
        self.assertIn("Average: 2/3 wins, total net USD 38.77", result)

    def test_fee_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/138_ridge_cost_hurdle.py", "--fee-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(result, r"Base fees.*10\.005\s+Yes.*9\.690")
        self.assertRegex(result, r"Higher fees; same order.*10\.005\s+Yes.*-9\.729")
        self.assertRegex(result, r"Higher fees known.*30\.045\s+No\s+0")

    def test_weighted_vote_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/142_neighbor_vote.py", "--vote-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data | order only above 55%", result)
        self.assertRegex(result, r"Distance\s+35\s+5\s+100\.000\s+Yes")
        self.assertRegex(result, r"Equal\s+35\s+35\s+14\.286\s+No")

    def test_canary_gate_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/110_skip_month.py", "--canary-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("A | -0.895% | 18.83 | +0.200%", result)
        self.assertIn("12:4:2:1: Defensive | 40/30/20/10: Offensive", result)
        self.assertIn("Flat case: Defensive (exact zero)", result)
        self.assertIn("Missing endpoint: Withheld", result)

    def test_leaf_order_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/141_tree_leaf.py", "--leaf-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data | fee hurdle 10.005 bp", result)
        self.assertRegex(result, r"Below split\s+1\.000\s+0\.990\s+40\s+6\.000\s+No")
        self.assertRegex(
            result, r"Above split.*18\.000\s+Yes\s+102\.000\s+100\.000\s+97"
        )
        self.assertRegex(
            result, r"Above limit.*18\.000\s+Yes\s+102\.000\s+103\.000\s+0"
        )

    def test_lasso_duplicate_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/139_sparse_entry.py", "--duplicate-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data | fee hurdle 10.005 bp", result)
        self.assertRegex(
            result, r"A, B\s+8\.000\s+0\.000\s+0\.000\s+20\.000\s+20\.000\s+Yes"
        )
        self.assertRegex(
            result, r"B, A\s+0\.000\s+8\.000\s+0\.000\s+20\.000\s+4\.000\s+No"
        )

    def test_robust_outlier_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/140_robust_entry.py", "--outlier-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data | fee hurdle 10.005 bp", result)
        self.assertRegex(
            result, r"Outlier\s+Huber.*Yes\s+97\s+-194\.000\s+9\.603\s+-203\.603"
        )
        self.assertRegex(result, r"Outlier\s+OLS.*No\s+0")

    def test_first_touch_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/122_purged_labels.py", "--first-touch-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertIn(
            "Target then stop | 100/103/97/101 | ambiguous at bar 1 | target first at bar 1",
            result,
        )
        self.assertIn(
            "Stop then target | 100/103/97/101 | ambiguous at bar 1 | stop first at bar 1",
            result,
        )
        self.assertIn(
            "One touch at target | 100/102/99/101 | target first at bar 1 | target first at bar 1",
            result,
        )
        self.assertIn(
            "No touch by deadline | 100/101/99/100 | expired at bar 2 | expired at bar 2",
            result,
        )
        self.assertIn("Truncated no-touch | 100/101/99/100 | pending | pending", result)

    def test_sector_ic_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/116_rank_ic.py", "--sector-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        self.assertIn("Original synthetic teaching data", result)
        self.assertRegex(result, r"Pooled\s+6\s+0\.542857")
        self.assertRegex(result, r"Sector A\s+3\s+-1\.000000\s+-2\.000000")
        self.assertRegex(result, r"Sector B\s+3\s+-1\.000000\s+-2\.000000")

    def test_macro_vintages_do_not_rewrite_the_pre_revision_regime(self):
        cmd = [sys.executable, "student_edition/macro_vintage_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        original = subprocess.run(cmd, **opts).stdout
        known = [line for line in original.splitlines() if "As known:" in line]
        self.assertEqual(
            [line.split(": ")[-1] for line in known],
            ["Overheat", "Stagflation", "Overheat"],
        )
        self.assertIn(
            "GDP 2.20%: 2030-10-01 available 2031-01-30T13:30:00Z; base 2029-10-01",
            original,
        )
        self.assertIn("CPI 3.20%: 2030-12-01", original)
        self.assertIn(
            "2031-01-30T13:30:00Z | Latest vintage on the same dates (not a signal): Overheat",
            original,
        )
        tape = json.loads(
            (self.unpacked / "student_edition/macro_vintages.json").read_text()
        )
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "macro.json"
            tape["releases"][4]["level"] = "102.50"
            tape["releases"][-1]["level"] = "103.00"
            edited.write_text(json.dumps(tape))
            boundary = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
            self.assertIn("2031-02-27T13:30:00Z | As known: Reflection", boundary)
            tape["releases"][-1]["level"] = "103.20"
            edited.write_text(json.dumps(tape))
            revised = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
            self.assertEqual(
                [line for line in revised.splitlines() if "As known:" in line][:2],
                known[:2],
            )
            tape["releases"].pop(1)
            edited.write_text(json.dumps(tape))
            missing = subprocess.run(cmd + ["--input", str(edited)], **opts).stdout
            self.assertIn(
                "2031-01-30T13:30:00Z | Withheld: missing exact year-earlier period 2029-10-01",
                missing,
            )

    def test_revenue_vintages_use_availability_and_preserve_the_february_decision(self):
        cmd = [sys.executable, "student_edition/revenue_vintage_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        lines = subprocess.run(cmd, **opts).stdout.splitlines()
        self.assertTrue(lines[2].endswith("Unavailable | Unavailable"))
        self.assertTrue(lines[3].endswith("DEMO-2024-ORIGINAL | +10.00%"))
        self.assertTrue(lines[4].endswith("DEMO-2024-ORIGINAL | +10.00%"))
        self.assertTrue(lines[5].endswith("DEMO-2024-CORRECTION | -10.00%"))
        tape = (
            (self.unpacked / "student_edition/revenue_vintages.csv")
            .read_text()
            .splitlines()
        )
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "edited.csv"

            def replay(rows):
                edited.write_text("\n".join(rows) + "\n")
                return subprocess.run(
                    cmd + ["--input", str(edited)], **opts
                ).stdout.splitlines()

            before_correction = replay(tape[:-1])
            self.assertEqual(before_correction[:5], lines[:5])
            self.assertTrue(
                before_correction[5].endswith("DEMO-2024-ORIGINAL | +10.00%")
            )
            delayed = "2024-12-31,DEMO-DELAYED-OLDER,2025-02-14T13:00:00Z,2025-03-03T16:05:00Z,120"
            self.assertEqual(replay(tape + [delayed]), lines)
            no_prior = replay([tape[0], *tape[2:]])
            self.assertTrue(all(row.endswith("| Unavailable") for row in no_prior[2:]))

    def test_feature_selection_leakage_from_an_extracted_archive(self):
        cmd = [sys.executable, "student_edition/feature_selection_audit.py"]
        opts = dict(
            cwd=self.unpacked, check=True, capture_output=True, text=True, timeout=10
        )
        baseline = subprocess.run(cmd, **opts).stdout
        self.assertIn("Training correlations: A=+1.00, B=+0.50", baseline)
        self.assertIn("Full-tape correlations (leaked): A=-0.20, B=+0.80", baseline)
        self.assertIn(
            "Train-only: A; training slope +1.00, intercept +0.00; later MSE 4.00",
            baseline,
        )
        self.assertIn(
            "Hindsight (invalid): B; training slope +0.50, intercept +0.00; later MSE 0.25",
            baseline,
        )
        self.assertIn("Zero-forecast later MSE: 1.00", baseline)

        source = self.unpacked / "student_edition/feature_selection_case.csv"
        edited = pd.read_csv(source)
        after = edited["date"].gt("2025-01-08")
        edited.loc[after, "outcome"] *= -1
        with TemporaryDirectory() as folder:
            tape = Path(folder) / "flipped.csv"
            edited.to_csv(tape, index=False)
            changed = subprocess.run(cmd + ["--input", str(tape)], **opts).stdout
        self.assertIn(
            "Train-only: A; training slope +1.00, intercept +0.00; later MSE 0.00",
            changed,
        )
        self.assertIn("Hindsight (invalid): A", changed)
        clean_preds = next(
            line
            for line in baseline.splitlines()
            if line.startswith("Train-only predictions:")
        )
        self.assertIn(clean_preds, changed.splitlines())

    def test_universe_audit_respects_two_membership_clocks_and_requires_all_outcomes(
        self,
    ):
        cmd = [sys.executable, "student_edition/universe_audit.py"]
        opts = dict(cwd=self.unpacked, capture_output=True, text=True, timeout=10)
        baseline = subprocess.run(cmd, check=True, **opts)
        self.assertIn("Eligible at signal: A, B, C, D", baseline.stdout)
        self.assertIn("Point-in-time rank IC: -0.20", baseline.stdout)
        self.assertIn("Hindsight rank IC (invalid): +1.00", baseline.stdout)
        source = self.unpacked / "student_edition/universe_case.json"
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "universe.json"
            case = json.loads(source.read_text())
            last = case["membership_events"][-1]
            last["effective_utc"] = case["signal_utc"]
            last["known_utc"] = case["outcome_utc"]
            edited.write_text(json.dumps(case))
            retroactive = subprocess.run(
                cmd + ["--input", str(edited)], check=True, **opts
            )
            self.assertIn("Point-in-time rank IC: -0.20", retroactive.stdout)
            last["known_utc"] = case["signal_utc"]
            edited.write_text(json.dumps(case))
            timely = subprocess.run(cmd + ["--input", str(edited)], check=True, **opts)
            self.assertIn("Point-in-time rank IC: +1.00", timely.stdout)
            case = json.loads(source.read_text())
            del case["forward_returns"]["D"]
            edited.write_text(json.dumps(case))
            incomplete = subprocess.run(cmd + ["--input", str(edited)], **opts)
            self.assertEqual(incomplete.returncode, 2)
            self.assertIn(
                "Point-in-time rank IC withheld: missing or unusable outcome: D",
                incomplete.stderr,
            )
            self.assertEqual(incomplete.stdout, "")

    def test_frozen_selection_obeys_a_calendar_cutoff_in_the_extracted_course(self):
        subprocess.run(
            [
                sys.executable,
                "examples/124_frozen_selection.py",
                "--csv",
                "selection.csv",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        replay = pd.read_csv(self.unpacked / "selection.csv").set_index("Period")
        selection, holdout = replay.loc["Selection"], replay.loc["Untouched test"]
        self.assertEqual(selection["Selection cutoff"], "2024-06-30")
        self.assertEqual(selection["Selection cutoff"], holdout["Selection cutoff"])
        self.assertLessEqual(selection["End"], selection["Selection cutoff"])
        self.assertGreater(holdout["Start"], selection["Selection cutoff"])
        self.assertEqual(selection["Lookback"], holdout["Lookback"])

    def test_tail_overlap_reconciles_independence_reference_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/68_tail_dependence.py", "--csv", "overlap.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "overlap.csv").set_index("Asset")
        self.assertTrue(pd.isna(rows.at["SPY", "Independent joint days"]))
        peers = rows.drop("SPY")
        reference = peers["SPY tail days"] * peers["Unconditional %"] / 100
        pd.testing.assert_series_equal(
            peers["Independent joint days"], reference, check_names=False
        )
        pd.testing.assert_series_equal(
            peers["Joint vs independent"],
            peers["Joint days"] / reference,
            check_names=False,
        )

    def test_minimum_variance_cap_reconciles_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/91_min_variance.py", "--csv", "min-risk.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "min-risk.csv").set_index("Model")
        capped = rows.loc["Capped long only"]
        self.assertAlmostEqual(capped["SPY %"] + capped["TLT %"], 100)
        self.assertLessEqual(max(capped["SPY %"], capped["TLT %"]), 70 + 1e-9)
        self.assertGreaterEqual(capped["Vol vs long only pp"], -1e-9)
        self.assertAlmostEqual(
            capped["Vol vs long only pp"],
            capped["Vol %"] - rows.at["Long only", "Vol %"],
        )

    def test_rebalancing_wealth_gap_reconciles_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/85_rebalance_paths.py", "--csv", "mix.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "mix.csv")
        gap = rows["Constant mix"] - rows["Buy and hold"]
        explained = (
            rows["Cumulative allocation effect"] + rows["Cumulative compounding effect"]
        )
        np.testing.assert_allclose(rows["Mix minus hold"], gap, atol=1e-9)
        np.testing.assert_allclose(rows["Mix minus hold"], explained, atol=1e-9)

    def test_inverse_volatility_weights_and_risk_shares_reconcile_in_extracted_course(
        self,
    ):
        subprocess.run(
            [
                sys.executable,
                "examples/86_inverse_vol_weights.py",
                "--csv",
                "inv-vol.csv",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "inv-vol.csv")
        risk = rows["Inverse-vol risk share %"]
        self.assertAlmostEqual(rows["Inverse vol %"].sum(), 100)
        self.assertAlmostEqual(risk.sum(), 100)
        self.assertAlmostEqual(rows["Equal-dollar risk share %"].sum(), 100)
        self.assertGreater((risk - 25).abs().max(), 0.1)

    def test_ulcer_index_reconciles_depth_and_persistence_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/58_ulcer_index.py", "--csv", "ulcer.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "ulcer.csv")
        rate = rows["Underwater marks"] / rows["Observed marks"]
        pd.testing.assert_series_equal(
            rows["Underwater %"], 100 * rate, check_names=False
        )
        reconstructed = rows["Underwater RMS depth %"].fillna(0) * rate.pow(0.5)
        pd.testing.assert_series_equal(
            rows["Ulcer index %"], reconstructed, check_names=False
        )

    def test_bar_audit_stays_explicit_about_observed_moves_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/15_bar_audit.py", "--csv", "bars.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "bars.csv")
        self.assertEqual(rows.at[0, "Price move status"], "No previous observed date")
        self.assertTrue(pd.isna(rows.at[0, "Observed close move %"]))
        self.assertTrue(
            rows.loc[rows["Price move status"].ne("Eligible"), "Observed close move %"]
            .isna()
            .all()
        )
        for i in rows.index[rows["Price move status"].eq("Eligible")]:
            self.assertAlmostEqual(
                rows.at[i, "Observed close move %"],
                100 * (rows.at[i, "Close"] / rows.at[i - 1, "Close"] - 1),
            )

    def test_revenue_growth_discloses_the_exact_base_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/24_revenue_growth.py", "--csv", "growth.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "growth.csv")
        have_prior = rows["Prior sales USD bn"].notna()
        self.assertTrue(have_prior.any())
        dates = rows.loc[have_prior, "Fiscal end"]
        expected = dates.map(lambda day: f"{int(day[:4]) - 1:04d}{day[4:]}")
        pd.testing.assert_series_equal(
            rows.loc[have_prior, "Prior fiscal end"], expected, check_names=False
        )
        gap = rows["Sales USD bn"] - rows["Prior sales USD bn"]
        pd.testing.assert_series_equal(
            rows["YoY sales change USD bn"], gap, check_names=False
        )

    def test_iv_term_comparison_keeps_listed_horizons_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/181_iv_term_structure.py", "--csv", "term.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "term.csv")
        self.assertEqual(rows["Target"].tolist(), [7, 30])
        self.assertEqual(rows["Days"].tolist(), [7, 28])
        moneyness = 100 * (rows["strike"] / rows["Spot"] - 1)
        pd.testing.assert_series_equal(
            rows["Strike vs spot %"], moneyness, check_names=False
        )

    def test_cash_conversion_gap_stays_available_in_zero_earnings_year(self):
        subprocess.run(
            [
                sys.executable,
                "examples/29_cash_conversion.py",
                "--csv",
                "conversion.csv",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "conversion.csv")
        cash_gap = rows["Operating cash USD bn"] - rows["Net income USD bn"]
        pd.testing.assert_series_equal(
            rows["Cash minus earnings USD bn"], cash_gap, check_names=False
        )
        zero = rows.loc[rows["Net income USD bn"].eq(0)]
        self.assertEqual(len(zero), 1)
        self.assertTrue(zero["Cash / earnings"].isna().all())
        self.assertTrue(zero["Ratio status"].eq("Nonpositive earnings").all())

    def test_dilution_denominators_reconcile_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/28_share_dilution.py", "--csv", "dilution.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "dilution.csv")
        expected = 100 * (1 - rows["Basic shares mn"] / rows["Diluted shares mn"])
        pd.testing.assert_series_equal(
            rows["Fixed-earnings EPS reduction %"], expected, check_names=False
        )
        self.assertTrue(
            rows["Fixed-earnings EPS reduction %"].le(rows["Increment %"]).all()
        )

    def test_fcf_bridge_preserves_residual_and_sign_audits_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/27_free_cash_flow.py", "--csv", "fcf.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "fcf.csv")
        self.assertTrue(rows["Residual status"].eq("Matches within USD 1").all())
        self.assertTrue(rows["Capex sign status"].eq("Outflow or zero").all())
        self.assertAlmostEqual(rows.at[0, "Capex burden %"], 50)
        self.assertAlmostEqual(rows.at[0, "Difference USD bn"], 0)

    def test_sector_contribution_and_relative_return_report_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/38_sector_tilts.py", "--reporting-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Month 2\s+5\.00\s+6\.00\s+0\.60\s+-0\.50\s+-0\.50\s+-1\.00"
        )
        self.assertIn(
            "Sum of monthly active returns (not compounded): 0.00 pp", case.stdout
        )
        self.assertIn(
            "Ending wealth per $100: fund $121.80, benchmark $121.90", case.stdout
        )
        self.assertIn("Cumulative return difference: -0.10 pp", case.stdout)
        self.assertIn("Relative wealth: -0.0820%", case.stdout)

    def test_sector_tilt_can_help_or_hurt_in_extracted_course(self):
        (lab,) = (self.unpacked / "examples").glob("38_*.py")
        case = subprocess.run(
            [sys.executable, str(lab), "--allocation-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Tech leads\s+10\.00\s+3\.00\s+2\.00\s+0\.80\s+0\.20\s+1\.00\s+1\.00",
        )
        self.assertRegex(
            case.stdout,
            r"Tech lags\s+10\.00\s+-3\.00\s+-2\.00\s+-0\.80\s+-0\.20\s+-1\.00\s+-1\.00",
        )

    def test_lookthrough_uses_equity_sleeve_denominator_in_extracted_course(self):
        (lab,) = (self.unpacked / "examples").glob("36_*.py")
        case = subprocess.run(
            [sys.executable, str(lab), "--lookthrough-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Equity-heavy\s+70\.00\s+30\.00\s+21\.00")
        self.assertRegex(case.stdout, r"Bond-heavy\s+40\.00\s+30\.00\s+12\.00")
        self.assertRegex(
            case.stdout, r"Undisclosed sleeve\s+Unknown\s+30\.00\s+Unknown"
        )

    def test_missing_holding_weight_withholds_ranking_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/37_holdings_concentration.py", "--missing-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"A\s+8\.00\s+8\.00\s+NaN")
        self.assertRegex(case.stdout, r"B\s+5\.00\s+13\.00\s+NaN")
        self.assertRegex(case.stdout, r"C\s+NaN\s+NaN\s+NaN")

    def test_current_ratio_does_not_detect_funding_gap_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/26_liquidity.py", "--timing-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Early collection\s+20\s+1\.20\s+0\s+20")
        self.assertRegex(case.stdout, r"Late collection\s+20\s+1\.20\s+50\s+20")
        self.assertRegex(case.stdout, r"Late collection\s+7\s+0\s+70\s+-50\s+50")
        self.assertRegex(case.stdout, r"Late collection\s+20\s+100\s+0\s+50\s+0")

    def test_working_capital_bridge_reconciles_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/26_liquidity.py", "--csv", "capital.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "capital.csv")
        expected = rows["Assets effect USD bn"] + rows["Liabilities effect USD bn"]
        pd.testing.assert_series_equal(
            rows["Working capital change USD bn"], expected, check_names=False
        )
        self.assertTrue(pd.isna(expected.iloc[0]))
        self.assertTrue(expected.iloc[1:].notna().all())
        self.assertAlmostEqual(rows["Current ratio change"].iloc[1], -0.5)

    def test_split_audit_shows_the_wrong_return_only_on_split_rows(self):
        case = subprocess.run(
            [sys.executable, "examples/05_split_events.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"As-traded, unchanged\s+100\s+50\s+2\s+1\s+2\s+100\s+100\s+-50\.0\s+0\.0",
        )
        self.assertRegex(
            case.stdout,
            r"Restated, real loss\s+100\s+50\s+2\s+2\s+2\s+200\s+100\s+-50\.0\s+-50\.0",
        )
        subprocess.run(
            [sys.executable, "examples/05_split_events.py", "--csv", "split.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "split.csv")
        split = rows.loc[rows["Stock Splits"].gt(0)].iloc[0]
        expected = 100 * ((1 + split["Price move %"] / 100) * split["Stock Splits"] - 1)
        self.assertAlmostEqual(split["Double-adjusted move % (wrong)"], expected)
        self.assertTrue(
            rows.loc[rows["Stock Splits"].eq(0), "Double-adjusted move % (wrong)"]
            .isna()
            .all()
        )

    def test_euler_risk_reconciles_funded_shifts_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/87_euler_risk.py", "--csv", "euler.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "euler.csv")
        self.assertAlmostEqual(rows["Risk share %"].sum(), 100)
        self.assertAlmostEqual(
            rows["Vol contribution pp"].sum(), rows["Portfolio vol %"].iloc[0]
        )
        self.assertAlmostEqual(rows["Funded shift estimate pp"].sum(), 0)
        self.assertTrue(
            (
                rows["Funded shift exact pp"] + 1e-10
                >= rows["Funded shift estimate pp"]
            ).all()
        )

    def test_missing_close_withholds_realized_volatility_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/46_realized_volatility.py", "--gap-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"2025-01-21\s+NaN\s+NaN\s+50\.20")
        self.assertRegex(case.stdout, r"2025-02-04\s+0\.00\s+NaN")
        self.assertRegex(case.stdout, r"2025-02-18\s+0\.00\s+0\.00")

    def test_carried_peak_changes_early_drawdown_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/47_drawdown.py", "--peak-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"2025-01-07\s+90\s+100\s+120\s+-10\.00\s+-25\.00"
        )
        self.assertRegex(case.stdout, r"2025-01-09\s+125\s+125\s+125\s+0\.00\s+0\.00")

    def test_gap_requires_consecutive_scheduled_sessions_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/08_overnight_session.py", "--schedule-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Closed Wednesday[^\n]*2\s+5\.00\s+5\.00\s+10\.25\s+10\.25\s+0\s+5\.00",
        )
        self.assertRegex(
            case.stdout,
            r"Missing Wednesday bar[^\n]*2\s+5\.00\s+5\.00\s+10\.25\s+10\.25\s+1\s+NaN",
        )

    def test_revision_window_roll_does_not_identify_arrivals_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/32_revision_breadth.py", "--roll-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"No arrivals\s+3\s+1\s+3\s+1\s+0\s+0\s+0\s+50\.00\s+(?:NaN|<NA>)",
        )
        self.assertRegex(
            case.stdout,
            r"Expired \+ replaced\s+3\s+1\s+3\s+1\s+1\s+1\s+0\s+50\.00\s+100\.00",
        )

    def test_cross_market_join_requires_input_availability_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/14_calendar_alignment.py", "--asof-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"2025-02-04 06:30:00\+00:00\s+112\.00\s+101\s+101\s+2025-02-03\s+9\.50",
        )
        self.assertRegex(
            case.stdout,
            r"2025-02-05 06:30:00\+00:00\s+120\.00\s+112\s+101\s+2025-02-03\s+33\.50",
        )
        self.assertRegex(
            case.stdout,
            r"2025-02-06 06:30:00\+00:00\s+NaN\s+120\s+112\s+2025-02-04\s+33\.50",
        )

    def test_cross_market_corrections_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/14_calendar_alignment.py", "--revision-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"2025-02-04 06:30:00\+00:00[^\n]*101\.00\s+101\.00"
        )
        self.assertRegex(
            case.stdout, r"2025-02-05 06:30:00\+00:00[^\n]*112\.00\s+99\.00"
        )
        self.assertRegex(
            case.stdout, r"2025-02-06 06:30:00\+00:00[^\n]*110\.00\s+110\.00"
        )

    def test_volatility_clustering_shock_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/62_vol_clustering.py", "--shock-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Baseline\s+11\s+-3\.000\s+-0\.823\s+0\.369\s+0\.366"
        )
        self.assertRegex(
            case.stdout, r"One replacement\s+11\s+-30\.000\s+-0\.414\s+0\.086\s+-0\.066"
        )

    def test_shrinkage_rank_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/89_covariance_shrinkage.py", "--rank-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Duplicated series\s+50\.000\s+0\.500\s+2\s+3\.000"
        )
        self.assertRegex(case.stdout, r"Constant series\s+100\.000\s+0\.000\s+1\s+NaN")

    def test_risk_budget_cap_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/92_equal_risk_budget.py", "--cap-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Uncapped budget fit\s+75\.000\s+25\.000\s+50\.000\s+50\.000[^\n]*True",
        )
        self.assertRegex(
            case.stdout,
            r"Feasible cap illustration\s+60\.000\s+40\.000\s+25\.000\s+75\.000[^\n]*False",
        )

    def test_residual_momentum_beta_shift_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/111_residual_momentum.py", "--beta-shift-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("true intercept unchanged", case.stdout)
        self.assertRegex(case.stdout, r"1\.2\s+1\.8\s+5\.0\s+5\.0\s+12\.6\s+-?0\.0")

    def test_selloff_completion_case_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/118_event_study.py", "--completion-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"No selloff\s+0\s+0\s+0\s+NaN\s+NaN")
        self.assertRegex(case.stdout, r"Trigger close\s+0\s+0\s+1\s+NaN\s+NaN")
        self.assertRegex(case.stdout, r"Exit observed\s+1\s+1\s+0\s+-10\.00\s+5\.00")

    def test_volatility_target_zero_fallbacks_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/128_capped_vol_target.py", "--zero-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Full exposure fallback[^\n]*0\.00\s+100\.00\s+0\.00\s+-12\.00",
        )
        self.assertRegex(
            case.stdout, r"Cash fallback[^\n]*0\.00\s+0\.00\s+0\.00\s+0\.00"
        )

    def test_opening_stop_trigger_is_not_a_fill_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/08_overnight_session.py", "--stop-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn(
            "Illustrative P&L at the stop: $-200.00 (not a loss cap)", case.stdout
        )
        self.assertIn("Opening mark: $-500.00 (not a fill)", case.stdout)
        self.assertRegex(
            case.stdout,
            r"Stop-market\s+09:30:00 @ \$95\.00\s+09:30:01 @ \$94\.80\s+100\s+0\s+-520\.00\s+0\.00",
        )
        self.assertRegex(
            case.stdout,
            r"Stop-limit\s+09:30:00 @ \$95\.00\s+None\s+0\s+100\s+0\.00\s+-600\.00",
        )

    def test_expectancy_case_counts_fills_and_idle_opportunities_in_extracted_course(
        self,
    ):
        case = subprocess.run(
            [sys.executable, "examples/53_payoff_expectancy.py", "--fee-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Gross\s+2\s+1\s+14\s+1\.40")
        self.assertRegex(case.stdout, r"Net\s+2\s+2\s+-2\s+-0\.20")
        self.assertIn("Break-even fee per completed trade: 3.50 bp", case.stdout)

    def test_matching_bars_hide_trade_vwap_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/13_intraday_vwap.py", "--trade-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout,
            r"Volume at high\s+100\s+102\s+98\s+100\s+100\s+100\.00\s+101\.92\s+-1\.92",
        )
        self.assertRegex(
            case.stdout,
            r"Volume at low\s+100\s+102\s+98\s+100\s+100\s+100\.00\s+98\.08\s+1\.92",
        )

    def test_atr_window_expires_before_the_wilder_shock_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/48_true_range.py", "--atr-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Shock\s+16\.0000\s+3\.0000\s+3\.0000")
        self.assertRegex(case.stdout, r"Quiet bar 14\s+2\.0000\s+2\.0000\s+2\.3543")

    def test_monthly_sharpe_case_reverses_the_ranking_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/60_variance_ratio.py", "--sharpe-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Persistent[^\n]*11\.3139\s+1\.7321\s+1\.0606")
        self.assertRegex(
            case.stdout,
            r"Lower monthly ratio, independent[^\n]*6\.9282\s+1\.3856\s+1\.3856",
        )

    def test_portfolio_log_case_distinguishes_reset_wealth_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/51_log_compounding.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"50/50 reset\s+0\.446287\s+156\.250000")
        self.assertRegex(case.stdout, r"50/50 buy and hold\s+-?0\.000000\s+100\.000000")
        self.assertRegex(
            case.stdout, r"Weighted asset logs \(wrong\)\s+-?0\.000000\s+100\.000000"
        )

    def test_pairwise_correlation_can_imply_negative_variance_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/49_return_correlation.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"B\s+C\s+4\s+-1\.0")
        self.assertIn("Common return rows: 0", case.stdout)
        self.assertIn("Smallest eigenvalue: -1.0", case.stdout)
        self.assertIn("Implied variance (unit variance inputs): -3.0", case.stdout)

    def test_swapping_regression_directions_changes_beta_in_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/50_benchmark_beta.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(case.stdout, r"Exact fit\s+4\s+2\.0+\s+0\.50*\s+1\.0+\s+1\.0+")
        self.assertRegex(
            case.stdout, r"Noisy fit\s+4\s+2\.0+\s+0\.25\s+0\.50*\s+0\.50*"
        )
        self.assertRegex(
            case.stdout, r"Constant benchmark\s+4\s+NaN\s+0\.0+\s+NaN\s+NaN"
        )

    def test_downside_beta_reconciles_subsets_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/69_downside_beta.py", "--csv", "downside.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "downside.csv").set_index("Subset")
        self.assertEqual(
            rows.loc[["Up", "Down", "Flat"], "Pairs"].sum(), rows.at["All", "Pairs"]
        )
        down = rows.loc["Down"]
        self.assertAlmostEqual(
            down["Mean return ratio"], down["QQQ mean %"] / down["SPY mean %"]
        )
        self.assertTrue(pd.isna(rows.at["Flat", "Beta"]))

    def test_cost_sensitivity_reconciles_terminal_drag_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/127_cost_sensitivity.py", "--csv", "fees.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "fees.csv").set_index("Fee bp")
        self.assertEqual(rows.at[0, "Fees paid per 100"], 0)
        self.assertTrue(rows.loc[[5, 10, 25], "Fees paid per 100"].gt(0).all())
        reconciled = rows["Fees paid per 100"] + rows["Foregone P&L per 100"]
        pd.testing.assert_series_equal(rows["Drag pp"], reconciled, check_names=False)

    def test_rolling_origin_keeps_partial_fold_in_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/121_rolling_origin.py", "--csv", "folds.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        folds = pd.read_csv(self.unpacked / "folds.csv")
        self.assertEqual(folds["Fold status"].iloc[-1], "Partial")
        self.assertTrue(folds["N"].iloc[:-1].eq(63).all())
        self.assertTrue(folds["Pooled N"].eq(folds["N"].cumsum()).all())
        for kind in ["expanding", "zero"]:
            expected = (
                folds[f"{kind.capitalize()} MAE bp"] * folds["N"]
            ).cumsum() / folds["Pooled N"]
            pd.testing.assert_series_equal(
                folds[f"Pooled {kind} MAE bp"], expected, check_names=False
            )

    def test_purged_label_audit_reconciles_in_the_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/122_purged_labels.py", "--csv", "labels.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        rows = pd.read_csv(self.unpacked / "labels.csv").set_index("Horizon")
        self.assertEqual(rows["At boundary"].tolist(), [1, 1, 1, 1])
        self.assertTrue(
            (rows["At boundary"] + rows["Beyond boundary"] == rows["Purged"]).all()
        )
        self.assertTrue(
            (
                rows["Safe count"] + rows["Purged"] + rows["Unavailable label"]
                == rows["Candidate signals"]
            ).all()
        )

    def test_var_transition_pairs_reconcile_in_the_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/71_var_exceptions.py", "--case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertRegex(
            case.stdout, r"Prior only\s+1\s+126\s+126\s+37\.5\s+50\.0\s+True"
        )
        self.assertRegex(
            case.stdout, r"Includes scored loss\s+2\s+127\s+126\s+50\.0\s+50\.0\s+False"
        )
        subprocess.run(
            [sys.executable, "examples/71_var_exceptions.py", "--csv", "var.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        replay = pd.read_csv(self.unpacked / "var.csv")
        self.assertTrue(replay["Forecasts"].gt(1).all())
        pairs = replay["Pairs after breach"] + replay["Pairs after nonbreach"]
        self.assertTrue(pairs.eq(replay["Forecasts"] - 1).all())
        for state in ["breach", "nonbreach"]:
            count, hit = (
                replay[f"Pairs after {state}"],
                replay[f"Breaches after {state}"],
            )
            rate = replay[f"Breach after {state} %"]
            pd.testing.assert_series_equal(
                rate, 100 * hit / count.where(count > 0), check_names=False
            )

    def test_volatility_target_separates_sizing_and_realized_risk_in_the_extracted_course(
        self,
    ):
        subprocess.run(
            [
                sys.executable,
                "examples/128_capped_vol_target.py",
                "--csv",
                "sizing.csv",
            ],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        replay = pd.read_csv(self.unpacked / "sizing.csv").set_index("Policy")
        passive, managed = replay.loc["Buy and hold"], replay.loc["Capped target"]
        self.assertEqual(passive["Evaluated returns"], managed["Evaluated returns"])
        self.assertTrue(pd.isna(passive["Leverage-needed days"]))
        self.assertGreater(managed["Mean sizing estimate %"], 0)
        self.assertLessEqual(managed["Mean sizing estimate %"], 10)
        self.assertLessEqual(
            managed["Leverage-needed days"] + managed["Zero-estimate days"],
            managed["Evaluated returns"],
        )

    def test_turnover_legs_reconcile_in_the_extracted_course(self):
        subprocess.run(
            [sys.executable, "examples/126_drift_turnover.py", "--csv", "turnover.csv"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            timeout=10,
        )
        replay = pd.read_csv(self.unpacked / "turnover.csv")
        first = replay.iloc[0]
        self.assertEqual(
            list(
                first[["Bought %", "Sold %", "Matched buy/sell %", "Net cash draw %"]]
            ),
            [100, 0, 0, 100],
        )
        later = replay.iloc[1:]
        self.assertTrue(later["Drift-aware traded %"].gt(0).any())
        self.assertTrue(later["Target-change proxy %"].eq(0).all())
        for residual in (
            replay["Bought %"] + replay["Sold %"] - replay["Drift-aware traded %"],
            later["Matched buy/sell %"] * 2 - later["Drift-aware traded %"],
            later["Net cash draw %"],
        ):
            self.assertLess(residual.abs().max(), 1e-9)

    def test_size_impact_case_runs_from_the_extracted_course(self):
        result = subprocess.run(
            [sys.executable, "examples/161_execution_stress.py", "--impact-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("Synthetic size impact", result.stdout)
        rows = {
            line.split()[0]: line.split()[1:]
            for line in result.stdout.splitlines()
            if line.lstrip().startswith(("Small", "Break-even", "Large"))
        }
        self.assertEqual(
            [float(rows[name][-1]) for name in ("Small", "Break-even", "Large")],
            [5, 0, -20],
        )

    def test_turnover_execution_case_runs_from_the_extracted_course(self):
        case = subprocess.run(
            [sys.executable, "examples/126_drift_turnover.py", "--execution-case"],
            cwd=self.unpacked,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertIn("Synthetic execution case", case.stdout)
        filled = next(
            line.split()
            for line in case.stdout.splitlines()
            if line.lstrip().startswith("Filled")
        )
        self.assertEqual(
            list(map(float, filled[1:])), [15, 6, 45, 46, 9, 21, 10.5, 6, 15]
        )

    def test_twr_audit_runs_from_the_extracted_course(self):
        command = [sys.executable, "student_edition/twr_audit.py"]
        opts = dict(cwd=self.unpacked, capture_output=True, text=True, timeout=10)
        baseline = subprocess.run(command, check=True, **opts)
        self.assertIn("Time-weighted return: -1.00%", baseline.stdout)
        self.assertIn(
            "Raw balance change (not a performance return): +120.00%", baseline.stdout
        )
        self.assertIn("(currency units): +10.00", baseline.stdout)
        self.assertIn("0.900000", baseline.stdout)
        self.assertIn("1.100000", baseline.stdout)

        ledger = (self.unpacked / "student_edition/twr_case.csv").read_text()
        with TemporaryDirectory() as folder:
            edited = Path(folder) / "edited.csv"
            for name, text, expected_twr, expected_pnl in (
                (
                    "withdrawal",
                    ledger.replace("90,110,200", "90,-50,40").replace(
                        "220,0,220", "44,0,44"
                    ),
                    "-1.00%",
                    "-6.00",
                ),
                (
                    "no flow",
                    "\n".join(
                        line for line in ledger.splitlines() if ",flow," not in line
                    ),
                    "+120.00%",
                    "+120.00",
                ),
            ):
                with self.subTest(name=name):
                    edited.write_text(text)
                    result = subprocess.run(
                        command + ["--input", str(edited)], check=True, **opts
                    )
                    self.assertIn(
                        f"Time-weighted return: {expected_twr}", result.stdout
                    )
                    self.assertIn(f"(currency units): {expected_pnl}", result.stdout)
            for bad, reason in (
                (",110,200", "complete flow record"),
                ("90,110,201", "does not reconcile"),
            ):
                with self.subTest(bad=bad):
                    edited.write_text(ledger.replace("90,110,200", bad))
                    result = subprocess.run(command + ["--input", str(edited)], **opts)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("Exact TWR withheld", result.stderr)
                    self.assertIn(reason, result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_practitioner_drills_run_from_the_extracted_course(self):
        proc = subprocess.run(
            [sys.executable, "student_edition/desk_practicum.py"],
            cwd=self.unpacked,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn(SCENARIO, proc.stdout)
        folder = self.unpacked / "output/desk_practicum"
        trials = pd.read_csv(folder / "trials.csv")
        weeks = pd.read_csv(folder / "development_weeks.csv")
        later = pd.read_csv(folder / "later_ledger.csv")
        self.assertEqual(
            later.Lab.unique().tolist(), trials.loc[trials.Selected, "Lab"].tolist()
        )
        tickets = pd.read_csv(folder / "tickets.csv")
        self.assertEqual(set(tickets.Control), {"HALT", "MATCH"})
        for frame in (trials, weeks, later, tickets):
            self.assertTrue(frame.Scenario.eq(SCENARIO).all())
        self.assertEqual(
            {path.name for path in folder.iterdir()},
            {
                "trials.csv",
                "development_weeks.csv",
                "later_ledger.csv",
                "tickets.csv",
                "decision_memo.md",
            },
        )
        memo = (folder / "decision_memo.md").read_text(encoding="utf-8")
        winner = trials.loc[trials.Selected].iloc[0]
        first_week = weeks.loc[weeks.Lab.eq(winner.Lab)].iloc[0]
        first_fill = later.loc[later.Shares.gt(0)].iloc[0]
        for phrase in (
            f"Selected Lab {winner.Lab}",
            f"{winner['Holm p']:.3f}",
            first_week["Week start"],
            first_week["Week end"],
            first_fill["Signal date"],
            first_fill["Trade date"],
            f"Requested {first_fill.Requested}",
            f"Shares {first_fill.Shares}",
            f"${first_fill['Costs USD']:,.2f}",
            f"${first_fill['Net USD']:,.2f}",
            f"${first_fill['Equity USD']:,.2f}",
            f"${later['Equity USD'].iloc[-1]:,.2f}",
            f"${later['Daily entry USD'].iloc[-1]:,.2f}",
            f"${later['Cash USD'].iloc[-1]:,.2f}",
        ):
            self.assertIn(phrase, memo)
        for name in ("trials", "development_weeks", "later_ledger", "tickets"):
            self.assertIn(f"[{name}.csv]({name}.csv)", memo)
        for _, case in tickets.loc[tickets.Control.eq("HALT")].iterrows():
            self.assertIn(case.Case, memo)
            self.assertIn(f"share difference {int(case['Share difference']):+d}", memo)
            self.assertIn(
                f"cash difference {case['Cash difference USD']:+.2f} USD", memo
            )
        self.assertIn("no live-trading approval", memo)
        # A published answer must match the packaged calculation, not just the checkout.
        page = (self.unpacked / "student_edition/trading_path.html").read_text()
        for phrase in (
            f"Lab {winner.Lab} wins {winner.Wins} of {winner.Wins + winner.Losses} weeks",
            f"raw p is {winner['Raw p']:.3f}",
            f"Holm p is {winner['Holm p']:.3f}",
            f"${later['Equity USD'].iloc[-1]:,.2f}",
            f"${later['Daily entry USD'].iloc[-1]:,.2f}",
        ):
            self.assertIn(phrase, page)

    def test_default_and_regenerated_replays_label_the_export_and_agree(self):
        for flags in ([], ["--practice"]):
            result = subprocess.run(
                [
                    sys.executable,
                    "examples/01_first_bars.py",
                    *flags,
                    "--csv",
                    "output/bar.csv",
                ],
                cwd=self.unpacked,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn(PROVIDER, result.stdout)
            frame = pd.read_csv(self.unpacked / "output/bar.csv")
            self.assertEqual(frame["Range USD"].tolist(), [8, 5])
            self.assertTrue(frame["Scenario"].eq(SCENARIO).all())
            self.assertNotIn("Captured UTC", frame)
        ledger = json.loads((self.unpacked / "samples/01_first_bars.json").read_text())
        ledger["provider"] = "unidentified"
        with TemporaryDirectory() as tmp:
            from lab import evaluate

            samples = Path(tmp) / "samples"
            samples.mkdir()
            (samples / "01_first_bars.json").write_text(json.dumps(ledger))
            with (
                patch("lab.ROOT", Path(tmp)),
                self.assertRaisesRegex(ValueError, "unrecognized sample provider"),
            ):
                evaluate("01_first_bars.py", None, None)

    def test_workbook_missing_price_experiment_works_from_the_extracted_zip(self):
        page = (self.unpacked / "student_edition/workbook.html").read_text()
        exercise = page.split('id="input-experiment"', 1)[1].split("</section>", 1)[0]
        baseline, experiment = [
            shlex.split(command)
            for command in re.findall(r"<pre[^>]*><code>([^<]+)</code></pre>", exercise)
        ]

        def replay(command):
            self.assertEqual(
                command[:5], ["uv", "run", "--offline", "--no-sync", "python"]
            )
            subprocess.run(
                [sys.executable, *command[5:]],
                cwd=self.unpacked,
                capture_output=True,
                text=True,
                check=True,
            )
            return pd.read_csv(
                self.unpacked / command[command.index("--csv") + 1]
            ).set_index("Ticker")

        sample = self.unpacked / "samples/18_research_scorecard.json"
        original = sample.read_bytes()
        before = replay(baseline)
        self.assertTrue(before["Source mode"].eq(PROVIDER).all())
        metrics = [
            "20-interval return %",
            "Annualized vol %",
            "Excess vs SPY pp",
            "Annualized tracking error %",
        ]
        self.assertEqual(before.at["SPY", "Annualized tracking error %"], 0)
        self.assertGreater(before.at["QQQ", "Annualized tracking error %"], 0)
        for ticker in ("QQQ", "SPY"):
            with self.subTest(missing=ticker):
                edited = json.loads(original)
                edited["rows"][-5][edited["columns"].index(ticker)] = None
                (self.unpacked / "my-50.json").write_text(json.dumps(edited))
                after = replay(experiment)
                self.assertEqual(
                    (
                        before.at[ticker, "Usable closes"],
                        after.at[ticker, "Usable closes"],
                    ),
                    (21, 20),
                )
                self.assertTrue(after.loc[ticker, metrics].isna().all())
                self.assertTrue(
                    after["Source mode"].eq("Local experiment").all()
                    and after["Parent scenario"].eq(SCENARIO).all()
                )
                if ticker == "SPY":
                    self.assertTrue(after[metrics[2:]].isna().all().all())
                keep = metrics[:2] if ticker == "SPY" else metrics
                pd.testing.assert_frame_equal(
                    before.drop(ticker).reindex(columns=keep),
                    after.drop(ticker).reindex(columns=keep),
                )
        self.assertEqual(sample.read_bytes(), original)

    def test_capstone_checks_match_workbook_and_reconcile_cash_for_both_fees(self):
        metrics = capstone.audit().set_index(["Policy", "Fee bp/side"])
        np.testing.assert_allclose(
            10000 + metrics["Gross USD"] - metrics["Fees USD"], metrics["Ending USD"]
        )
        for fee in (5, 15):
            self.assertEqual(metrics.loc[("Cash", fee), "Ending USD"], 10000)
            self.assertEqual(metrics.loc[("Daily entry", fee), "Paired mean bp"], 0)
        workbook = (self.unpacked / "student_edition/workbook.html").read_text()
        for fee in (5, 15):
            row = metrics.loc[("Dip rule", fee)]
            self.assertIn(f"${row['Ending USD']:,.2f}", workbook)
        base = metrics.loc[("Dip rule", 5)]
        self.assertIn(f"{base.Fills:.0f} of {base.Sessions:.0f}", workbook)
        self.assertIn(f"[{base['Lower bp']:.2f}, {base['Upper bp']:.2f}]", workbook)
        np.testing.assert_equal(capstone.paired_interval(np.full(20, 4.0)), [4.0, 4.0])
