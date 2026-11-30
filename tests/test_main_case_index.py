"""Keep the main README's runnable offline examples connected to their lessons."""

from contextlib import redirect_stdout
from io import StringIO
import re
import runpy
import sys
import unittest
from unittest.mock import patch

from test_course import EXAMPLES, ROOT

import lab


COMMAND = re.compile(r" \x60examples/([0-9]{2,3}_[a-z0-9_]+)\.py (--[a-z-]+-case)\x60 \|$")
LESSON = re.compile(r"\[Lab ([0-9]{2,3})\]\(lessons/([0-9]{2,3}_[a-z0-9_]+)\.html#theory\)")


class MainCaseIndex(unittest.TestCase):
    def test_indexed_cases_open_the_correct_lesson_and_run_without_saved_or_live_data(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        _, section, body = text.partition("### Quick offline case studies\n")
        self.assertTrue(section, "missing main README offline case index")
        table = body.split("\n## ", 1)[0]
        entries = [line for line in table.splitlines() if line.startswith("| **")]
        self.assertTrue(entries, "no runnable cases in the main README")
        seen = set()
        for line in entries:
            with self.subTest(entry=line):
                command, lesson = COMMAND.search(line), LESSON.search(line)
                self.assertIsNotNone(command, "expected a numbered local example and a case flag")
                self.assertIsNotNone(lesson, "expected a numbered lesson link to its theory")
                stem, flag = command.groups()
                number, lesson_stem = lesson.groups()
                self.assertEqual(stem, lesson_stem)
                self.assertEqual(int(stem.split("_", 1)[0]), int(number))
                self.assertNotIn((stem, flag), seen, "duplicate command in the index")
                seen.add((stem, flag))

                page = ROOT / "lessons" / f"{stem}.html"
                self.assertIn('id="theory"', page.read_text(encoding="utf-8"))
                script = EXAMPLES / f"{stem}.py"
                output = StringIO()
                with (
                    patch.object(sys, "argv", [str(script), flag]),
                    patch.object(lab, "run", side_effect=AssertionError("case fell back to the ordinary lab")),
                    redirect_stdout(output),
                ):
                    runpy.run_path(str(script), run_name="__main__")
                lines = output.getvalue().splitlines()
                self.assertGreater(len(lines), 1, "expected a labeled worked result")
                self.assertIn("original synthetic", lines[0].lower())
