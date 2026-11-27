"""Small numerical counterexamples for the new tracks; no Yahoo requests."""
import unittest

import pandas as pd

from test_course import EXAMPLES, load


def explore(n, frame):
    return load(next(EXAMPLES.glob(f'{n:02d}_*.py'))).explore(frame.copy())


class AdvancedLabs(unittest.TestCase):
    def test_missing_fiscal_year_is_not_one_year_growth(self):
        f = pd.DataFrame({'Fiscal end': ['2022-06-30', '2024-06-30', '2025-06-30'],
                          'TotalRevenue': [100, 120, 180]})
        growth = explore(13, f)['YoY %']
        self.assertTrue(growth.iloc[:2].isna().all())
        self.assertAlmostEqual(growth.iloc[-1], 50)

    def test_zero_activity_is_not_balanced_revision_breadth(self):
        f = pd.DataFrame({'upLast30days': [0, 1, 3], 'downLast30days': [0, 1, 1]})
        breadth = explore(21, f)['Net breadth %']
        self.assertTrue(pd.isna(breadth.iloc[0]))
        self.assertEqual(breadth.iloc[1:].tolist(), [0, 50])

    def test_partial_holdings_overlap_does_not_renormalize(self):
        f = pd.DataFrame({'Symbol': ['A','B','C'], 'SPY': [0.10, 0.03, None], 'QQQ': [0.04, 0.06, 0.12]})
        self.assertAlmostEqual(explore(30, f)['Cumulative overlap %'].iloc[-1], 7.0)

    def test_intraday_average_restarts_at_session_boundary(self):
        price = [10, 14, 9]
        f = pd.DataFrame({'Bar start': ['2025-04-07T09:30:00-04:00', '2025-04-07T09:45:00-04:00',
                                        '2025-04-08T09:30:00-04:00'], 'High': price, 'Low': price,
                          'Close': price, 'Volume': [3, 1, 2]})
        self.assertEqual(explore(34, f)['VWAP proxy'].tolist(), [10, 11, 9])

    def test_beta_requires_nonconstant_benchmark(self):
        f = pd.DataFrame({'Date': ['a','b','c','d'], 'SPY': [10]*4, 'QQQ': [10,11,12,10]})
        row = explore(41, f).iloc[0]
        self.assertEqual(row['Paired returns'], 3)
        self.assertTrue(pd.isna(row['QQQ beta vs SPY']))

    def test_iv_gap_compares_only_matching_contracts(self):
        f = pd.DataFrame({'Expiry': ['A','A','B'], 'strike': [100]*3, 'Side': ['call','put','put'],
                          'impliedVolatility': [0.20, 0.24, 0.29]})
        gap = explore(45, f).set_index('Expiry')['Put minus call pp']
        self.assertAlmostEqual(gap['A'], 4)
        self.assertTrue(pd.isna(gap['B']))

    def test_capstone_suppresses_only_metrics_that_depend_on_failed_coverage(self):
        f = pd.DataFrame({'Date': pd.date_range('2025-01-01', periods=21).strftime('%Y-%m-%d'),
                          'SPY': [float(v) for v in range(100,121)], 'QQQ': range(100,142,2), 'IWM': [80.0]*21})
        f.loc[10,'IWM'] = None  # interior missing close; TLT is absent entirely
        rows = explore(50, f).set_index('Ticker')
        self.assertAlmostEqual(rows.loc['QQQ','Excess vs SPY pp'], 20.0)
        self.assertEqual(rows.loc['IWM','Usable closes'], 20)
        self.assertEqual(rows.loc['TLT','Usable closes'], 0)
        self.assertTrue(rows.loc[['IWM','TLT'],'20-interval return %'].isna().all())
        f.loc[5,'SPY'] = float('inf')
        rows = explore(50, f).set_index('Ticker')
        self.assertTrue(rows['Excess vs SPY pp'].isna().all())
        self.assertEqual(rows.loc['QQQ','Status'], 'complete')
        self.assertAlmostEqual(rows.loc['QQQ','20-interval return %'], 40.0)

    def test_scorecard_detects_duplicate_on_window_boundary(self):
        dates = pd.bdate_range('2025-01-02', periods=21).strftime('%Y-%m-%d').tolist()
        duplicated = pd.DataFrame({'Date': [dates[0], *dates], 'SPY': 100.0})
        with self.assertRaisesRegex(ValueError, 'unique'):
            explore(50, duplicated)

    def test_near_zero_iv_is_visible_but_not_a_comparable_estimate(self):
        f = pd.DataFrame({'Expiry': 'A', 'Side': ['call','put'] * 3,
                          'strike': [100,100,101,101,102,102], 'Spot': 100, 'Days': 7,
                          'Target': 7, 'bid': 1., 'ask': 2.,
                          'impliedVolatility': [1e-5,.20,.25,1e-6,.00002,.02]})
        pairs = explore(45, f)
        self.assertAlmostEqual(pairs['Call IV %'].iloc[0], .001)
        self.assertTrue(pairs['Put minus call pp'].iloc[:2].isna().all())
        self.assertAlmostEqual(pairs['Put minus call pp'].iloc[2], 1.998)
        for number in (11, 46):
            rows = explore(number, f.loc[f.Side == 'call']).set_index('strike')
            with self.subTest(number=number):
                self.assertTrue(pd.isna(rows.loc[100, 'Screened IV %']))
                self.assertEqual(rows.loc[101, 'Screened IV %'], 25)
