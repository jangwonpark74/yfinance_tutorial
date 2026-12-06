import sys
import unittest
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class Terminology(unittest.TestCase):
    def test_every_example_has_specific_terminology(self):
        from terminology import TERMINOLOGY

        examples = {p.stem for p in (ROOT / "examples").glob("[0-9]*_*.py")}
        self.assertEqual(set(TERMINOLOGY), examples)
        for stem, entries in TERMINOLOGY.items():
            with self.subTest(lesson=stem):
                self.assertGreaterEqual(len(entries), 2)
                self.assertEqual(len({term for term, _ in entries}), len(entries))
                self.assertTrue(
                    all(term.strip() and meaning.strip() for term, meaning in entries)
                )

    def test_lesson_terms_preserve_model_notes_and_add_elaborations(self):
        import build_site
        from terminology import TERMINOLOGY

        course = build_site.load_course()
        for lesson in course:
            with self.subTest(lesson=lesson.path.stem):
                self.assertTrue(
                    set(TERMINOLOGY[lesson.path.stem]) <= set(lesson.model_terms)
                )

        from examples.lab_ids import new_id

        first_trade = course[new_id(112) - 1]
        self.assertIn("Opening limit", dict(first_trade.model_terms))
        page = build_site.lesson_page(first_trade, course)
        terms = page.split('id="terminology"', 1)[1].split("</section>", 1)[0]
        for name, _ in first_trade.model_terms:
            self.assertTrue(
                f"<dt>{escape(name)}</dt>" in terms, f"Missing term: {name}"
            )
