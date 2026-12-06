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
from lab_ids import new_id

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(EXAMPLES))


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def original_example(number):
    """Keep numerical regression cases bound to their original lesson identity."""
    (path,) = EXAMPLES.glob(f"{new_id(number):02d}_*.py")
    return path


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in ("a", "link", "script"):
            self.targets.extend(attrs[k] for k in ("href", "src") if k in attrs)


class Course(unittest.TestCase):
    def test_course_replays_each_sample_without_fetching(self):
        import lab

        scripts = sorted(
            EXAMPLES.glob("[0-9]*_*.py"), key=lambda p: int(p.stem.split("_")[0])
        )
        self.assertEqual(
            [p.stem.split("_")[0] for p in scripts], [f"{n:02d}" for n in range(1, 221)]
        )
        for folder, ext in [("lessons", "html"), ("samples", "json")]:
            self.assertEqual(
                {p.stem for p in scripts},
                {p.stem for p in (ROOT / folder).glob(f"*.{ext}")},
            )
        for p in scripts:
            with self.subTest(p=p.name):
                module = load(p)
                with patch.object(
                    module, "fetch", side_effect=AssertionError("network on replay")
                ):
                    result, stamp, mode = lab.evaluate(
                        p,
                        module.fetch,
                        module.explore,
                        provider=getattr(module, "DATA_PROVIDER", lab.YAHOO),
                    )
                n = int(p.stem.split("_")[0])
                expected = {
                    new_id(160): "Saved KRED + Naver sample",
                    new_id(161): "Saved KRED + Yahoo sample",
                }
                self.assertEqual(mode, expected.get(n, "Saved Yahoo sample"))
                self.assertTrue(stamp.endswith("+00:00"))
                self.assertFalse(result.dropna(how="all").empty)

    def test_missing_live_response_is_not_replaced_by_a_sample(self):
        import lab

        path = EXAMPLES / "01_first_bars.py"
        with self.assertRaisesRegex(ValueError, "no rows"):
            lab.evaluate(path, pd.DataFrame, lambda f: f, live=True)

    def test_batch_returns_do_not_bridge_gaps(self):
        mod = load(EXAMPLES / "03_batch_returns.py")
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08"],
                "SPY": [100, 101, 102],
                "QQQ": [100, None, 105],
            }
        )
        result = mod.explore(frame)
        self.assertTrue(result["QQQ change %"].isna().all())
        self.assertAlmostEqual(result.loc[1, "SPY change %"], 1)

    def test_lagging_and_absent_symbols_remain_visible(self):
        mod = load(EXAMPLES / "17_watchlist.py")
        frame = pd.DataFrame(
            {"Date": ["2025-01-02", "2025-01-03"], "SPY": [100, 102], "QQQ": [80, None]}
        )
        rows = mod.explore(frame).set_index("Ticker")
        self.assertEqual(rows.loc["QQQ", "Status"], "lagging")
        self.assertEqual(rows.loc["QQQ", "Last date"], "2025-01-02")
        self.assertEqual(rows.loc["IWM", "Status"], "missing")
        self.assertTrue(rows.loc[["QQQ", "IWM"], "Latest change %"].isna().all())

    def test_no_midpoint_for_zero_bid_or_crossed_quotes(self):
        mod = load(EXAMPLES / "177_option_chain.py")
        frame = pd.DataFrame(
            {
                "strike": [100, 101, 102],
                "bid": [0, 3, 2],
                "ask": [1, 2, 3],
                "impliedVolatility": [0.2] * 3,
            }
        )
        rows = mod.explore(frame)
        self.assertTrue(rows["Mid USD"].iloc[:2].isna().all())
        self.assertEqual(rows["Mid USD"].iloc[2], 2.5)

    def test_option_midpoint_and_iv_ignore_status_flags_independently(self):
        mod = load(EXAMPLES / "177_option_chain.py")
        tape = pd.DataFrame(
            {
                "strike": [95, 96, 97, 98, 99],
                "bid": [True, 1, "1.00", 0, pd.NA],
                "ask": [6, True, "6.00", 6, 6],
                "impliedVolatility": ["0.20", "0.20", True, 0.2, False],
            }
        )
        rows = mod.explore(tape)
        self.assertTrue(rows.loc[[0, 1, 3, 4], "Mid USD"].isna().all())
        self.assertEqual(rows.loc[2, "Mid USD"], 3.5)
        self.assertEqual(rows.loc[[0, 1, 3], "Quoted IV %"].tolist(), [20, 20, 20])
        self.assertTrue(
            rows.loc[[2, 4], ["Quoted IV %", "Screened IV %"]].isna().all().all()
        )

    def test_live_option_selection_rejects_flag_underlying_quote(self):
        mod = load(EXAMPLES / "177_option_chain.py")
        with patch.object(mod.yf, "Ticker") as ticker:
            stock = ticker.return_value
            stock.options = ["2025-03-21"]
            stock.option_chain.return_value.underlying = {"regularMarketPrice": True}
            with self.assertRaisesRegex(ValueError, "missing underlying quote"):
                mod.fetch()

    def test_capstone_csv_from_documented_cli(self):
        with TemporaryDirectory() as d:
            dest = Path(d) / "watchlist.csv"
            proc = subprocess.run(
                [sys.executable, str(EXAMPLES / "17_watchlist.py"), "--csv", str(dest)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Saved Yahoo sample", proc.stdout)
            rows = pd.read_csv(dest)
            self.assertEqual(set(rows["Ticker"]), {"SPY", "QQQ", "IWM"})
            self.assertTrue(rows["Last date"].notna().all())
            self.assertTrue(rows["Captured UTC"].notna().all())

    def test_site_navigation_and_local_assets(self):
        docs = [
            ROOT / "index.html",
            ROOT / "capabilities.html",
            *sorted((ROOT / "lessons").glob("*.html")),
        ]
        self.assertEqual(len(docs), 222)
        pages = {}
        path_page = ROOT / "student_edition/trading_path.html"
        workbook = ROOT / "student_edition/workbook.html"
        for doc in [*docs, workbook, path_page]:
            node = Links()
            node.feed(doc.read_text())
            pages[doc] = node
        self.assertIn("student_edition/trading_path.html", pages[docs[0]].targets)
        self.assertIn("trading_path.html", pages[workbook].targets)
        for doc, node in pages.items():
            for link in node.targets:
                u = urlsplit(link)
                if u.scheme or u.netloc:
                    continue
                path = (doc.parent / u.path).resolve() if u.path else doc
                self.assertTrue(path.is_file(), (doc, link))
                if u.fragment:
                    self.assertIn(u.fragment, pages[path].ids)
        for p in EXAMPLES.glob("[0-9]*_*.py"):
            page = ROOT / "lessons" / (p.stem + ".html")
            for hub in docs[:2]:
                self.assertIn("lessons/" + page.name, pages[hub].targets)
            self.assertIn("../examples/" + p.name, pages[page].targets)
            sample = json.loads((ROOT / "samples" / f"{p.stem}.json").read_text())
            self.assertIn(sample["captured_utc"], page.read_text())
            self.assertEqual(sample["lesson"], p.stem)
            if p.stem.startswith(f"{new_id(160):02d}_"):
                self.assertNotIn(
                    "yfinance_version", sample
                )  # only KRED and Naver were contacted
            else:
                self.assertEqual(sample["yfinance_version"], "1.8.0")
            self.assertIn("../samples/" + p.stem + ".json", pages[page].targets)
