"""Numerical counterexamples for the 60/40 tail-risk case study. No Yahoo calls."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load, original_example

from examples.practice_data import practice_frame


def lesson(number):
    return load(original_example(number))


class TailRiskLabs(unittest.TestCase):
    def test_exact_tail_mass_shares_a_tied_boundary(self):
        from examples.tail_risk import empirical_tail

        losses = np.array([8, 4, 4, 0, -3])
        var, es, weights = empirical_tail(losses, alpha=0.3)  # 1.5 scenario-days
        self.assertEqual(var, 4)
        np.testing.assert_allclose(weights, [2 / 3, 1 / 6, 1 / 6, 0, 0])
        self.assertAlmostEqual(es, (8 + 0.5 * 4) / 1.5)
        np.testing.assert_allclose(empirical_tail([-2, -2, -2])[0:2], [-2, -2])
        # Changing to 7% of 100 days must not admit an eighth day through float rounding.
        self.assertEqual(empirical_tail(np.arange(1, 101), alpha=0.07)[0], 94.0)

    def test_short_history_can_allocate_all_es_weight_to_one_day(self):
        case = lesson(55).sample_size_case().set_index("Observations")
        self.assertEqual(case.index.tolist(), [10, 20, 40])
        np.testing.assert_allclose(case["Tail mass (days)"], [0.5, 1, 2])
        np.testing.assert_allclose(case["Worst loss %"], 12)
        np.testing.assert_allclose(case["Second-worst loss %"], 4)
        np.testing.assert_allclose(
            case["Worst day share of ES weight %"], [100, 100, 50]
        )
        np.testing.assert_allclose(case["Exact ES %"], [12, 12, 8])

    def test_tied_tail_attribution_does_not_predict_reallocation(self):
        result = lesson(154).reweight_case().set_index("Allocation")
        np.testing.assert_allclose(result["SPY weight %"], [59, 60, 61])
        np.testing.assert_allclose(result["SPY-only tail weight %"], [0, 50, 100])
        np.testing.assert_allclose(result["TLT-only tail weight %"], [100, 50, 0])
        np.testing.assert_allclose(
            result.loc["Baseline", ["SPY component pp", "TLT component pp"]], [3, 3]
        )
        expected = [0.41 * 15, 6, 0.61 * 10]
        np.testing.assert_allclose(result["Portfolio ES %"], expected)
        np.testing.assert_allclose(
            result["SPY component pp"] + result["TLT component pp"], expected
        )

    def test_bond_can_offset_es_even_with_positive_standalone_risk(self):
        losses = pd.DataFrame(
            {"TLT": [-2.0, 3.0, 3.0, 3.0], "SPY": [8.0, 0.0, 0.0, 0.0]}
        )
        out = lesson(154).attribute(losses).set_index("Asset")
        self.assertAlmostEqual(out.loc["TLT", "Component ES pp"], -0.8)
        self.assertAlmostEqual(out.loc["TLT", "Weighted standalone pp"], 1.2)
        self.assertAlmostEqual(
            out["Component ES pp"].sum(), out["Portfolio ES %"].iloc[0]
        )
        self.assertAlmostEqual(out["Portfolio ES %"].iloc[0], 4.0)

    def test_forecasts_use_the_previous_scale_and_only_past_scenarios(self):
        from examples.tail_risk import DECAY, SEED, prior_sigma

        losses = np.r_[np.tile([-1.0, 1.0], SEED), 4.0, -1.0]
        scales = prior_sigma(losses)
        self.assertTrue(np.isnan(scales[:SEED]).all())
        np.testing.assert_allclose(scales[SEED:-1], 1.0)  # 4 cannot scale itself
        self.assertAlmostEqual(scales[-1], np.sqrt(DECAY + (1 - DECAY) * 4**2))
        with self.assertRaisesRegex(ValueError, "volatility"):
            prior_sigma(np.zeros(2 * SEED))

        bars = practice_frame(73)
        forecast = lesson(155).explore
        tape = forecast(bars)
        first = tape.iloc[0]
        expected = bars.loc[bars.Date.str.startswith("2024"), "Date"].tolist()
        self.assertEqual(tape["Outcome date"].tolist(), expected)
        attribution = lesson(154).explore(bars)
        self.assertTrue(attribution["As of"].eq(first["As of"]).all())
        self.assertAlmostEqual(attribution["Component ES pp"].sum(), first["Raw ES %"])
        earlier = bars.loc[bars.Date <= expected[0]].copy()
        pd.testing.assert_frame_equal(forecast(earlier), tape.iloc[:1])
        earlier.loc[earlier.Date == expected[0], "SPY"] *= 0.8
        shocked = forecast(earlier).iloc[0]
        pd.testing.assert_series_equal(first.drop("Loss %"), shocked.drop("Loss %"))
        self.assertGreater(shocked["Loss %"], first["Loss %"])
        with self.assertRaisesRegex(ValueError, "history"):
            forecast(bars.loc[bars.Date >= "2023-12-01"])

    def test_filter_can_rank_a_smaller_old_loss_as_the_larger_shock(self):
        lab = lesson(155)
        # Seed variance is one. The 4% shock came first, the 5% loss came in a less quiet market.
        losses = np.array([1.0, -1.0, 4.0, 5.0, 1.0, 7.0])
        prices = 100 * np.r_[1.0, np.cumprod(1 - losses / 100)]
        bars = pd.DataFrame(
            {
                "Date": [
                    "2023-12-20",
                    "2023-12-21",
                    "2023-12-22",
                    "2023-12-26",
                    "2023-12-27",
                    "2023-12-29",
                    "2024-01-02",
                ],
                "SPY": prices,
                "TLT": prices,
            }
        )
        with patch.object(lab.risk, "SEED", 2), patch.object(lab.risk, "WINDOW", 3):
            row = lab.explore(bars).iloc[0]
        variance = 0.94 * (0.94 * (0.94 + 0.06 * 4**2) + 0.06 * 5**2) + 0.06 * 1**2
        self.assertAlmostEqual(row["Raw ES %"], 5.0)
        self.assertAlmostEqual(row["Filtered ES %"], 4 * np.sqrt(variance))

    def test_filtered_ranking_changes_separately_from_forecast_scale(self):
        result = lesson(155).scale_case().set_index("Model")
        raw, low, high = (
            result.loc[name] for name in ("Raw", "Filtered at 1%", "Filtered at 2%")
        )
        np.testing.assert_allclose(raw[["VaR %", "ES %"]], [4, (5 + 0.5 * 4) / 1.5])
        np.testing.assert_allclose(low[["VaR %", "ES %"]], [2, (8 + 0.5 * 2) / 1.5])
        np.testing.assert_allclose(high[["VaR %", "ES %"]], 2 * low[["VaR %", "ES %"]])
        shares = ["5% historical loss tail share %", "4% historical loss tail share %"]
        np.testing.assert_allclose(raw[shares], 100 * np.array([1, 0.5]) / 1.5)
        np.testing.assert_allclose(low[shares], 100 * np.array([0.5, 1]) / 1.5)
        pd.testing.assert_series_equal(high[shares], low[shares], check_names=False)
        self.assertLess(low["VaR %"], raw["VaR %"])
        self.assertGreater(low["ES %"], raw["ES %"])

    def test_exact_conditional_adjacency_counts_match_enumeration(self):
        from collections import Counter
        from itertools import combinations
        from math import comb

        module = lesson(156)
        for sessions in range(1, 9):
            for hits in range(sessions + 1):
                enumerated = Counter(
                    sum(b - a == 1 for a, b in zip(tape, tape[1:]))
                    for tape in combinations(range(sessions), hits)
                )
                self.assertEqual(module.adjacency_counts(sessions, hits), enumerated)
        for hits, chance in ((13, 0.5218924639555304), (14, 0.4667734865036022)):
            self.assertAlmostEqual(
                module.adjacency_counts(252, hits)[0] / comb(252, hits), chance
            )
        audit = module.adjacency_case()
        self.assertEqual(audit["Placements at count"].tolist(), [2380, 17])
        self.assertEqual(audit["Total placements"].tolist(), [4845, 4845])
        np.testing.assert_allclose(audit["At least this many %"], [100, 1700 / 4845])

    def test_missing_session_can_create_a_false_breach_cluster(self):
        cluster = lesson(156)
        complete, calendar = cluster.missing_session_prices()
        table = cluster.missing_session_case()
        self.assertEqual(table["Hit tape"].tolist(), ["1010", "1010", "110", "110"])
        self.assertEqual(table["Adjacent pairs"].tolist(), [0, 0, 1, 1])
        self.assertEqual(
            table["Thursday forecast as of"].tolist(),
            ["2024-01-03", "2024-01-03", "2024-01-02", "2024-01-02"],
        )
        np.testing.assert_allclose(table["Thursday loss %"], 5.0)
        gapped = complete.loc[complete.Date.ne("2024-01-03")]
        unexpected = complete.copy()
        unexpected.loc[unexpected.Date.eq("2024-01-03"), "Date"] = "2024-01-01"
        no_warmup_close = complete.iloc[1:]
        for number in (154, 155, 156, 157):
            query = lesson(number).explore
            with self.subTest(lab=number):
                pd.testing.assert_frame_equal(
                    query(complete), query(complete, expected_sessions=calendar)
                )
                with self.assertRaisesRegex(ValueError, "missing: 2024-01-03"):
                    query(gapped, expected_sessions=calendar)
                with self.assertRaisesRegex(ValueError, "unexpected: 2024-01-01"):
                    query(unexpected, expected_sessions=calendar)
                with self.assertRaisesRegex(ValueError, "missing: " + calendar[0]):
                    query(no_warmup_close, expected_sessions=calendar)

    def test_discrete_var_ties_bracket_nominal_tail_probability(self):
        result = load(next(EXAMPLES.glob("74_*.py"))).cutoff_case().iloc[0]
        self.assertEqual(result["VaR %"], 6)
        self.assertEqual(result["ES %"], 7)
        self.assertEqual(result["Strict hit %"], 2.5)
        self.assertEqual(result["Inclusive hit %"], 7.5)
        self.assertEqual(result["Tail probability from ties %"], 2.5)
        self.assertEqual(result["Total tail probability %"], 5)

    def test_identical_coverage_can_hide_clusters_or_undefined_transitions(self):
        diagnostics = lesson(156).diagnostics
        spaced = diagnostics([0, 0, 1, 0, 0] * 4)
        bunched = diagnostics([0] * 6 + [1] * 4 + [0] * 10)
        self.assertEqual(spaced["Coverage LR"], bunched["Coverage LR"])
        self.assertEqual(spaced["Hit after hit %"], 0.0)
        self.assertEqual(bunched["Hit after hit %"], 75.0)
        self.assertGreater(bunched["Independence LR"], spaced["Independence LR"])
        self.assertEqual(sum(bunched[k] for k in ("n00", "n01", "n10", "n11")), 19)
        quiet = diagnostics([0] * 20)
        self.assertTrue(np.isfinite(quiet["Coverage LR"]))
        self.assertTrue(np.isnan(quiet["Independence LR"]))
        self.assertTrue(np.isnan(quiet["Hit after hit %"]))

    def test_joint_score_sees_severity_and_differences_do_not_depend_on_units(self):
        score = lesson(157).fz0
        loss = np.array([0.0] * 19 + [10.0])
        accurate = score(loss, 2.0, 10.0)
        shallow = score(loss, 2.0, 4.0)  # same VaR, same hit count
        self.assertLess(accurate.mean(), shallow.mean())
        self.assertAlmostEqual(shallow[-1] - shallow[0], (10 - 2) / (0.05 * 4))
        np.testing.assert_allclose(
            score(loss / 100, 0.02, 0.04) - score(loss / 100, 0.02, 0.10),
            shallow - accurate,
        )
        for var, es in [(0.0, 0.0), (3.0, 2.0)]:
            with self.subTest(var=var, es=es), self.assertRaises(ValueError):
                score(loss, var, es)

    def test_paired_score_attribution_reconciles_to_overall_mean(self):
        result = lesson(157).score_case().set_index("Outcome group")
        self.assertEqual(result.Dates.tolist(), [19, 0, 1, 20])
        quiet = (1 / 2 + np.log(2) - 1) - (2 / 3 + np.log(3) - 1)
        breach = quiet + 5 / (0.05 * 2) - 4 / (0.05 * 3)
        np.testing.assert_allclose(
            result["Contribution to full mean"],
            [0.95 * quiet, 0.0, 0.05 * breach, 0.95 * quiet + 0.05 * breach],
        )
        self.assertTrue(np.isnan(result.at["One breaches", "Group mean B minus A"]))
        self.assertAlmostEqual(
            result.at["Neither breaches", "Group mean B minus A"], quiet
        )
        self.assertAlmostEqual(
            result.iloc[:3]["Contribution to full mean"].sum(),
            result.at["All dates", "Group mean B minus A"],
        )
        self.assertLess(quiet, 0.0)
        self.assertGreater(result.at["All dates", "Group mean B minus A"], 0.0)

    def test_short_score_replay_withholds_only_intervals_for_unsupported_block_lengths(
        self,
    ):
        module = lesson(157)
        bars = practice_frame(75)
        dates = bars.loc[bars.Date.str.startswith("2024"), "Date"]
        for n, supported in ((1, []), (20, [1, 5]), (39, [1, 5]), (40, [1, 5, 20])):
            with self.subTest(sessions=n):
                sample = bars.loc[bars.Date.le(dates.iloc[n - 1])]
                scorecard = module.explore(sample).set_index("Block (days)")
                self.assertTrue(scorecard.Sessions.eq(n).all())
                self.assertTrue(scorecard["Last outcome"].eq(dates.iloc[n - 1]).all())
                expected = module.risk.forecasts(sample)
                raw = module.fz0(
                    expected["Loss %"], expected["Raw VaR %"], expected["Raw ES %"]
                )
                filt = module.fz0(
                    expected["Loss %"],
                    expected["Filtered VaR %"],
                    expected["Filtered ES %"],
                )
                np.testing.assert_allclose(
                    scorecard["Mean difference"], (filt - raw).mean()
                )
                for field in ("Lower 95%", "Upper 95%"):
                    self.assertEqual(
                        scorecard.index[scorecard[field].notna()].tolist(), supported
                    )
                for block in supported:
                    np.testing.assert_allclose(
                        scorecard.loc[block, ["Lower 95%", "Upper 95%"]].to_numpy(
                            dtype=float
                        ),
                        module.q.paired_interval(filt - raw, block),
                    )

    def test_a_threshold_tie_is_not_a_hit_and_identical_forecasts_have_zero_spread(
        self,
    ):
        coverage, compare = lesson(156), lesson(157)
        tape = lesson(155).explore(practice_frame(73)).iloc[:60].copy()
        tape["Raw VaR %"] = tape["Filtered VaR %"] = tape["Loss %"] = 1.0
        tape["Raw ES %"] = tape["Filtered ES %"] = 2.0
        with patch.object(coverage.risk, "forecasts", return_value=tape):
            self.assertTrue(coverage.explore(None)["Hits"].eq(0).all())
            result = compare.explore(None)
        self.assertTrue(result["Sessions"].eq(len(tape)).all())
        np.testing.assert_array_equal(
            result[["Mean difference", "Lower 95%", "Upper 95%"]],
            np.zeros((len(result), 3)),
        )
