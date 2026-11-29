"""Render course-authored LaTeX as self-contained, native MathML."""
import re
from functools import lru_cache
from html import escape

from latex2mathml.converter import convert

TOKEN = re.compile(r"`([^`\n]*)`|\\\((.*?)\\\)|\\\[(.*?)\\\]", re.DOTALL)
DELIMITER = re.compile(r"\\[()\[\]]")


@lru_cache(maxsize=1024)
def mathml(tex, *, block=False):
    tex = " ".join(tex.split())
    if not tex:
        raise ValueError("empty LaTeX equation")
    xml = convert(tex, display="block" if block else "inline")
    opening, content = xml.split(">", 1)
    return (f'{opening}><semantics>{content.removesuffix("</math>")}'
            f'<annotation encoding="application/x-tex">{escape(tex)}</annotation>'
            '</semantics></math>')


def prose(text, *, code=False):
    """Escape literal prose; allow only authored math and optional backtick code."""
    out = []
    end = 0
    for match in TOKEN.finditer(text):
        plain = text[end:match.start()]
        if DELIMITER.search(plain):
            raise ValueError(f"unmatched LaTeX delimiter near {plain[-80:]!r}")
        out.append(escape(plain))
        literal, inline, block = match.groups()
        if literal is not None:
            out.append(f'<code>{escape(literal)}</code>' if code else escape(match.group()))
        else:
            out.append(mathml(inline if inline is not None else block, block=block is not None))
        end = match.end()
    rest = text[end:]
    if DELIMITER.search(rest):
        raise ValueError(f"unmatched LaTeX delimiter near {rest[-80:]!r}")
    out.append(escape(rest))
    return "".join(out)


def markdown(text):
    """Use GitHub Markdown math delimiters without changing code spans."""
    return TOKEN.sub(lambda m: m.group() if m[1] is not None
                     else f'${m[2]}$' if m[2] is not None else f'\n\n$$\n{m[3]}\n$$\n\n', text)
