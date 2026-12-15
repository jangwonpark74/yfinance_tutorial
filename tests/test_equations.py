"""Native MathML stays self-contained and preserves the course's TeX."""

import ast
import re
import unittest
from html import unescape
from pathlib import Path
from xml.etree import ElementTree as ET

from equation_markup import markdown, prose

ROOT = Path(__file__).resolve().parents[1]
NS = "http://www.w3.org/1998/Math/MathML"


def Q(s):
    return f"{{{NS}}}{s}"


def equations(html):
    for raw in re.findall(r"<math\b.*?</math>", html, flags=re.S):
        node = ET.fromstring(raw)
        assert node.tag == Q("math")
        yield node


class Equations(unittest.TestCase):
    def test_preserves_tex_and_typesets_math_without_treating_currency_as_math(self):
        source = (
            r"Cash is $100. Inline \(\frac{x}{2}<3\). Display \[\sum_{i=1}^n r_i\]."
        )
        html = prose(source)
        self.assertIn("Cash is $100.", html)
        inline, display = equations(html)
        self.assertEqual(
            [inline.get("display"), display.get("display")], ["inline", "block"]
        )
        self.assertIsNotNone(inline.find(".//" + Q("mfrac")))
        self.assertEqual(inline.find(".//" + Q("annotation")).text, r"\frac{x}{2}<3")
        self.assertEqual(
            display.find(".//" + Q("annotation")).get("encoding"), "application/x-tex"
        )
        self.assertIn(chr(36) + r"\frac{x}{2}<3" + chr(36), markdown(source))
        self.assertIn(chr(36) * 2 + "\n" + r"\sum_{i=1}^n r_i", markdown(source))

    def test_numbered_lesson_docstrings_have_no_hidden_control_characters(self):
        for script in sorted((ROOT / "examples").glob("[0-9]*.py")):
            with self.subTest(lesson=script.name):
                # Inspect the actual Python value, not just the source spelling:
                # an ordinary string's \f can silently turn \frac into a form feed.
                module = ast.parse(
                    script.read_text(encoding="utf-8"), filename=script.name
                )
                doc = ast.get_docstring(module, clean=False)
                if doc is not None:
                    self.assertNotRegex(doc, r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

    def test_convertible_eps_formula_renders_two_fractions(self):
        page = ROOT / "lessons/28_share_dilution.html"
        section = page.read_text().split('id="theory"', 1)[1].split("</section>", 1)[0]
        (block,) = (
            node for node in equations(section) if node.get("display") == "block"
        )
        self.assertEqual(
            block.find(".//" + Q("annotation")).text,
            r"\mathrm{EPS}_{\mathrm{basic}}=\frac{E}{N},\qquad "
            r"\mathrm{EPS}_{\mathrm{if\ converted}}=\frac{E+I}{N+Q}.",
        )
        fractions = block.findall(".//" + Q("mfrac"))
        self.assertEqual(
            [["".join(part.itertext()) for part in frac] for frac in fractions],
            [["E", "N"], ["E+I", "N+Q"]],
        )

    def test_calibration_resolution_example_typesets_both_halves(self):
        page = ROOT / "lessons/133_direction_calibration.html"
        section = page.read_text().split('id="theory"', 1)[1].split("</section>", 1)[0]
        (node,) = equations(section)
        self.assertEqual(len(node.findall(".//" + Q("mfrac"))), 2)
        self.assertEqual(
            node.find(".//" + Q("annotation")).text,
            r"\tfrac12(0.25-0.50)^2+\tfrac12(0.75-0.50)^2",
        )

    def test_hand_calculations_cover_each_chapter_with_typeset_steps(self):
        from curriculum import STAGE_OF, STAGES
        from reading_notes import CALCULATIONS

        self.assertEqual({STAGE_OF[n] for n in CALCULATIONS}, set(STAGES))
        for number, (_, formula, reading) in CALCULATIONS.items():
            path = next((ROOT / "lessons").glob(f"{number:02d}_*.html"))
            page = path.read_text().split('class="hand-calculation"')[1]
            example = page.split("</aside>")[0]
            (node,) = equations(example)
            self.assertEqual(node.find(".//" + Q("annotation")).text, formula)
            self.assertIn(reading, unescape(example))

    def test_literal_and_code_are_escaped(self):
        t = "Plain <tag>. " + chr(96) + r"\(x\)" + chr(96)
        self.assertEqual(prose(t, code=True), r"Plain &lt;tag&gt;. <code>\(x\)</code>")
        self.assertEqual(list(equations(prose(t))), [])
        with self.assertRaisesRegex(ValueError, "unmatched"):
            prose(r"broken \( x")
        with self.assertRaisesRegex(ValueError, "empty"):
            prose(r"\(\)")

    def test_visible_math_relations_do_not_fall_back_to_plain_text(self):
        excluded = re.compile(
            r"<(math|pre|code|script|style|svg)\b[^>]*>.*?</\1\s*>",
            re.IGNORECASE | re.DOTALL,
        )
        pages = [
            ROOT / "index.html",
            *(ROOT / "lessons").glob("*.html"),
            *(ROOT / "student_edition").glob("*.html"),
        ]
        for page in pages:
            plain = unescape(
                re.sub(r"<[^>]*>", " ", excluded.sub(" ", page.read_text()))
            )
            self.assertNotRegex(plain, r"[≤≥≈≃≠≡∝]", page.name)

    def test_math_in_published_course_has_source_and_no_active_content(self):
        typeset = 0
        for page in [
            ROOT / "index.html",
            *(ROOT / "lessons").glob("*.html"),
            *(ROOT / "student_edition").glob("*.html"),
        ]:
            html = page.read_text()
            raw_count = len(re.findall(r"<math\b", html))
            nodes = list(equations(html))
            self.assertEqual(raw_count, len(nodes), page.name)
            for node in nodes:
                with self.subTest(page=page.name):
                    tex = node.find(".//" + Q("annotation"))
                    self.assertEqual(tex.get("encoding"), "application/x-tex")
                    self.assertTrue(tex.text.strip())
                    self.assertIsNotNone(node.find(Q("semantics")))
                    for child in node.iter():
                        self.assertTrue(child.tag.startswith("{" + NS + "}"))
                        self.assertFalse(
                            any(
                                k.rsplit("}", 1)[-1]
                                .lower()
                                .startswith(("href", "src", "on"))
                                for k in child.attrib
                            )
                        )
            typeset += len(nodes)
        self.assertGreater(typeset, 100)
