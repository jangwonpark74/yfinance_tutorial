"""Cross-lab guides teach distinct decisions without duplicating data captures."""

import re
import unittest
from html import escape
from pathlib import Path

import build_site
from curriculum import PRUNED_LABS, learning_order, primary_order
from essential_guides import GUIDES, directory, render
from student_edition import build as student

ROOT = Path(__file__).resolve().parents[1]
ADDITIONAL_ARCHIVE = (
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
    202,
    203,
    204,
    213,
    219,
)


class EssentialGuides(unittest.TestCase):
    def test_full_course_and_incremental_archive_have_exact_decisions(self):
        self.assertEqual(learning_order(), tuple(range(1, 224)))
        self.assertEqual(len(GUIDES), 22)
        self.assertEqual(len(ADDITIONAL_ARCHIVE), 22)
        self.assertEqual(
            tuple(n for n in PRUNED_LABS if n in ADDITIONAL_ARCHIVE), ADDITIONAL_ARCHIVE
        )
        self.assertEqual(len(PRUNED_LABS), 44)
        self.assertEqual(len(primary_order()), 179)
        self.assertEqual(set(primary_order()) | set(PRUNED_LABS), set(learning_order()))
        self.assertFalse(set(primary_order()) & set(PRUNED_LABS))
        self.assertEqual(len({guide.slug for guide in GUIDES}), 22)
        self.assertEqual(len({guide.question for guide in GUIDES}), 22)
        for guide in GUIDES:
            with self.subTest(guide=guide.slug):
                self.assertGreaterEqual(len(guide.labs), 2)
                self.assertTrue(set(guide.labs) <= set(primary_order()))
                for field in (
                    guide.title,
                    guide.question,
                    guide.evidence,
                    guide.exercise,
                    guide.countercheck,
                    guide.limit,
                ):
                    self.assertGreater(len(field.strip()), 45)

    def test_every_guide_is_in_both_indexes_and_both_editions(self):
        course = build_site.load_course()
        classroom = build_site.load_course(practice=True)
        for start in (build_site.home(course), student.start_page(classroom)):
            self.assertIn('id="essential-guides"', start)
            self.assertIn('href="#essential-guides"', start)
            found = re.findall(
                r'class="essential-row" href="(guides/[^"]+\.html)"', start
            )
            self.assertEqual(found, [guide.url for guide in GUIDES])
            self.assertIn("22 essential guides", start)
            self.assertIn("179 guided labs", start)
            self.assertIn("44 optional comparison labs", start)
        for guide in GUIDES:
            with self.subTest(guide=guide.slug):
                for shell, edition, stylesheet in (
                    (build_site.shell, course, "../assets/guide.css"),
                    (student.shell, classroom, "assets/guide.css"),
                ):
                    page = render(guide, edition, shell=shell, stylesheet=stylesheet)
                    self.assertIn(escape(guide.question), page)
                    self.assertIn(escape(guide.countercheck), page)
                    self.assertIn("../index.html#essential-guides", page)
                    for number in guide.labs:
                        lab = edition[number - 1]
                        self.assertIn("../" + lab.url + "#result", page)
                        self.assertIn("../" + lab.url, page)
                        self.assertIn("../examples/" + lab.path.name, page)
                        self.assertIn("../samples/" + lab.path.stem + ".json", page)
                        self.assertIn(
                            "uv run --offline --no-sync python examples/"
                            + lab.path.name,
                            page,
                        )
                    self.assertIn(
                        (
                            "Original synthetic teaching data"
                            if shell is student.shell
                            else "Saved Yahoo sample"
                        ),
                        page,
                    )
                self.assertEqual(
                    (ROOT / guide.url).read_text(),
                    render(guide, course, shell=build_site.shell),
                )
        self.assertIn("22 essential guides", directory(course))

    def test_whole_course_review_cites_each_route_and_archive_decision(self):
        review = (ROOT / "docs/essential-guides-review.md").read_text()
        course = build_site.load_course()
        for guide in GUIDES:
            self.assertIn("../" + guide.url, review)
        for number in ADDITIONAL_ARCHIVE:
            self.assertIn("../" + course[number - 1].url, review)
        for local in re.findall(r"\]\((\.\./[^)#]+)(?:#[^)]*)?\)", review):
            with self.subTest(link=local):
                self.assertTrue((ROOT / "docs" / local).is_file(), local)
