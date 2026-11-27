"""Check indicator definitions and that appending future sessions cannot revise a signal."""

import unittest

import numpy as np
import pandas as pd

from test_course import EXAMPLES, load
from test_trade_replay import saved
import trade_replay as tr


def lesson(n):
    return load(next(EXAMPLES.glob(f'{n}_*.py')))


class StrategyLabs(unittest.TestCase):
    def test_zscore_excludes_signal_close_from_reference_distribution(self):
        close = pd.Series([100.0, 102.0] * 10 + [97.0])
        module = lesson(136)
        out = module.decide(pd.DataFrame({'Adj Close': close}))
        expected = (97 - 101) / np.std(close.iloc[:20], ddof=1)
        self.assertAlmostEqual(out[module.SCORE].iloc[-1], expected)
        self.assertEqual(out['Rule state'].iloc[-1], 'Enter')
        self.assertTrue(out['Rule state'].iloc[:20].eq('Unavailable').all())

    def test_undefined_rsi_and_range_are_not_oversold(self):
        flat = pd.DataFrame({'Adj Close': [100, 100, 100], 'High': 100, 'Low': 100, 'Close': 100})
        for n in (137, 140):
            m = lesson(n)
            self.assertTrue(m.decide(flat)['Rule state'].eq('Unavailable').all())
        self.assertEqual(lesson(137).decide(pd.DataFrame({'Adj Close': [100, 99, 98]}))['Rule state'].iloc[-1], 'Enter')

    def test_floor_reclaim_and_breakout_require_distinct_events(self):
        m = lesson(143)
        b = pd.DataFrame({'Low': [100.0]*10 + [98], 'Close': [101.0]*10 + [100]})
        self.assertEqual(m.decide(b)['Rule state'].iloc[-1], 'Enter')
        b.loc[10, 'Close'] = 99
        self.assertEqual(m.decide(b)['Rule state'].iloc[-1], 'Cash')
        b = pd.DataFrame({'High': [101.0]*20 + [105], 'Close': [100.0]*20 + [104]})
        self.assertEqual(lesson(146).decide(b)['Rule state'].iloc[-1], 'Enter')

    def test_all_rule_readings_match_as_of_prefixes(self):
        # Include early warm-up, a major 2025 price break and the last evaluation month.
        for n in range(136, 151):
            path = next(EXAMPLES.glob(f'{n}_*.py'))
            with self.subTest(lesson=path.stem):
                m = load(path)
                bars = tr.checked_bars(saved(path)[0])
                full = m.decide(bars)
                for end in [bars.index[9], '2025-04-04', '2025-12-01']:
                    pd.testing.assert_frame_equal(m.decide(bars.loc[:end]), full.loc[:end])
                if n == 150:
                    r = m.explore(saved(path)[0])
                    self.assertEqual(r.Branch.nunique(), 2)
                    self.assertAlmostEqual(r.groupby('Branch')['Net USD'].sum().sum(), r['Equity USD'].iloc[-1] - tr.START_USD)
