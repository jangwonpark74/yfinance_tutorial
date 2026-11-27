"""Check the actual customer archive, the editable examples and the capstone arithmetic."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit
from zipfile import ZipFile

import numpy as np
import pandas as pd

from test_course import Links, ROOT
from student_edition import build, capstone
from practice_data import PROVIDER, SCENARIO, practice_frame


class StudentEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.unpacked = Path(cls.tmp.name).resolve() / "unpacked"

        # The product must build even when the vendor snapshots are unavailable.
        read_text = Path.read_text
        def course_source(path, *args, **kwargs):
            if path.is_relative_to(ROOT / "samples"):
                raise AssertionError(f"historical snapshot read by student build: {path}")
            return read_text(path, *args, **kwargs)

        with patch.object(Path, "read_text", course_source):
            result = build.build(Path(cls.tmp.name) / "student.zip")
        with ZipFile(result) as archive:
            cls.names = archive.namelist()
            archive.extractall(cls.unpacked)

    def test_artifact_contains_only_teaching_files_and_generated_inputs(self):
        # Keep an independent inventory. An added historical HTML/CSV/screenshot needs review.
        expected = {
            "START-HERE.txt", "index.html", "pyproject.toml", "uv.lock",
            "assets/course.css", "assets/lab.css", "assets/guide.css", "assets/guide.js",
            "student_edition/workbook.html", "student_edition/capstone.py",
            *("examples/" + name + ".py" for name in ("lab", "practice_data", "quant_input", "ml_input",
                                                      "equity_input", "chain_input", "trade_replay", "strategy_replay", "holding_period")),
        }
        for n in range(1, 154):
            path, = (self.unpacked / "examples").glob(f"{n:02d}_*.py")
            expected.update([f"examples/{path.name}", f"samples/{path.stem}.json", f"lessons/{path.stem}.html"])
            sample = json.loads((self.unpacked / "samples" / f"{path.stem}.json").read_text())
            self.assertEqual((sample["provider"], sample["scenario"], sample["lesson"]), (PROVIDER, SCENARIO, path.stem))
            self.assertNotIn("captured_utc", sample)
            actual = pd.DataFrame(sample["rows"], columns=sample["columns"])
            pd.testing.assert_frame_equal(actual, practice_frame(n).reset_index(drop=True), check_dtype=False)
        self.assertCountEqual(self.names, expected)

    def test_all_packaged_links_and_fragments_resolve_inside_the_archive(self):
        pages = {}
        for page in self.unpacked.rglob("*.html"):
            parser = Links()
            parser.feed(page.read_text())
            pages[page] = parser
        self.assertEqual(len(pages), 155)
        for page, parser in pages.items():
            for target in parser.targets:
                url = urlsplit(target)
                if url.scheme or url.netloc:
                    continue
                dest = (page.parent / url.path).resolve() if url.path else page
                self.assertTrue(dest.is_relative_to(self.unpacked.resolve()) and dest.is_file(), (page, target))
                if url.fragment:
                    self.assertIn(url.fragment, pages[dest].ids, (page, target))

    def test_default_and_regenerated_replays_label_the_export_and_agree(self):
        for flags in ([], ["--practice"]):
            result = subprocess.run(
                [sys.executable, "examples/01_first_bars.py", *flags, "--csv", "output/bar.csv"],
                cwd=self.unpacked, capture_output=True, text=True, check=True,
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
            with patch("lab.ROOT", Path(tmp)), self.assertRaisesRegex(ValueError, "unrecognized sample provider"):
                evaluate("01_first_bars.py", None, None)

    def test_capstone_checks_match_workbook_and_reconcile_cash_for_both_fees(self):
        metrics = capstone.audit().set_index(["Policy", "Fee bp/side"])
        np.testing.assert_allclose(10000 + metrics["Gross USD"] - metrics["Fees USD"], metrics["Ending USD"])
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
