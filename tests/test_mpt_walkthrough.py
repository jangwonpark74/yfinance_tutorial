"""The MPT walkthrough must teach the executed calculation without a click."""

import inspect
import unittest
from collections.abc import Callable
from html.parser import HTMLParser

import build_site as guide
from examples import modern_portfolio as m
from examples import quant_input as q
from student_edition.build import lesson_page as student_page


class VisiblePython(HTMLParser):
    def __init__(self):
        super().__init__()
        self.details = 0
        self.in_code = False
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            self.details += 1
        if tag == "code":
            self.in_code = dict(attrs).get("class") == "language-python"

    def handle_endtag(self, tag):
        if tag == "details":
            self.details -= 1
        if tag == "code":
            self.in_code = False
            self.chunks.append("\n")

    def handle_data(self, data):
        if self.in_code and not self.details:
            self.chunks.append(data)


class PortfolioWalkthrough(unittest.TestCase):
    def test_core_calculations_are_visible_in_both_editions(self):
        course = guide.load_course(practice=True)
        labs = [item for item in course if 201 <= item.original_number <= 220]
        self.assertEqual([lab.original_number for lab in labs], list(range(201, 221)))
        for lab in labs:
            n = lab.original_number
            helpers: list[Callable] = [m.returns, q.returns]
            if 205 <= n <= 213 or n in (216, 218, 219, 220):
                helpers.append(m.grid)
            if n == 207:
                helpers.append(m.efficient)
            if 210 <= n <= 213:
                helpers.extend((m.tangency, m.cash_mix))
            if n in (209, 212, 216, 218, 219, 220):
                helpers.append(m.preference)
            if n in (219, 220):
                helpers.extend((m.split, m.frozen_books))
            if n in (218, 219, 220):
                helpers.append(m.formation)
            if n == 220:
                helpers.extend((q.account, q._funded_trade))
            if n not in (202, 203):
                helpers.append(q.adjusted)
            for edition, html in (
                ("historical", (guide.ROOT / lab.url).read_text()),
                ("practice", student_page(lab, course)),
            ):
                with self.subTest(n=n, edition=edition):
                    reader = VisiblePython()
                    reader.feed(
                        html.split('id="walkthrough"')[1].split("</section>")[0]
                    )
                    visible = "".join(reader.chunks)
                    for src in [lab.explore_code, lab.fetch_code] + [
                        inspect.getsource(fn).rstrip() for fn in helpers
                    ]:
                        self.assertTrue(
                            src in visible, f"not visible: {src.splitlines()[0]}"
                        )
