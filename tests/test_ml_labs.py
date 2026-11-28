"""Financial ML timing and score contracts; no Yahoo requests or fixed market outcomes."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from test_course import EXAMPLES, load
import ml_input as ml


def explore(n, f):
    return load(next(EXAMPLES.glob(f"{n}_*.py"))).explore(f)


def prices(n=350):
    rng = np.random.default_rng(8)
    return pd.DataFrame(
        {
            "Date": pd.bdate_range("2020-01-02", periods=n).strftime("%Y-%m-%d"),
            "SPY": 100 * (1 + rng.normal(0, 0.01, n)).cumprod(),
            "TLT": 80 * (1 + rng.normal(0, 0.008, n)).cumprod(),
        }
    )


class MachineLearningLabs(unittest.TestCase):
    def test_next_close_changes_label_but_not_query_features_or_neighbors(self):
        f = prices()
        rows = ml.dataset(f)
        train, test = ml.split(rows)
        date = test.index[0]
        self.assertLess(train["Outcome date"].max(), date)
        self.assertEqual(rows.index[0], f.Date.iloc[20])
        self.assertEqual(rows.index[-1], f.Date.iloc[-2])
        changed = f.copy()
        changed.loc[f.Date == test["Outcome date"].iloc[0], "SPY"] *= 2
        other = ml.dataset(changed)
        pd.testing.assert_frame_equal(
            rows.loc[:date, ml.FEATURES], other.loc[:date, ml.FEATURES]
        )
        self.assertNotEqual(rows.at[date, ml.TARGET], other.at[date, ml.TARGET])
        a, b = explore(106, f), explore(106, changed)
        pd.testing.assert_frame_equal(
            a.drop(columns="Query realized %"), b.drop(columns="Query realized %")
        )
        self.assertAlmostEqual(a["Forecast %"].iloc[0], a["Next SPY %"].mean())

    def test_return_and_absolute_move_have_different_targets(self):
        f = prices(180)
        f["SPY"] = 100 * (1 + np.resize([0.01, -0.01], len(f))).cumprod()
        ridge = explore(107, f).set_index("Forecast")
        self.assertAlmostEqual(ridge.at["Zero", "MAE pp"], 1)
        self.assertAlmostEqual(ridge.at["Zero", "RMSE pp"], 1)
        self.assertLess(ridge.at["Ridge", "MAE pp"], 0.2)
        forest = explore(109, f)
        np.testing.assert_allclose(forest["Mean predicted %"], 1, atol=1e-10)
        np.testing.assert_allclose(forest["MAE pp"], 0, atol=1e-10)

    def test_calibration_counts_flats_as_non_up_and_empty_bins_as_unknown(self):
        f = prices(120)
        f["SPY"] = np.resize([100.0, 100.0, 110.0], len(f))
        _, test = ml.split(ml.dataset(f))
        with patch.object(
            ml, "up_probability", return_value=pd.Series(0.55, index=test.index)
        ):
            out = explore(108, f)
        self.assertEqual(out["Days"].tolist(), [0, len(test), 0])
        self.assertTrue(out.loc[[0, 2], "Observed up %"].isna().all())
        self.assertAlmostEqual(
            out.loc[1, "Observed up %"], 100 * (test[ml.TARGET] > 0).mean()
        )
        with self.assertRaisesRegex(ValueError, "both up and non-up"):
            ml.up_probability(test.assign(**{ml.TARGET: 0}), test)

    def test_clustering_learns_centers_from_earlier_prices_only(self):
        f = prices()
        _, test = ml.split(ml.dataset(f))
        changed = f.copy()
        changed.loc[f.Date >= test.index[0], "TLT"] *= 1.7
        a, b = explore(110, f), explore(110, changed)
        self.assertTrue(a["Center daily vol %"].is_monotonic_increasing)
        pd.testing.assert_frame_equal(
            a[["Center daily vol %", "Center TLT 5d %", "Train N"]],
            b[["Center daily vol %", "Center TLT 5d %", "Train N"]],
        )
        self.assertEqual(a["Test N"].sum(), len(test))

    def test_walkforward_covers_each_test_date_once_and_uses_fold_base_rate(self):
        f = prices(420)
        rows = ml.dataset(f)
        folds = explore(111, f)
        used = []
        for fold in folds.to_dict("records"):
            earlier = rows[rows["Outcome date"] < fold["First test close"]]
            later = rows.loc[fold["First test close"] : fold["Last test close"]]
            self.assertEqual(fold["Train N"], len(earlier))
            self.assertEqual(fold["Test N"], len(later))
            self.assertEqual(
                fold["Last training outcome"], earlier["Outcome date"].max()
            )
            p = (earlier[ml.TARGET] > 0).mean()
            self.assertAlmostEqual(
                fold["Baseline Brier"],
                ((p - (later[ml.TARGET] > 0).astype(float)) ** 2).mean(),
            )
            self.assertAlmostEqual(
                fold["Skill %"],
                100 * (1 - fold["Model Brier"] / fold["Baseline Brier"]),
            )
            used.extend(later.index)
        self.assertEqual(used, rows.index[252:].tolist())
        changed = f.copy()
        changed.loc[changed.index[-1], "SPY"] *= 2
        pd.testing.assert_frame_equal(folds.iloc[:-1], explore(111, changed).iloc[:-1])
