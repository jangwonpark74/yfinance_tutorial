"""A fixed test cutoff does not protect selection from a missing session."""

import importlib
import json
import unittest

import pandas as pd
from test_course import ROOT

lesson = importlib.import_module("124_frozen_selection")


class FrozenSelectionCalendar(unittest.TestCase):
    def test_missing_date_switches_the_frozen_winner_without_a_calendar(self):
        sample = json.loads((ROOT / "samples/124_frozen_selection.json").read_text())
        frame = pd.DataFrame(sample["rows"], columns=sample["columns"])
        expected = frame.Date.tolist()
        full = lesson.explore(frame)
        guarded = lesson.explore(frame, expected_sessions=expected)
        pd.testing.assert_frame_equal(full, guarded)

        missing_date = "2023-11-13"
        gapped = frame.loc[frame.Date.ne(missing_date)]
        changed = lesson.explore(gapped)
        self.assertEqual(
            full["Selection cutoff"].tolist(), changed["Selection cutoff"].tolist()
        )
        self.assertEqual(full.Lookback.tolist(), [100, 100])
        self.assertEqual(changed.Lookback.tolist(), [50, 50])
        self.assertAlmostEqual(full["Rule return %"].iat[0], 28.943539412, places=8)
        self.assertAlmostEqual(changed["Rule return %"].iat[0], 27.709195817, places=8)
        self.assertEqual(full["Observations"].iat[1], changed["Observations"].iat[1])
        self.assertAlmostEqual(full["Rule return %"].iat[1], 6.181310, places=6)
        self.assertAlmostEqual(changed["Rule return %"].iat[1], -1.326887, places=6)
        with self.assertRaisesRegex(ValueError, f"missing: {missing_date}"):
            lesson.explore(gapped, expected_sessions=expected)
