"""New lab IDs identify the same example, sample, page and classroom case."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RenumberedCourse(unittest.TestCase):
    def test_new_ids_cover_all_original_labs_once_in_the_learning_order(self):
        from lab_ids import ORIGINAL_IDS, new_id, original_id

        from curriculum import STAGES, TRACK_LABS, learning_order

        self.assertEqual(len(ORIGINAL_IDS), 220)
        self.assertEqual(set(ORIGINAL_IDS), set(range(1, 221)))
        self.assertEqual(learning_order(), tuple(range(1, 221)))
        self.assertEqual(
            tuple(
                number
                for stage in STAGES
                for track in stage.tracks
                for number in TRACK_LABS[track]
            ),
            learning_order(),
        )
        for number, old in enumerate(ORIGINAL_IDS, 1):
            with self.subTest(number=number):
                self.assertEqual(new_id(old), number)
                self.assertEqual(original_id(number), old)

    def test_canonical_files_and_sample_ids_match_new_numbers(self):
        scripts = sorted((ROOT / "examples").glob("[0-9]*_*.py"))
        samples = sorted((ROOT / "samples").glob("[0-9]*_*.json"))
        pages = sorted((ROOT / "lessons").glob("[0-9]*_*.html"))
        self.assertEqual(len(scripts), 220)
        self.assertEqual({p.stem for p in scripts}, {p.stem for p in samples})
        self.assertEqual({p.stem for p in scripts}, {p.stem for p in pages})
        for number, script in enumerate(
            sorted(scripts, key=lambda p: int(p.stem.split("_", 1)[0])), 1
        ):
            with self.subTest(number=number):
                self.assertTrue(script.stem.startswith(f"{number:02d}_"))
                sample = json.loads(
                    (ROOT / "samples" / f"{script.stem}.json").read_text()
                )
                self.assertEqual(sample["lesson"], script.stem)

    def test_numbered_results_follow_the_new_ids(self):
        import pandas as pd
        from lab_ids import new_id

        for name, old_range in (
            ("ml_trading_summary.csv", range(112, 136)),
            ("strategy_trading_summary.csv", range(136, 151)),
        ):
            with self.subTest(name=name):
                frame = pd.read_csv(ROOT / "assets" / name)
                self.assertEqual(frame["Lab"].tolist(), [new_id(n) for n in old_range])
                for lab_number, stem in zip(frame["Lab"], frame["Lesson"]):
                    (script,) = (ROOT / "examples").glob(f"{lab_number:02d}_*.py")
                    self.assertIn(
                        stem, (ROOT / "lessons" / f"{script.stem}.html").read_text()
                    )
