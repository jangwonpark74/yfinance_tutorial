"""Prune overlapping lessons from the default path without erasing evidence."""

import re
import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import build_site
from curriculum import PRUNED_LABS, learning_order, primary_order
from examples import run_primary
from student_edition import build as student

ROOT = Path(__file__).resolve().parents[1]
PRUNED = (
    58,
    60,
    63,
    64,
    81,
    83,
    88,
    90,
    94,
    95,
    98,
    101,
    102,
    111,
    112,
    115,
    117,
    139,
    140,
    143,
    144,
    145,
    146,
    147,
    148,
    152,
    153,
    154,
    156,
    157,
    159,
    160,
    164,
    166,
    168,
    169,
    170,
    171,
    174,
    202,
    203,
    204,
    213,
    219,
)


class PrimaryCourse(unittest.TestCase):
    def test_pruning_is_exact_and_preserves_full_numbered_references(self):
        self.assertEqual(PRUNED_LABS, PRUNED)
        self.assertEqual(len(primary_order()), 179)
        self.assertEqual(learning_order(), tuple(range(1, 224)))
        self.assertEqual(set(primary_order()) | set(PRUNED_LABS), set(learning_order()))
        self.assertFalse(set(primary_order()) & set(PRUNED_LABS))
        for essential in (
            138,
            142,
            149,
            150,
            151,
            155,
            158,
            161,
            162,
            172,
            173,
            176,
            221,
            222,
            223,
        ):
            self.assertIn(essential, primary_order())

    def test_primary_runner_is_offline_ordered_and_fails_on_a_bad_lab(self):
        paths = run_primary.scripts(root=ROOT)
        self.assertEqual(
            tuple(int(p.stem.split("_", 1)[0]) for p in paths), primary_order()
        )
        call = Mock()
        with redirect_stdout(StringIO()):
            run_primary.run(root=ROOT, python="test-python", call=call)
        self.assertEqual(call.call_count, 179)
        self.assertEqual(call.call_args_list[-1].args[0][1], str(paths[-1]))
        self.assertTrue(
            all(
                item.kwargs == {"cwd": ROOT, "check": True}
                for item in call.call_args_list
            )
        )
        call = Mock(side_effect=subprocess.CalledProcessError(1, "test-python"))
        with (
            self.assertRaises(subprocess.CalledProcessError),
            redirect_stdout(StringIO()),
        ):
            run_primary.run(root=ROOT, python="test-python", call=call)
        call.assert_called_once()
        with self.assertRaisesRegex(ValueError, "exactly one"):
            run_primary.scripts(root=ROOT / "absent")

    def test_both_indexes_separate_primary_lessons_from_the_optional_archive(self):
        course = build_site.load_course()
        for page in (build_site.home(course), student.start_page(course)):
            listed = re.findall(r'class="lab-row" href="([^"]+)"', page)
            archived = re.findall(r'class="archive-row" href="([^"]+)"', page)
            self.assertEqual(
                [int(Path(href).stem.split("_")[0]) for href in listed],
                list(primary_order()),
            )
            self.assertEqual(
                [int(Path(href).stem.split("_")[0]) for href in archived], list(PRUNED)
            )
            self.assertIn("179 guided labs", page)
            self.assertIn("44 optional comparison labs", page)
        by_number = {item.number: item for item in course}
        earlier, later = build_site.lesson_neighbors(by_number[138], course)
        self.assertEqual((earlier.number, later.number), (137, 141))
        earlier, later = build_site.lesson_neighbors(by_number[163], course)
        self.assertEqual((earlier.number, later.number), (162, 165))

    def test_optional_pages_link_back_to_the_archive_in_both_editions(self):
        course = build_site.load_course()
        by_number = {item.number: item for item in course}
        for page in (
            build_site.lab_layout(by_number[139], course, "", ()),
            student.lesson_page(by_number[139], course),
        ):
            self.assertIn("Optional comparison", page)
            self.assertIn("../index.html#optional-archive", page)
        guided = build_site.lab_layout(by_number[138], course, "", ())
        self.assertNotIn("Optional comparison", guided)
