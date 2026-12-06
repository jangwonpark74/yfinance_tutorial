"""Sector comparisons must not publish a source label their inputs contradict."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import sector_replay as sectors

ROOT = Path(__file__).resolve().parents[1]


class SectorSnapshotProvenance(unittest.TestCase):
    def test_snapshot_refuses_contradictory_source_metadata(self):
        original = json.loads(sectors.SNAPSHOT.read_text())
        self.assertEqual(sectors.load_panel()[1], original["captured_utc"])
        bad_fields = {
            "provider": sectors.lab.PROVIDER,
            "yfinance_version": "wrong",
            "captured_utc": "2026-11-27T17:08:41+09:00",
            "currency": "EUR",
            "scenario": "classroom-v1",
            "auto_adjust": True,
            "start_inclusive": "2023-01-01",
            "end_exclusive": "2025-01-01",
            "columns": ["Date", "Ticker"],
        }
        with TemporaryDirectory() as directory:
            snapshot = Path(directory) / "sectors.json"
            with patch.object(sectors, "SNAPSHOT", snapshot):
                for key, bad in bad_fields.items():
                    with (
                        self.subTest(field=key),
                        self.assertRaisesRegex(ValueError, "sector snapshot"),
                    ):
                        snapshot.write_text(json.dumps({**original, key: bad}))
                        sectors.load_panel()

    def test_snapshot_rejects_duplicate_provenance_field(self):
        original = sectors.SNAPSHOT.read_text()
        with TemporaryDirectory() as directory:
            snapshot = Path(directory) / "sectors.json"
            snapshot.write_text(
                original.replace('"provider":', '"provider":"forged","provider":', 1)
            )
            with (
                patch.object(sectors, "SNAPSHOT", snapshot),
                self.assertRaisesRegex(ValueError, "duplicate"),
            ):
                sectors.load_panel()

    def test_sector_calendar_rejects_a_spoofed_spy_reference(self):
        panel, _ = sectors.load_panel()
        reference = ROOT / "samples/138_ridge_cost_hurdle.json"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            sample = root / "samples/138_ridge_cost_hurdle.json"
            sample.parent.mkdir()
            altered = json.loads(reference.read_text())
            altered["provider"] = sectors.lab.PROVIDER
            altered["scenario"] = "classroom-v1"
            del altered["captured_utc"]
            sample.write_text(json.dumps(altered))
            with (
                patch.object(sectors.lab, "ROOT", root),
                self.assertRaisesRegex(ValueError, "historical SPY"),
            ):
                sectors.validate_panel(panel)
