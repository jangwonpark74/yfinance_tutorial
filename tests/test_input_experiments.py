"""A learner can change one observation without replacing or relabeling the reference."""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import pandas as pd

from test_course import EXAMPLES, ROOT
from examples import lab
from examples.practice_data import PROVIDER, SCENARIO, practice_frame


class InputExperiments(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.script = EXAMPLES / '01_first_bars.py'
        self.reference = ROOT / 'samples' / self.script.with_suffix('.json').name
        self.original = self.reference.read_bytes()
        self.case = self.work / 'my-edited-case.json'

    def cli(self, *args):
        return subprocess.run([sys.executable, str(self.script), *map(str, args)],
                              cwd=self.work, capture_output=True, text=True)

    def test_edited_rows_and_their_parent_are_identifiable_in_the_export(self):
        for synthetic in (False, True):
            with self.subTest(synthetic=synthetic):
                data: dict = json.loads(self.original)
                if synthetic:
                    f = practice_frame(1)
                    data = dict(lesson=self.script.stem, provider=PROVIDER, scenario=SCENARIO,
                                columns=list(f), rows=f.values.tolist())
                high, low = (data['columns'].index(k) for k in ('High', 'Low'))
                data['rows'][0][high] = data['rows'][0][low] + 40
                self.case.write_text(json.dumps(data))
                dest = self.work / 'nested' / 'case.csv'
                proc = self.cli('--input', self.case, '--csv', dest)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn('Local experiment', proc.stdout)
                rows = pd.read_csv(dest)
                self.assertAlmostEqual(rows.loc[0, 'Range USD'], 40)
                self.assertTrue(rows['Source mode'].eq('Local experiment').all())
                parent = PROVIDER if synthetic else 'Saved Yahoo sample'
                self.assertTrue(rows['Parent source'].eq(parent).all())
                stamp = 'Parent scenario' if synthetic else 'Parent capture UTC'
                self.assertTrue(rows[stamp].eq(SCENARIO if synthetic else data['captured_utc']).all())
                self.assertNotIn('Captured UTC', rows)
                digest = hashlib.sha256(self.case.read_bytes()).hexdigest()
                self.assertTrue(rows['Input SHA-256'].eq(digest).all())
                self.assertIn(digest, proc.stdout)
        self.assertEqual(self.reference.read_bytes(), self.original)

    def test_invalid_envelope_is_rejected_before_the_calculation(self):
        data = json.loads(self.original)
        cases = [({'lesson': '02_prices_and_dividends'}, 'lesson'),
                 ({'provider': lab.KRED_NAVER}, 'provider'),
                 ({'captured_utc': '2025-01-02T12:00:00'}, 'UTC'),
                 ({'provider': PROVIDER, 'scenario': SCENARIO}, 'scenario'),
                 ({'columns': ['High', 'High']}, 'column'),
                 ({'rows': [data['rows'][0], data['rows'][1][:-1]]}, 'row')]
        high = data['columns'].index('High')
        for wrong in (True, [100], {'value': 100}):
            row = data['rows'][0].copy()
            row[high] = wrong
            cases.append(({'rows': [row]}, 'row 1.*High'))
        samples = self.work / 'samples'
        samples.mkdir()
        for changes, reason in cases:
            with self.subTest(reason=reason):
                (samples / self.reference.name).write_text(json.dumps({**data, **changes}))
                fetch, explore = Mock(), Mock()
                with patch.object(lab, 'ROOT', self.work), self.assertRaisesRegex(ValueError, reason):
                    lab.evaluate(self.script, fetch, explore)
                fetch.assert_not_called()
                explore.assert_not_called()

    def test_an_export_cannot_destroy_its_input_and_modes_are_exclusive(self):
        self.case.write_bytes(self.original)
        for args, reason in [(['--input', self.case, '--csv', self.case], '--csv'),
                             (['--input', self.case, '--record'], 'not allowed')]:
            with self.subTest(args=args):
                proc = self.cli(*args)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn(reason, proc.stderr)
                self.assertEqual(self.case.read_bytes(), self.original)

    def test_ambiguous_json_is_not_an_identifiable_input(self):
        text = self.original.decode()
        nonstandard = json.loads(text)
        nonstandard['rows'][0][1] = float('nan')
        for bad, message in [(text.replace('{', '{"provider": "unknown",', 1), 'duplicate'),
                             (json.dumps(nonstandard), 'null')]:
            with self.subTest(problem=message), self.assertRaisesRegex(ValueError, message):
                lab.unpack_sample(bad, self.script.stem, lab.YAHOO)

    def test_failed_record_validation_does_not_displace_a_replayable_sample(self):
        samples = self.work / 'samples'
        samples.mkdir()
        previous = samples / self.reference.name
        previous.write_bytes(self.original)
        ambiguous = pd.DataFrame([[10, 20]], columns=['Close', 'Close'])
        with patch.object(lab, 'ROOT', self.work), patch.object(lab.yf, 'set_tz_cache_location'), self.assertRaisesRegex(ValueError, 'column'):
            lab.evaluate(self.script, lambda: ambiguous, lambda f: f, record=True)
        self.assertEqual(previous.read_bytes(), self.original)
