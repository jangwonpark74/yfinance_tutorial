import shlex
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class MakeRun(unittest.TestCase):
    def test_ci_verifies_and_smokes_the_same_built_student_zip(self):
        workflow = (ROOT / ".github/workflows/offline-course.yml").read_text()
        commands = (
            "run: uv run --offline --no-sync make student-edition",
            "run: uv run --offline --no-sync python student_edition/verify.py output/quant-research-student.zip",
            "run: uv run --offline --no-sync python student_edition/smoke.py output/quant-research-student.zip --python 3.14 --offline-install",
        )
        self.assertTrue(all(command in workflow for command in commands))
        self.assertEqual(
            [workflow.index(command) for command in commands],
            sorted(workflow.index(command) for command in commands),
        )

    def test_test_target_sets_project_import_path(self):
        result = subprocess.run(
            ["make", "-n", "test"], cwd=ROOT, capture_output=True, text=True, check=True
        )
        self.assertIn(f"PYTHONPATH={ROOT}:{ROOT / 'examples'}", result.stdout)

    def test_release_python_matches_lock_ci_and_setup_copy(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())
        lock = tomllib.loads((ROOT / "uv.lock").read_text())
        self.assertEqual(project["project"]["requires-python"], ">=3.14,<3.15")
        self.assertEqual(lock["requires-python"], "==3.14.*")
        workflow = (ROOT / ".github/workflows/offline-course.yml").read_text()
        self.assertIn("UV_PYTHON: '3.14'", workflow)
        self.assertIn("Rebuild and test (Python 3.14)", workflow)
        readme = (ROOT / "README.md").read_text()
        self.assertIn("--python 3.14", readme)
        for path in (
            "README.md",
            "docs/student-edition-review.md",
            "build_site.py",
            "index.html",
        ):
            with self.subTest(path=path):
                text = (ROOT / path).read_text()
                self.assertIn("Python 3.14", text)
                self.assertNotIn("Python 3.11–3.14", text)
        self.assertIn(
            "current 220-lab edition",
            (ROOT / "docs/student-edition-review.md").read_text(),
        )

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
