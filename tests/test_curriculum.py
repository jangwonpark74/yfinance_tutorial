"""Keep public lab numbers sequential in both published editions."""

import ast
import re
import unittest
from html import escape

from test_course import ROOT


class Curriculum(unittest.TestCase):
    def test_every_lab_has_a_distinct_reader_title_and_one_learning_path_slot(self):
        from lab_ids import new_id

        from curriculum import STAGES, TITLES, TRACK_LABS, TRACKS, learning_order

        self.assertEqual(set(TITLES), set(range(1, 224)))
        self.assertEqual(len(set(TITLES.values())), 223)
        self.assertEqual(set(TRACKS), set(TRACK_LABS))
        self.assertEqual(
            [track for stage in STAGES for track in stage.tracks], list(TRACKS)
        )
        order = learning_order()
        self.assertEqual(order, tuple(range(1, 224)))
        for earlier, later in (
            (47, 12),
            (12, 50),
            (201, 71),
            (71, 207),
            (93, 111),
            (151, 152),
            (152, 106),
            (111, 153),
            (153, 112),
        ):
            with self.subTest(earlier=earlier, later=later):
                self.assertLess(new_id(earlier), new_id(later))
        for number, title in TITLES.items():
            with self.subTest(lab=number):
                self.assertTrue(title.strip())
                (path,) = (ROOT / "examples").glob(f"{number:02d}_*.py")
                original = (ast.get_docstring(ast.parse(path.read_text())) or "").split(
                    "\n", 1
                )[0]
                self.assertNotEqual(title, original)

    def test_historical_and_student_navigation_follow_the_same_editorial_order(self):
        import build_site as guide
        from curriculum import PRUNED_LABS, learning_order, primary_order
        from student_edition import build as student

        course = guide.load_course()
        by_number = {lab.number: lab for lab in course}
        order = learning_order()
        for number in order:
            route = order if number in PRUNED_LABS else primary_order()
            position = route.index(number)
            lesson = by_number[number]
            page = (ROOT / lesson.url).read_text()
            pager = page.split('<nav class="pager"', 1)[1].split("</nav>", 1)[0]
            self.assertTrue(f"<h1>{escape(lesson.title)}</h1>" in page, number)
            if position:
                self.assertTrue(
                    f"../{by_number[route[position - 1]].url}" in pager, number
                )
            if position + 1 < len(route):
                self.assertTrue(
                    f"../{by_number[route[position + 1]].url}" in pager, number
                )
        for number in (8, 47, 151, 153, 112, 11, 165, 166, 220, 223):
            with self.subTest(lab=number):
                lesson = by_number[number]
                route = order if number in PRUNED_LABS else primary_order()
                after = route[route.index(number) + 1 : route.index(number) + 2]
                before = route[route.index(number) - 1 : route.index(number)]
                page = student.lesson_page(lesson, course)
                if before:
                    self.assertTrue(
                        'href="../' + by_number[before[0]].url + '"' in page, number
                    )
                if after:
                    self.assertTrue(
                        'href="../' + by_number[after[0]].url + '"' in page, number
                    )

    def test_directory_and_capability_map_expose_all_labs_in_learning_order(self):
        from lab_ids import new_id

        import build_site as guide
        from curriculum import (
            PRUNED_LABS,
            STAGE_OF,
            STAGES,
            TRACK_LABS,
            TRACKS,
            learning_order,
            primary_order,
        )
        from student_edition import build as student

        course = guide.load_course()
        _, directory = guide.course_directory(course)
        expected = [course[number - 1].url for number in primary_order()]
        self.assertEqual(
            re.findall(r'class="lab-row" href="([^"]+)"', directory), expected
        )
        self.assertEqual(
            re.findall(r'class="archive-row" href="([^"]+)"', directory),
            [course[number - 1].url for number in PRUNED_LABS],
        )
        for page in (guide.home(course), student.start_page(course)):
            self.assertEqual(page.count('class="stage"'), len(STAGES))
            self.assertIn("Lab numbers", page)
            self.assertIn(guide.COURSE_NAME, page)
            for number in (1, 13, 51, 101, 136, 166, 201):
                with self.subTest(legacy_stage=number):
                    stage = STAGE_OF[new_id(number)]
                    section = page.split(f'id="stage-{stage.slug}"', 1)[1].split(
                        "</section>", 1
                    )[0]
                    self.assertEqual(page.count(f'id="stage-{number}"'), 1)
                    self.assertIn(f'id="stage-{number}"', section)
            for number, labs in TRACK_LABS.items():
                self.assertEqual(number, labs[0])
                self.assertIn(number, TRACKS)
                self.assertEqual(page.count(f'id="track-{number:02d}"'), 1)
        for page in (guide.capabilities(course), student.capability_page(course)):
            self.assertEqual(
                re.findall(r'class="cap-leaf" href="([^"]+)"', page),
                [course[number - 1].url for number in learning_order()],
            )
        self.assertIn("## Market data and timing", guide.financial_review(course))
