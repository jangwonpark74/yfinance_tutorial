import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class MakeRun(unittest.TestCase):
    def test_run_replays_all_examples_in_numeric_order(self):
        result = subprocess.run(
            ["make", "run", f"PYTHON={shlex.quote(sys.executable)}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("Saved Yahoo sample | captured "), 218)
        for source in ("KRED + Naver", "KRED + Yahoo"):
            self.assertEqual(
                result.stdout.count(f"Saved {source} sample | captured "), 1
            )
        numbers = [
            int(Path(s[4:]).name.split("_")[0])
            for s in result.stdout.splitlines()
            if s.startswith("==> ")
        ]
        self.assertEqual(numbers, list(range(1, 221)))

    def test_run_stops_and_reports_a_failed_example(self):
        with TemporaryDirectory() as directory:
            runner = Path(directory) / "runner.py"
            runner.write_text(
                "import sys\n"
                "print(sys.argv[1])\n"
                'sys.exit(1 if sys.argv[1].startswith("examples/25_") else 0)\n'
            )
            result = subprocess.run(
                [
                    "make",
                    "run",
                    f"PYTHON={shlex.quote(sys.executable)} {shlex.quote(str(runner))}",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=30,
            )
        self.assertNotEqual(result.returncode, 0)
        executed = [
            line for line in result.stdout.splitlines() if line.startswith("examples/")
        ]
        expected = sorted(ROOT.glob("examples/[0-9][0-9]_*.py"))[:25]
        self.assertEqual(executed, [str(path.relative_to(ROOT)) for path in expected])


class PublishedGuideCheck(unittest.TestCase):
    def test_detects_stale_or_untracked_pages_but_ignores_svg_bytes_and_numeric_exports(
        self,
    ):
        with TemporaryDirectory() as directory:
            checkout = Path(directory)
            for name in ("Makefile", "check_published_guide.py"):
                (checkout / name).write_bytes((ROOT / name).read_bytes())
            review = checkout / "docs/financial-lab-review.md"
            review.parent.mkdir()
            review.write_text("Committed review\n")
            page = checkout / "lessons/01_first_bars.html"
            page.parent.mkdir()
            html = '<p>Committed lesson</p><img alt="Chart" src="data:image/svg+xml;base64,AAAA">\n'
            page.write_text(html)
            ledger = checkout / "assets/test-ledger.csv"
            ledger.parent.mkdir()
            ledger.write_text("return\n0.1234\n")

            def git(*args):
                subprocess.run(
                    ["git", *args], cwd=checkout, check=True, capture_output=True
                )

            def check():
                return subprocess.run(
                    [
                        "make",
                        "check-published-guide",
                        f"PYTHON={shlex.quote(sys.executable)}",
                    ],
                    cwd=checkout,
                    text=True,
                    capture_output=True,
                    timeout=30,
                )

            git("init", "--quiet")
            git("add", "docs", "lessons", "assets")
            ledger.write_text("return\n0.1234000000001\n")
            page.write_text(html.replace("AAAA", "BBBB"))
            self.assertEqual(check().returncode, 0)
            page.write_text(html.replace('alt="Chart"', 'alt="Stale caption"'))
            self.assertIn("lessons/01_first_bars.html", check().stderr)

            review.write_text("Rebuilt review\n")
            extra = page.with_name("02_untracked.html")
            extra.write_text("<p>Untracked lesson</p>\n")
            failed = check()
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("docs/financial-lab-review.md", failed.stderr)
            self.assertIn("lessons/02_untracked.html", failed.stderr)
            self.assertNotIn("test-ledger.csv", failed.stderr)

            git("add", "docs", "lessons")
            self.assertEqual(check().returncode, 0)
