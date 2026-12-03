"""An apparently complete cross-section can hide a missing trading session."""

import unittest

import pandas as pd
from ml_research import dataset
from sector_replay import load_panel


class SectorResearchCalendar(unittest.TestCase):
    def test_independent_dates_prevent_moving_sector_entry(self):
        panel, _ = load_panel()
        calendar = panel.Date.drop_duplicates().sort_values().tolist()
        date = "2025-05-12"
        missing = panel.loc[panel.Date.ne(date)]
        assert missing.groupby("Date").Ticker.nunique().eq(11).all()

        baseline = dataset(panel)
        pd.testing.assert_frame_equal(
            baseline, dataset(panel, expected_sessions=calendar)
        )

        def health_care_outcome(rows):
            return rows.loc[
                rows["Signal date"].eq("2025-05-09") & rows.Ticker.eq("XLV")
            ].iloc[0]

        scheduled = health_care_outcome(baseline)
        shifted = health_care_outcome(dataset(missing))
        assert scheduled.Exit == shifted.Exit == "2025-05-19"
        assert scheduled.Entry == date
        assert shifted.Entry == "2025-05-13"
        self.assertAlmostEqual(scheduled["Relative bp"], -278.79561919)
        self.assertAlmostEqual(shifted["Relative bp"], 32.70632654)

        with self.assertRaisesRegex(ValueError, "missing: 2025-05-12"):
            dataset(missing, expected_sessions=calendar)
