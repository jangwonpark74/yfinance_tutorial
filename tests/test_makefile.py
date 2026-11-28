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
            ['make', 'run', f'PYTHON={shlex.quote(sys.executable)}'],
            cwd=ROOT, capture_output=True, text=True, timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count('Saved Yahoo sample | captured '), 163)
        for source in ('KRED + Naver', 'KRED + Yahoo'):
            self.assertEqual(result.stdout.count(f'Saved {source} sample | captured '), 1)
        numbers = [int(Path(s[4:]).name.split('_')[0]) for s in result.stdout.splitlines() if s.startswith('==> ')]
        self.assertEqual(numbers, list(range(1, 166)))

    def test_run_stops_and_reports_a_failed_example(self):
        with TemporaryDirectory() as directory:
            runner = Path(directory) / 'runner.py'
            runner.write_text(
                'import sys\n'
                'print(sys.argv[1])\n'
                'sys.exit(1 if sys.argv[1].startswith("examples/25_") else 0)\n'
            )
            result = subprocess.run(
                ['make', 'run', f'PYTHON={shlex.quote(sys.executable)} {shlex.quote(str(runner))}'],
                cwd=ROOT, capture_output=True, text=True, timeout=30,
            )
        self.assertNotEqual(result.returncode, 0)
        executed = [line for line in result.stdout.splitlines() if line.startswith('examples/')]
        expected = sorted(ROOT.glob('examples/[0-9][0-9]_*.py'))[:25]
        self.assertEqual(executed, [str(path.relative_to(ROOT)) for path in expected])
