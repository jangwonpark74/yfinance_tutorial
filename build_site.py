"""Build yfinance Quant Research Labs from saved inputs. No network."""

from __future__ import annotations

import ast
import inspect
import re
import runpy
import sys
import tomllib
from dataclasses import dataclass
from html import escape
from math import isclose
from numbers import Integral, Real
from pathlib import Path

import pandas as pd
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from calculation_notes import METHODS
from curriculum import (
    PRUNED_LABS,
    STAGE_OF,
    STAGES,
    TITLES,
    TRACK_LABS,
    TRACK_OF,
    TRACKS,
    ordered_course,
    primary_order,
)
from equation_markup import markdown as math_markdown
from equation_markup import mathml
from equation_markup import prose as math_prose
from essential_guides import GUIDES
from essential_guides import directory as guide_directory
from essential_guides import render as render_guide
from examples.lab_ids import new_id, original_id
from financial_checks import CHECKS
from financial_meaning import FINANCIAL_MEANING
from lab_openings import OPENINGS
from lesson_visuals import straddle_sample_explanation, visual_section
from quant_notes import QUANT_READINGS
from reading_notes import CALCULATIONS, CHAPTER_CLOSE, CHAPTER_START, TOPIC_BRIEFS
from result_identities import IDENTITIES
from terminology import TERMINOLOGY
from walkthroughs import READINGS, Reading

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "examples"))

REF = "https://ranaroussi.github.io/yfinance/reference/"
SOURCES = {
    1: (
        "yfinance documentation and data-use notice",
        "https://ranaroussi.github.io/yfinance",
    ),
    2: ("Ticker and Tickers API", REF + "yfinance.ticker_tickers.html"),
    3: ("download API", REF + "api/yfinance.download.html"),
    4: ("Sector and Industry API", REF + "yfinance.sector_industry.html"),
    5: ("screen API", REF + "api/yfinance.screen.html"),
    6: (
        "Versioned upstream changelog",
        "https://github.com/ranaroussi/yfinance/blob/1.8.0/CHANGELOG.rst",
    ),
    7: (
        "1.5.0 retraction and 1.5.1 release",
        "https://github.com/ranaroussi/yfinance/releases/tag/1.5.1",
    ),
    8: ("Markowitz (1952), Portfolio Selection", "https://doi.org/10.2307/2975974"),
    9: (
        "Ledoit & Wolf (2004), A well-conditioned estimator for large-dimensional covariance matrices",
        "https://doi.org/10.1016/S0047-259X(03)00096-4",
    ),
    10: (
        "Moskowitz, Ooi & Pedersen (2012), Time series momentum",
        "https://doi.org/10.1016/j.jfineco.2011.11.003",
    ),
    11: (
        "Microsoft FY27 Q1 release and webcast (October 28, 2026)",
        "https://www.microsoft.com/en-us/Investor/earnings/FY-2027-Q1/press-release-webcast",
    ),
    12: (
        "scikit-learn: preprocessing, pipelines and data leakage",
        "https://scikit-learn.org/stable/common_pitfalls.html",
    ),
    13: (
        "Leo Breiman (2001), Random Forests, Machine Learning 45, 5–32",
        "https://doi.org/10.1023/A:1010933404324",
    ),
    14: (
        "Bruce Lehmann (1990), Fads, Martingales, and Market Efficiency",
        "https://doi.org/10.2307/2937816",
    ),
    15: (
        "Brock, Lakonishok & LeBaron (1992), Simple Technical Trading Rules and the Stochastic Properties of Stock Returns",
        "https://doi.org/10.1111/j.1540-6261.1992.tb04681.x",
    ),
    16: (
        "Gu, Kelly & Xiu (2020), Empirical Asset Pricing via Machine Learning",
        "https://doi.org/10.1093/rfs/hhaa009",
    ),
    17: (
        "Moskowitz & Grinblatt (1999), Do Industries Explain Momentum?",
        "https://doi.org/10.1111/0022-1082.00146",
    ),
    18: (
        "Politis & Romano (1994), The Stationary Bootstrap",
        "https://doi.org/10.1080/01621459.1994.10476870",
    ),
    19: (
        "Acerbi & Tasche (2002), On the coherence of expected shortfall",
        "https://doi.org/10.1016/S0378-4266(02)00283-2",
    ),
    20: (
        "Hull & White (1998), Incorporating volatility updating into the historical simulation method for value-at-risk",
        "https://doi.org/10.21314/JOR.1998.001",
    ),
    21: (
        "Kupiec (1995), Techniques for Verifying the Accuracy of Risk Measurement Models",
        "https://doi.org/10.3905/jod.1995.407942",
    ),
    22: (
        "Christoffersen (1998), Evaluating Interval Forecasts",
        "https://doi.org/10.2307/2527341",
    ),
    23: (
        "Patton, Ziegel & Chen (2019), Dynamic semiparametric models for expected shortfall (and Value-at-Risk)",
        "https://doi.org/10.1016/j.jeconom.2018.10.008",
    ),
    24: (
        "Cboe, Cboe Volatility Index Methodology",
        "https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf",
    ),
    25: (
        "KRED, published V-KOSPI 200 series (KRVKOSPI)",
        "https://kred.dev/en/series/KRVKOSPI",
    ),
    26: (
        "Parkinson (1980), The Extreme Value Method for Estimating the Variance of the Rate of Return",
        "https://doi.org/10.1086/296071",
    ),
    27: (
        "Naver Finance, KOSPI 200 price index (KPI200)",
        "https://m.stock.naver.com/domestic/index/KPI200/total",
    ),
    28: (
        "Goyal & Saretto (2009), Cross-section of option returns and volatility",
        "https://doi.org/10.1016/j.jfineco.2009.01.001",
    ),
    29: (
        "Options Industry Council: Long Straddle",
        "https://www.optionseducation.org/strategies/all-strategies/long-straddle",
    ),
    30: (
        "Options Industry Council: Short Condor (Iron Condor)",
        "https://www.optionseducation.org/strategies/all-strategies/short-condor",
    ),
    32: (
        "Sharpe (1964), Capital Asset Prices",
        "https://doi.org/10.1111/j.1540-6261.1964.tb02865.x",
    ),
    31: (
        "Options Industry Council: Collar (Protective Collar)",
        "https://www.optionseducation.org/strategies/all-strategies/collar-protective-collar",
    ),
    33: (
        "Ticker.get_news API and locale caveat",
        REF + "api/yfinance.Ticker.get_news.html",
    ),
    34: (
        "Search API and news results",
        REF + "api/yfinance.Search.html",
    ),
}
# Code excerpts come from the examples; walkthroughs.py supplies commentary only.
META = [
    ("Ticker.history", "OHLCV bars", 2),
    ("history(actions=True)", "Dividend & return comparison", 2),
    ("yf.download", "Aligned return panel", 3),
    ("history + resample", "Weekly OHLCV", 2),
    ("get_valuation_measures", "Current vs quarterly multiples", 2),
    ("yf.Sector", "Regional constituents", 4),
    ("EquityQuery + screen", "Filtered symbols", 5),
    ("get_history_metadata", "Regular session hours", 2),
    ("get_earnings_estimate", "GAAP vs normalized EPS", 2),
    ("Tickers.get_calendar", "Watchlist event dates", 2),
    ("Ticker.option_chain", "Call quotes & IV", 2),
    ("yf.download + to_csv", "Dated watchlist CSV", 3),
]


def track_links():
    anchors = " · ".join(
        link(f"#track-{n:02d}", f"{n:02d} {title}") for n, title in TRACKS.items()
    )
    return f'<nav aria-label="Jump to a track"><b>Jump to a track:</b> {anchors}</nav>'


def link(href, title, css=""):
    return f'<a class="{escape(css)}" href="{escape(href)}">{escape(title)}</a>'


def ref(i):
    label, url = SOURCES[i]
    return link(url, f"[{i}] {label}")


def block(text):
    return f'<div class="terminal-block"><small>Terminal</small><pre tabindex="0"><code class="language-shell">{escape(text)}</code></pre></div>'


def python_block(text, filename):
    highlighted = highlight(text, PythonLexer(), HtmlFormatter(nowrap=True)).rstrip(
        "\n"
    )
    gutter = "\n".join(str(n) for n in range(1, len(text.splitlines()) + 1))
    return f"""<div class="source-panel"><div class="source-label"><b>Python</b><span>{escape(filename)}</span></div>
<pre tabindex="0" aria-label="Python source, horizontally scrollable"><span class="line-numbers" aria-hidden="true">{gutter}</span><code class="language-python">{highlighted}</code></pre></div>"""


@dataclass
class Lesson:
    path: Path
    number: int
    api: str
    output: str
    source: int
    title: str
    question: str
    steps: str

    caution: str
    theory: str
    result: pd.DataFrame
    captured: str
    source_mode: str
    fetch_code: str
    explore_code: str
    sample: pd.DataFrame
    decision_code: str = ""
    model_terms: tuple = ()
    score_name: str = ""
    original_number: int = 0

    @property
    def url(self):
        return f"lessons/{self.path.stem}.html"

    @property
    def ledger_group(self):
        if not self.decision_code:
            return None
        return "strategy" if "Rule state" in self.result else "ml"

    @property
    def track(self):
        return TRACKS[TRACK_OF[self.number]]


def load_course(*, practice=False):
    paths = sorted(
        (ROOT / "examples").glob("[0-9]*_*.py"), key=lambda p: int(p.stem.split("_")[0])
    )
    course = []
    for n, p in enumerate(paths, 1):
        if p.stem.split("_")[0] != f"{n:02d}":
            raise ValueError(f"Expected lesson {n:02d}, found {p.name}")
        m = runpy.run_path(str(p))
        original = original_id(n)
        api, output, source = (
            META[original - 1] if original <= len(META) else m["CAPABILITY"]
        )
        intro, _, theory = m["__doc__"].strip().partition("\n\nTheory\n------\n")
        if not theory.strip():
            raise ValueError(
                f"{p.name}: missing Theory section in the lesson docstring"
            )
        _, question, steps, _exercise, caution = intro.split("\n\n")
        if practice:
            from examples.practice_data import PROVIDER, SCENARIO, practice_frame

            sample, stamp, mode = m["lab"].check(practice_frame(n)), SCENARIO, PROVIDER
        else:
            raw = (ROOT / "samples" / f"{p.stem}.json").read_bytes()
            sample, stamp, mode = m["lab"].unpack_sample(
                raw, p.stem, m.get("DATA_PROVIDER", m["lab"].YAHOO)
            )
            if mode == m["lab"].PROVIDER:
                raise ValueError(
                    f"{p.stem}: the historical guide requires a historical capture, not a classroom scenario"
                )
        result = m["lab"].check(m["explore"](sample.copy()))
        course.append(
            Lesson(
                p,
                n,
                api,
                output,
                source,
                TITLES[n],
                question,
                steps,
                caution,
                theory,
                result,
                stamp,
                mode,
                inspect.getsource(m["fetch"]).rstrip(),
                inspect.getsource(m["explore"]).rstrip(),
                sample,
                inspect.getsource(m["decide"]).rstrip() if "decide" in m else "",
                tuple({**m.get("TERMS", {}), **dict(TERMINOLOGY[p.stem])}.items()),
                m.get("SCORE", ""),
                original,
            )
        )
    return course


COURSE_NAME = "yfinance Quant Research Labs"


def shell(title, body, local="", extra_css="", *, navigation=""):
    stylesheet = (
        f'<link rel="stylesheet" href="{escape(extra_css)}">' if extra_css else ""
    )
    if not navigation:
        navigation = f"<div>{link(local+'index.html#course','Lessons')} {link(local+'capabilities.html','Capability map')}</div>"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} · {COURSE_NAME}</title>
<link rel="stylesheet" href="{local}assets/course.css"><link rel="stylesheet" href="{local}assets/lab.css">{stylesheet}</head><body><a class="skip" href="#main">Skip to content</a>
<header><nav aria-label="Global"><a class="brand" href="{local}index.html"><b>yf</b> Quant Research Labs</a>
{navigation}</nav></header>
<main id="main">{body}</main><footer><span>Quant Research Labs / Python / yfinance 1.8.0</span><span>Personal research · Saved outputs are not live quotes. {ref(1)}</span></footer></body></html>"""


def table(rows, label):
    # A named pivot axis adds a phantom header cell even with index=False.
    cells = rows.rename_axis(columns=None).to_html(
        index=False,
        border=0,
        classes="data",
        na_rep="—",
        escape=True,
        float_format=display_value,
    )
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{escape(label)}">{cells}</div>'


def annotated(text):
    """Style backticked Python names without accepting HTML in teaching notes."""
    return math_prose(text, code=True)


def theory_paragraph(paragraph):
    """Render a leading bold label, inline code, and equations in lesson prose."""
    text = " ".join(paragraph.splitlines())
    label = re.match(r"\*\*([^*]+)\*\*(?=\s|$)", text)
    if label:
        return f"<strong>{annotated(label[1])}</strong>{annotated(text[label.end():])}"
    return annotated(text)


def theory_section(lab):
    paragraphs = "".join(
        f"<p>{theory_paragraph(p)}</p>" for p in lab.theory.split("\n\n")
    )
    example = ""
    if lab.number in CALCULATIONS:
        setup, formula, reading = CALCULATIONS[lab.number]
        example = f"""<aside class="hand-calculation" aria-label="Illustrative calculation">
<h3>By hand · illustrative numbers</h3><p>{escape(setup)}</p>
{mathml(formula, block=True)}<p>{escape(reading)}</p></aside>"""
    return f'<section id="theory"><h2>How the example works</h2>{paragraphs}{example}</section>'


def sample_theory_note(lab):
    if lab.original_number != 163:
        return ""
    sample = escape(straddle_sample_explanation(lab.result))
    return (
        f'<aside class="callout" aria-label="Saved chart calculation"><p>'
        f"<strong>Match the theory to the saved chart.</strong> {sample}</p></aside>"
    )


def caution_section(lab):
    return f'<section class="caution" id="limits"><h2>What this result cannot establish</h2><p>{math_prose(lab.caution)}</p></section>'


def display_value(value):
    if pd.isna(value):
        return "—"
    if isinstance(value, Integral) and not isinstance(value, bool):
        return f"{value:,}"
    if isinstance(value, Real) and not isinstance(value, bool):
        return f"{value:.4g}" if 0 < abs(value) < 0.0005 else f"{value:,.3f}"
    return str(value)


def method_note(lab):
    field = escape(CHECKS[lab.path.stem][0])
    if lab.number in IDENTITIES:
        identity = IDENTITIES[lab.number]
        inputs = ", ".join(escape(key) for key in identity.inputs)
        return f"<p>Read <b>{field}</b> alongside {inputs}. The result page shows how the columns fit together.</p>"
    if lab.decision_code:
        return f"<p>Read <b>{field}</b> in the ledger. The decision function below supplies the signal, not the realized profit. Match its date to the following trade date and compare requested with filled shares.</p>"
    tex, reading = METHODS[lab.number]
    formula = mathml(tex, block=True) if tex else ""
    return f"<p><b>{field}</b> · {escape(reading)}</p>{formula}"


def trade_bridge(row):
    gross, costs, net = (float(row[k]) for k in ("Gross USD", "Costs USD", "Net USD"))
    if not isclose(gross - costs, net, abs_tol=1e-8):
        raise ValueError("Trade does not reconcile to Net USD")
    return f"""<details class="result-identity"><summary>From the signal to net profit</summary>
<p>Signal: {escape(str(row['Signal date']))} · Trade: {escape(str(row['Trade date']))}</p>
<p>{int(row['Requested'])} shares requested · {int(row['Shares'])} filled. Use filled shares for the gross price move, then subtract the costs of both trades.</p>
{mathml(r'Q(C-O)-F',block=True)}
<p>Q is shares filled, C is the close, O is the open and F is total fees in dollars.</p>
<p>Gross USD {gross:,.3f} − costs USD {costs:,.3f} → net USD {net:,.3f}.</p>
<small>Rounded for display. An unfilled order contributes no trading profit.</small></details>"""


def result_trace(lab, limit):
    """Select a reported cell in the visible preview, never an unseen later row."""
    field = CHECKS[lab.path.stem][0]
    rows = lab.result.head(limit)
    positions = [i for i, value in enumerate(rows[field]) if pd.notna(value)]
    if not positions:
        return (
            f'<p class="result-focus"><strong>{escape(field)}</strong> · '
            "No reported value in these rows. A dash does not mean zero.</p>"
        )
    i = positions[0]
    row = rows.iloc[i]
    label = escape(field)
    # Match the table’s ungrouped integer representation, including identifiers.
    cell = rows[field].iloc[i]
    value = escape(str(cell) if isinstance(cell, Integral) else display_value(cell))
    note = trade_bridge(row) if getattr(lab, "decision_code", "") else ""
    identity = IDENTITIES.get(lab.number)
    if identity:
        values = [float(row[key]) for key in identity.inputs]
        if not isclose(
            identity.calculate(*values), float(row[field]), rel_tol=1e-8, abs_tol=1e-8
        ):
            raise ValueError(
                f"Lab {lab.number}: cannot reconcile {field} at row {i + 1}"
            )
        inputs = "".join(
            f"<div><dt><b>{symbol}</b> {escape(key)}</dt><dd>{number:,.8g}</dd></div>"
            for symbol, key, number in zip("ABCDEF", identity.inputs, values)
        )
        answer = mathml(identity.tex, block=True)
        note = f"""<details class="result-identity"><summary>Rebuild this value from row {i + 1}</summary>
<dl>{inputs}</dl>{answer}<p><strong>{label} = {value}</strong></p>
<p>{escape(identity.meaning)}</p><small>Inputs shown to eight significant digits. The calculation uses unrounded values.</small>
</details>"""
    column = rows.columns.get_loc(field) + 1
    return f"""<div class="result-focus" data-column="{column}" data-row="{i + 1}">
<span>Row {i + 1} · {label}</span><strong>{value}</strong>
{note}</div>"""


def result_preview(lab, source):
    """Use the actual replay, including idle dates and unfilled signals."""
    if lab.path.stem == "173_ema_cross_event":
        from examples.strategy_replay import crossover_evidence

        counts, _ = crossover_evidence(lab.result)
        cells = [
            f'<tr><th scope="row">{label}</th><td><span>{n:,}</span></td></tr>'
            for label, n in counts.items()
        ]
        return sample_panel(
            lab,
            source,
            "Signal or execution",
            "Count",
            cells,
            f"{len(lab.result):,} evaluated trade sessions",
        )
    field = CHECKS[lab.path.stem][0]
    rows = lab.result.head(3)
    key = next((col for col in rows if col != field), None)
    values = rows[field]
    numeric = pd.api.types.is_numeric_dtype(values) and not pd.api.types.is_bool_dtype(
        values
    )
    bars = numeric and values.dropna().nunique() > 1
    if bars:
        low, high = min(0, values.min()), max(0, values.max())
        zero = -low / (high - low) * 100
    cells = []
    for position, (_, row) in enumerate(rows.iterrows(), 1):
        value = row[field]
        bar = ""
        if bars and pd.notna(value):
            end = (value - low) / (high - low) * 100
            bar = (
                f'<span class="sample-bar" aria-hidden="true" style="--zero:{zero:.3f}%;'
                f'--left:{min(end, zero):.3f}%;--size:{abs(end-zero):.3f}%">'
                f'<i class="{"negative" if value < 0 else "positive"}"></i></span>'
            )
        label = display_value(row[key]) if key is not None else str(position)
        cells.append(
            f'<tr><th scope="row">{escape(label)}</th>'
            f'<td><div class="sample-value">{bar}<span>{escape(display_value(value))}</span></div></td></tr>'
        )
    row_count = len(lab.result)
    shown = (
        f'{row_count} {"row" if row_count == 1 else "rows"}'
        if len(rows) == row_count
        else f"First {len(rows)} of {row_count:,} rows"
    )
    return sample_panel(lab, source, key, field, cells, shown)


def sample_panel(lab, source, key, field, cells, shown):
    return f"""<div class="sample-panel"><p class="sample-source">{escape(source)}</p>
<h2>{escape(lab.output)} · Preview</h2><table aria-label="Output preview"><thead><tr><th scope="col">{escape(key or 'Row')}</th>
<th scope="col">{escape(field)}</th></tr></thead><tbody>{''.join(cells)}</tbody></table>
<div class="sample-foot"><span>{shown}</span>{link('#result', 'Read result →')}</div></div>"""


def chapter_start(stage):
    preparation, steps = CHAPTER_START[stage.slug]
    flow = "".join(f"<li>{escape(step)}</li>" for step in steps)
    return f"""<div class="chapter-start"><p><b>Before you start</b> · {escape(preparation)}</p>
<ol class="chapter-flow" aria-label="Learning sequence">{flow}</ol></div>"""


def glossary(course):
    """Group identical explanations but keep different conventions and every source."""
    terms = {}
    for lab in course:
        for term, definition in lab.model_terms:
            terms.setdefault(term, {}).setdefault(definition, []).append(lab)
    entries = []
    for term, senses in sorted(terms.items(), key=lambda pair: pair[0].casefold()):
        contexts = []
        for meaning, labs in senses.items():
            refs = " ".join(
                link(lab.url + "#terminology", f"Lab {lab.number:02d}") for lab in labs
            )
            contexts.append(f"<p>{annotated(meaning)}</p><div>{refs}</div>")
        entries.append(
            f'<details><summary>{escape(term)}</summary>{"".join(contexts)}</details>'
        )
    return f"""<section id="glossary"><h2>Course glossary</h2>
<p>Compare definitions in context. A unit or timing convention can change between labs.</p>
<label hidden>Find a term <input type="search" placeholder="Term, definition or lab number"></label>
<p role="status"></p><div class="term-list">{"".join(entries)}</div></section>"""


def calculation_path(lab):
    """Point to a real output expression or the function returning the result."""
    field = CHECKS[lab.path.stem][0]
    source = lab.decision_code or lab.explore_code
    tree = ast.parse(source)
    function = tree.body[0]
    # A return can be a delegated computation, not the formula for this column.
    returns = [n for n in ast.walk(function) if isinstance(n, ast.Return)]
    target = max(returns, key=lambda n: n.lineno)
    label = "Decision step" if lab.decision_code else "Return step"
    for node in ast.walk(function):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                literal = isinstance(key, ast.Constant) and key.value == field
                score = (
                    isinstance(key, ast.Name)
                    and key.id == "SCORE"
                    and lab.score_name == field
                )
                if literal or score:
                    target, label = value, "Output expression"
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Subscript)
            and isinstance(t.slice, ast.Constant)
            and t.slice.value == field
            for t in node.targets
        ):
            target, label = node.value, "Output expression"
    if isinstance(target, ast.Name):
        # Follow a simple local binding, not another function’s similarly named variable.
        bindings = [
            stmt.value
            for stmt in function.body
            if isinstance(stmt, ast.Assign)
            and stmt.lineno < target.lineno
            and any(isinstance(t, ast.Name) and t.id == target.id for t in stmt.targets)
        ]
        if len(bindings) == 1:
            target = bindings[0]
            label = "Local calculation"
    line = target.lineno
    expression = ast.get_source_segment(source, target)
    snippet = (
        ""
        if len(expression) > 240
        else f'<pre tabindex="0"><code>{escape(expression)}</code></pre>'
    )
    return f"""<div class="calc-path" data-line="{line}">{method_note(lab)}<p><b>{label}</b> · <code>{escape(function.name)}()</code> · line {line} in this excerpt</p>
{snippet}<p><a href="#calculation-source">See the Python step ↓</a> · <a href="#result">Read {escape(field)} →</a></p></div>"""


def calculation_source(lab):
    source = lab.decision_code or lab.explore_code
    return f'<div id="calculation-source">{python_block(source, lab.path.name)}</div>'


def chapter_close(number):
    stage = STAGE_OF[number]
    last = next(n for n in reversed(primary_order()) if STAGE_OF[n] == stage)
    if number != last:
        return ""
    position = STAGES.index(stage) + 1
    onward = ""
    if position < len(STAGES):
        following = STAGES[position]
        onward = link(
            f"../index.html#stage-{following.slug}", f"Next chapter: {following.name} →"
        )
    else:
        onward = link(
            "../index.html#essential-guides", "Explore the essential guides →"
        )
    return f"""<aside class="chapter-close"><h3>Chapter {position:02d} · What to carry forward</h3>
<p>{escape(CHAPTER_CLOSE[stage.slug])}</p>{onward}</aside>"""


def evidence_check(lab):
    related = "".join(
        f'<li>{link("../" + guide.url, guide.title)}</li>'
        for guide in GUIDES
        if lab.number in guide.labs
    )
    if related:
        related = f'<nav aria-label="Related guides"><h3>Connect this lab</h3><ul>{related}</ul></nav>'
    field = CHECKS[lab.path.stem][0]
    values = lab.result[field]
    missing = lab.sample.isna().sum()
    gaps = ", ".join(f"{k}: {v}" for k, v in missing.items() if v) or "none"
    target = f"output/{lab.path.stem}.csv"
    command = f"python examples/{lab.path.name} --csv {target}"
    audit = f"""import pandas as pd

rows = pd.read_csv("{target}", keep_default_na=False, na_values=[""])
print(rows["Source mode"].unique())
print(rows[{field!r}].count(), "of", len(rows))"""
    return f"""<section id="evidence"><h2>Audit the data</h2>
<p>The CSV contains the complete result, including <code>{escape(field)}</code>. The command below exports it from the project directory after setup and replaces the named CSV.</p>
{block('uv run --offline --no-sync ' + command)}
<details><summary>Compare with this edition’s replay</summary>
<p>Run this in Python from the same directory. Treat empty cells as missing without turning text labels such as NA into missing values.</p>
{python_block(audit, 'Check the exported CSV')}
<p><strong>{escape(lab.source_mode)}</strong> · {escape(lab.captured)}</p>
<p>Normalized input: {len(lab.sample)} rows. Columns: <code>{escape(', '.join(lab.sample.columns))}</code>.
Missing cells by column: {escape(gaps)}.</p>
<p>Output: <strong>{values.count()} of {len(values)}</strong> rows contain a value for <code>{escape(field)}</code>.
This counts non-null cells, not independent observations or valid trades. An absent session leaves no cell to count.</p>
</details>{chapter_close(lab.number)}{related}</section>"""


# Keep a consistent route through both editions. Research extensions follow it.
STUDY_PATH = {
    "Understand": (
        ("overview", "Start here"),
        ("financial-meaning", "Financial meaning"),
        ("terminology", "Terms and units"),
        ("theory", "How it works"),
    ),
    "Trace": (
        ("visual", "Read the chart"),
        ("walkthrough", "Follow the code"),
        ("result", "Interpret the result"),
        ("evidence", "Audit the data"),
    ),
}


def study_index(extras):
    groups = dict(STUDY_PATH)
    if extras:
        groups["Further reading"] = extras
    return "".join(
        f'<li data-phase="{phase}"><span>{phase}</span><ol>'
        + "".join(f'<li>{link("#" + key, title)}</li>' for key, title in pages)
        + "</ol></li>"
        for phase, pages in groups.items()
    )


def topic_position(number):
    if number in PRUNED_LABS:
        return "Optional comparison"
    topic = [n for n in TRACK_LABS[TRACK_OF[number]] if n not in PRUNED_LABS]
    return f"Step {topic.index(number) + 1} of {len(topic)}"


def lab_layout(lab, course, content, extras, *, student=False):
    """Render the shared study route followed by any edition-specific extras."""
    track_start = TRACK_OF[lab.number]
    stage = STAGE_OF[lab.number]
    chapter = STAGES.index(stage) + 1
    topic = link(f"../index.html#track-{track_start:02d}", f"← Chapter {chapter:02d}")
    before, after = lesson_neighbors(lab, course)
    previous = (
        link("../" + before.url, f"← Lab {before.number:02d}")
        if before
        else link("../index.html", "← Contents")
    )
    if after:
        following = link("../" + after.url, f"Lab {after.number:02d} →")
    elif student:
        following = link("../student_edition/workbook.html#capstone", "Capstone →")
    else:
        following = link("../capabilities.html", "Course map →")
    archive = (
        link("../index.html#optional-archive", "Optional comparison")
        if lab.number in PRUNED_LABS
        else ""
    )
    return f"""<div class="lab-reader"><div class="lab-layout">
<aside class="lab-rail">
<div class="lab-context">{topic}<span>Lab {lab.number:02d} / {len(course)}</span>{archive}</div>
<h1>{escape(lab.title)}</h1>
<nav class="pager" aria-label="Lesson navigation">{previous}{following}</nav>
<nav class="lab-index" aria-label="Lab contents"><ol>{study_index(extras)}</ol></nav>
</aside>
<article class="lab-content" aria-label="{escape(lab.title)}">
<nav class="page-turn" aria-label="Page navigation" hidden><a>← Previous</a>
<span aria-live="polite"></span><a>Next →</a></nav>
<section id="overview"><p class="kicker">{escape(lab.track)} · {topic_position(lab.number)}</p>
<h2 class="opening">{escape(OPENINGS[lab.path.stem])}</h2>
{result_preview(lab, lab.source_mode)}
<p class="lab-api"><span>Python API</span> <code>{escape(lab.api)}</code></p>
</section>
{content}</article></div></div>
<script src="../assets/lab.js" defer></script><script src="../assets/reading.js" defer></script>"""


def lesson_neighbors(lab, course):
    """Skip archived variants on the guided route; keep old pages accessible."""
    order = (
        tuple(item.number for item in ordered_course(course))
        if lab.number in PRUNED_LABS
        else primary_order()
    )
    by_number = {item.number: item for item in course}
    path = [by_number[number] for number in order]
    position = next(i for i, item in enumerate(path) if item.number == lab.number)
    return (
        path[position - 1] if position else None,
        path[position + 1] if position + 1 < len(path) else None,
    )


def worked_reading(lab, notes):
    # A fresh capture may have fewer rows. Always choose one the reader can see.
    number = min(notes.row, len(lab.result))
    row = lab.result.iloc[number - 1].to_dict()
    text = re.sub(
        r"\{([^{}]+)\}", lambda m: display_value(row[m.group(1)]), notes.result
    )
    reading = (
        f"<h3>Follow one result row</h3><p><b>Row {number}.</b> {math_prose(text)}</p>"
    )
    if lab.original_number not in (190, 194):
        return reading
    from examples import institutional_desk as desk

    if lab.original_number == 190:
        _, summary = desk.linked_report(lab.result)
        title = "Full-window attribution, percentage points"
        explanation = "Sum each effect down its column. Their unrounded total is the manager-minus-policy wealth difference per initial $100 in Lab 205 when replayed on the same input. Do not add the gap column as a fourth effect."
    else:
        counts, summary = desk.runway_report(lab.result)
        title = "When the reserve runs out"
        explanation = f"{counts['Checks requiring an equity sale']} of {len(lab.result)} checks required selling equity. Compare the closing cash balance with equity sold: a check can use the last dollar of cash without requiring a sale."
    return reading + f"<h3>{title}</h3><p>{explanation}</p>" + table(summary, title)


def holding_period_detail(lab):
    """Show the code that actually defines the exercise in both editions."""
    if lab.original_number not in (151, 152, 153):
        return ""
    from examples import holding_period as hp
    from examples import trade_replay as tr

    helpers = (
        [hp.panel] if lab.original_number == 151 else [hp.panel, hp.test_year, hp.trend]
    )
    code = f"PRICES = {hp.PRICES!r}\nFEATURES = {hp.FEATURES!r}\n\n" + "\n".join(
        inspect.getsource(f) for f in helpers
    )
    details = (
        f'<details><summary>Trace the signal date and outcome date</summary>{python_block(code, "holding_period.py")}'
        + link("../examples/holding_period.py", "Open the shared price and timing code")
        + "</details>"
    )
    if lab.original_number == 153:
        fit = runpy.run_path(str(lab.path))["forecasts"]
        details += (
            "<h3>Fit the same ridge model to two different targets</h3>"
            + python_block(inspect.getsource(fit), lab.path.name)
        )
    if lab.original_number != 151:
        details += (
            "<details><summary>Inspect the opening limit, whole shares and fees</summary>"
            + python_block(inspect.getsource(tr.account), "trade_replay.py")
            + link(
                "../examples/trade_replay.py",
                "Open the shared downloader and account code",
            )
            + "</details>"
        )
    return details


def tail_risk_detail(lab):
    """Let both editions trace the estimator, not just a one-line explore wrapper."""
    if not 154 <= lab.original_number <= 157:
        return ""
    from examples import quant_input as q
    from examples import tail_risk as risk

    lesson = runpy.run_path(str(lab.path))
    if lab.original_number == 154:
        funcs, papers = [risk.empirical_tail, lesson["attribute"]], [19]
    elif lab.original_number == 155:
        funcs, papers = [risk.prior_sigma, risk.forecasts], [20]
    elif lab.original_number == 156:
        funcs, papers = [lesson["bernoulli_ll"], lesson["diagnostics"]], [21, 22]
    else:
        funcs, papers = [lesson["fz0"], q.paired_interval], [23]
    code = "".join(
        python_block(inspect.getsource(fn).rstrip(), Path(inspect.getfile(fn)).name)
        for fn in funcs
    )
    return (
        "<details><summary>Trace the risk calculation</summary>"
        + code
        + "</details><p>"
        + link(
            "../examples/tail_risk.py",
            "Shared loss convention, tail weights and forecast dates",
        )
        + " · "
        + link("../examples/quant_input.py", "Adjusted prices and paired resampling")
        + "</p><p>Method: "
        + " · ".join(ref(i) for i in papers)
        + ". These references do not validate this particular portfolio or window.</p>"
    )


def news_detail(lab):
    """Expose the normalizer and headline baseline in both offline editions."""
    if lab.original_number not in (221, 222, 223):
        return ""
    from examples import news_input as news

    helpers = [news._text, news._published, news.normalize, news.ticker_tag]
    if lab.original_number != 221:
        helpers.append(news.score)
    code = "\n\n".join(inspect.getsource(fn).rstrip() for fn in helpers)
    return (
        "<details><summary>Trace news normalization and headline scoring</summary>"
        + python_block(code, "news_input.py")
        + link("../examples/news_input.py", "Open the shared news code and word lists")
        + "</details>"
    )


def volatility_detail(lab):
    references = {158: (24,), 159: (26,), 160: (25, 27), 161: (25, 24)}
    if lab.original_number not in references:
        return ""
    coverage = ""
    if lab.original_number in (160, 161):
        counts = lab.result["Status"].value_counts()
        reasons = "; ".join(
            f"{escape(status)}: {count}" for status, count in counts.items()
        )
        coverage = f"<p><b>Coverage of this replay ({len(lab.result)} rows):</b> {reasons}. A missing comparison is not zero.</p>"
    return (
        coverage
        + "<p>"
        + link(
            "../examples/volatility_input.py",
            "Inspect source identifiers, dates and input checks",
        )
        + "</p><p>Method and data definitions: "
        + " · ".join(ref(i) for i in references[lab.original_number])
        + ".</p>"
    )


def option_desk_detail(lab):
    papers = {162: (28, 29), 163: (29,), 164: (30,), 165: (31,)}
    if lab.original_number not in papers:
        return ""
    from examples import option_desk as desk

    source = "\n\n".join(
        inspect.getsource(fn).rstrip() for fn in (desk.capture, desk.nearest, desk.book)
    )
    return (
        "<details><summary>How the expiry, strikes and usable quotes are selected</summary>"
        + python_block(source, "option_desk.py")
        + link("../examples/option_desk.py", "Full chain and ticket helper")
        + "</details><p>"
        + link(
            "../docs/option-strategy-desk.md",
            "Worksheet: reconcile a ticket and try a counterexample",
        )
        + "</p><p>Method: "
        + " · ".join(ref(i) for i in papers[lab.original_number])
        + ". These references explain the comparison or the payoff, not the profitability of this SPY position.</p>"
    )


def institutional_detail(lab):
    if not 166 <= lab.original_number <= 200:
        return ""
    from examples import institutional_desk as desk

    # Expand the shared calls visible in this lab's explore(), in reading order.
    calls = dict.fromkeys(re.findall(r"\bd\.(\w+)\(", lab.explore_code))
    helpers = [getattr(desk, name) for name in calls if name != "rows"]
    source = "\n\n".join(
        inspect.getsource(fn).rstrip() for fn in [desk.capture, *helpers]
    )
    return (
        "<details><summary>Trace the Yahoo fields and shared calculations</summary>"
        + python_block(source, "institutional_desk.py")
        + link(
            "../examples/institutional_desk.py",
            "Read the pricing, benchmark and cash-flow functions",
        )
        + "</details>"
    )


def provider_detail(lab):
    """Follow a short fetch wrapper to the provider boundary in either edition."""
    prefix = ""
    if "q.adjusted(" in lab.fetch_code:
        from examples.quant_input import adjusted

        helper = adjusted
        note = (
            "With auto_adjust=False, select Adj Close from the field level, then "
            "restore the requested ticker order. Reindexing can expose an absent "
            "ticker as an empty column; it does not repair missing prices."
        )
    elif "tr.bars(" in lab.fetch_code:
        from examples.trade_replay import FIELDS, bars

        helper = bars
        prefix = f"FIELDS = {FIELDS!r}\n\n"
        note = (
            "Select the named Ticker level before choosing fields. Keep Open and "
            "Close separate from Adj Close: a historical adjustment is not an "
            "auction fill. The end date is exclusive."
        )
    elif "snapshot(" in lab.fetch_code:
        from examples.equity_input import snapshot

        helper = snapshot
        note = (
            "The price request excludes today in New York. The estimate is a "
            "separate request made now, not a vintage available at that close."
        )
    else:
        return ""
    code = prefix + inspect.getsource(helper).rstrip()
    return f"<p>{note}</p>" + python_block(code, Path(inspect.getfile(helper)).name)


def mpt_detail(lab):
    if not 201 <= lab.original_number <= 220:
        return ""
    from examples import modern_portfolio as m
    from examples import quant_input as q

    # Direct calls alone miss the optimizer inside frozen_books and the exact
    # funding equation inside account. Show the executed math in dependency order.
    names = set(re.findall(r"\bm\.(\w+)\(", lab.explore_code))
    if "split" in names:
        names.add("formation")
    if "frozen_books" in names:
        names.update(("grid", "preference"))

    def stage(title, functions):
        return (
            "<h3>"
            + title
            + "</h3>"
            + "".join(
                python_block(
                    inspect.getsource(fn).rstrip(), Path(inspect.getfile(fn)).name
                )
                for fn in functions
            )
        )

    result = stage("From ETF prices to aligned returns", (m.returns, q.returns))
    for title, functions in (
        ("Separate fit, trade and outcome dates", (m.formation, m.split)),
        (
            "Score the feasible portfolios",
            (m.grid, m.efficient, m.preference, m.tangency),
        ),
        ("Translate the choice into holdings", (m.cash_mix, m.frozen_books, m.report)),
    ):
        used = [fn for fn in functions if fn.__name__ in names]
        if used:
            result += stage(title, used)
    if lab.original_number == 220:
        result += stage(
            "Fund the fees and mark each day’s holdings", (q._funded_trade, q.account)
        )
    sources = (
        link("../examples/modern_portfolio.py", "Portfolio weights, grid and timing"),
        link("../examples/quant_input.py", "Price validation and funded trading costs"),
    )
    return result + "<p>Source files: " + " · ".join(sources) + "</p>"


def financial_review(course):
    """Refresh the instructor's evidence from the same replay used in each lesson."""
    sections = [
        "# Financial review of the yfinance labs",
        "For each lesson, inspect the named output, then try the countercheck before drawing a conclusion. The evidence below is the **first output row** from each saved replay, not a selected success. A dash means unknown, not zero. The capture time records retrieval, not when a fact first became public.",
        "**What changed:** Weekly session counts now survive a missing close; suspect option IVs remain visible but are excluded from comparisons; path and volatility estimates require enough observations; simulated accounts distinguish making money from merely losing less than a benchmark. See the [enhancement plan](plans/financial-lab-enhancements.md) for regression cases and research still needed.",
        "**Independent replay review:** Reversing the input file must not reverse a return; a missing intraday bar is not zero volume; a numeric ID is not an analyst rating. See the [review findings and reproducible challenges](plans/financial-lab-enhancements.md#independent-review-of-the-161-lab-edition). Try the [worked missing-price experiment](../student_edition/workbook.html#input-experiment) without modifying the reference.",
        "**Limits of the review:** Recomputing these outputs checks the examples, not the vendor. Revised adjusted prices, current analyst snapshots and bar-based simulated fills are not independent evidence of a tradable edge.",
    ]
    by_number = {lab.number: lab for lab in ordered_course(course)}
    for stage in STAGES:
        sections.append(f"## {stage.name}")
        for start in stage.tracks:
            sections.append(f"### {TRACKS[start]}")
            for number in TRACK_LABS[start]:
                lab = by_number[number]
                field, check = CHECKS[lab.path.stem]
                value = display_value(lab.result[field].iloc[0])
                sections.extend(
                    [
                        f"#### {lab.number:02d}. {lab.title}",
                        lab.question,
                        f"**Saved evidence:** `{field}` = **{value}** (row 1 of {len(lab.result):,}; captured {lab.captured}). [Lesson](../{lab.url}) · [Calculation](../examples/{lab.path.name})",
                        f"**Financial cross-check:** {check}",
                        f"**Limit:** {lab.caution}",
                    ]
                )
    return math_markdown("\n\n".join(sections)) + "\n"


def desk_memo(course):
    """Assemble one analyst note from the same replays as its linked exhibits."""
    by_original = {item.original_number: item for item in course}
    valuation, scenarios, funding, events, ticket = (
        by_original[number] for number in range(101, 106)
    )
    msft = valuation.result.set_index("Ticker").loc["MSFT"]
    base = scenarios.result.set_index("Case").loc["Base"]
    latest = funding.result.sort_values("Fiscal end").iloc[-1]
    paired = events.result.dropna(subset=["EPS surprise %", "Relative gap pp"])
    beats = paired[paired["EPS surprise %"] > 0]
    under = int((beats["Relative gap pp"] < 0).sum())
    exits = ticket.result.set_index("Exit case")

    def exhibit(item):
        return link("../" + item.url, f"Lab {item.number}")

    def value(row, key):
        return escape(display_value(row[key]))

    return f"""<section id="desk-memo"><p class="kicker">RESEARCH DESK / WORKED NOTE</p><h2>MSFT: what would justify paying more?</h2>
<p><b>Thesis to test.</b> A higher multiple is easier to defend if earnings grow without consuming the cash needed for shareholder payouts. Relative cheapness alone is not the thesis.</p>
<p><b>Valuation evidence.</b> Using the {value(msft, 'Session')} close and the captured consensus, Microsoft trades at {value(msft, 'Forward P/E')}× next-fiscal-year EPS versus {value(msft, 'Other two P/E')}× for the other two firms ({exhibit(valuation)}). At an <em>assumed</em> {value(base, 'Assumed P/E')}×, the break-even EPS is ${value(base, 'Break-even EPS USD')} ({exhibit(scenarios)}). If estimates fall below that hurdle, this multiple no longer supports that case’s reference close.</p>
<p><b>Cash check.</b> In the year ended {value(latest, 'Fiscal end')}, free cash flow less dividends and gross buybacks was ${value(latest, 'Cash left USD bn')}bn ({exhibit(funding)}). At the next release, check whether operating cash keeps pace with capital spending. If not, revisit the valuation assumption before raising the target.</p>
<p><b>Counterargument.</b> Of {len(beats)} reported EPS beats with paired gaps in this capture, {under} opened weaker than QQQ on a relative basis ({exhibit(events)}). This count is not a trade probability. Guidance, margins and the price paid before the release can matter more than the beat.</p>
<p><b>Paper decision.</b> A fundamental case does not trigger an entry. With the {value(exits.loc['At stop'], 'Last bar')} setup, the modeled stop produces ${value(exits.loc['At stop'], 'Net P/L USD')} net; the gap stress produces ${value(exits.loc['Gap through stop'], 'Net P/L USD')}. If that stress is unacceptable, cut the size or pass. No fill or return is claimed.</p>
<small>Original educational analysis from separately dated Yahoo snapshots, not a Seeking Alpha rating or a live trade call. Follow each exhibit for its input and capture time.</small></section>"""


def trading_summary(lab):
    from trade_replay import account_summary

    return {
        "Lab": lab.number,
        "Lesson": lab.title,
        **account_summary(lab.result),
        "Captured UTC": lab.captured,
    }


def trading_ticket(lab):
    r = lab.result
    filled = r[r.Shares > 0]
    s = trading_summary(lab)
    summary = (
        f'<h3>2025 execution audit · simulated USD</h3><p>Starting with ${s["Starting USD"]:,.2f}, '
        f'{s["Filled round trips"]} filled round trips over {s["Sessions"]} sessions produced '
        f'${s["Gross USD"]:,.2f} gross, ${s["Costs USD"]:,.2f} costs, and ${s["Net USD"]:,.2f} net. '
        f'Ending equity: ${s["Ending USD"]:,.2f}; same-ticker every-session benchmark: ${s["Benchmark ending USD"]:,.2f}. '
        "The benchmark uses the same opening limit and costs; it is not overnight buy-and-hold.</p>"
    )
    summary += (
        f"<p><b>Did the account make money, or just lose less?</b> Its net return was "
        f'{s["Net return %"]:+.2f}% versus 0% for idle cash. Its return minus the daily-entry '
        f'benchmark return was {s["Excess vs daily entry pp"]:+.2f} percentage points. '
        f'It held shares on {s["Sessions invested %"]:.1f}% of sessions. That counts fills, '
        "not winning trades or the fraction of the account invested.</p>"
    )
    if "Stress equity USD" in r:
        summary += f'<p>With the same allocations but 15 bp per side, ending equity is ${r["Stress equity USD"].iloc[-1]:,.2f}.</p>'
    if lab.original_number == 147:
        from examples.strategy_replay import crossover_evidence

        _, tickets = crossover_evidence(r)
        summary += '<h3 id="crossover-tickets">Crossover tickets</h3>'
        if tickets.empty:
            summary += "<p>No bullish crossover occurred on the signal closes in this replay.</p>"
        else:
            summary += (
                "<p>Each row is a crossover, whether or not it filled. The spreads are fast minus slow in "
                "adjusted dollars per share at successive closes. Trade date is the next session: compare "
                "shares requested with shares filled before reading its after-fee P/L.</p>"
                + table(tickets, "Crossover signals and next-session outcomes")
            )
    if filled.empty:
        return (
            summary
            + "<h3>Follow one result row</h3><p>No order filled in this replay. Compare Requested and Shares to distinguish staying in cash from a missed opening limit.</p>"
        )
    t = filled.iloc[0]
    if lab.original_number == 136:
        first_z = mathml(
            rf"z=\frac{{{t['Adjusted close']:.3f}-{t['Prior mean']:.3f}}}{{{t['Prior SD']:.3f}}}\approx {t['Price z']:.3f}"
        )
        summary += (
            f"<p>Check the first entry yourself: {first_z}. It met the −1.5 cutoff. "
            "That decides whether to submit an order, not whether the trade will be profitable.</p>"
        )
    pnl = mathml(
        rf"\mathrm{{P/L}}={int(t.Shares)}\times(P_{{\mathrm{{close}}}}-P_{{\mathrm{{open}}}})"
        rf"-{t['Costs USD']:.2f}\approx {t['Net USD']:.2f}\ \mathrm{{USD}}"
    )
    return summary + (
        f'<h3>Follow one result row · first filled ticket</h3><p>After the {escape(t["Signal date"])} close, '
        f"{escape(lab.score_name)} was {t[lab.score_name]:.3f}. The signal allocated {100*t.Allocation:.1f}% and requested "
        f'{int(t.Requested)} shares of {escape(t.Ticker)} with a ${t["Limit USD"]:.2f} opening limit. '
        f'On {escape(t["Trade date"])} the reported open was ${t["Open USD"]:.2f} and the close was ${t["Close USD"]:.2f}. '
        f"Modeled profit or loss after costs: {pnl}. "
        "This is the first fill in date order, not the best trade.</p>"
    )


def sector_section(lab, rows):
    from sector_replay import display_rows

    n = len(rows)
    profitable = (rows["Net return %"] > 0).sum()
    beat = (rows["Excess vs daily entry pp"] > 0).sum()
    first = rows.iloc[0]
    model = (
        "The model is fitted separately on each ETF’s earlier observations; only the fitting procedure is shared."
        if lab.ledger_group == "ml"
        else "The entry rule and thresholds are unchanged across ETFs."
    )
    stress = (
        " The stress column reruns the same allocations at 15 bp per side."
        if "Stress net return %" in rows
        else ""
    )
    return f"""<section id="sector-comparison"><p class="kicker">SAME METHOD / DIFFERENT ASSETS</p><h2>Does it work across sectors?</h2>
<p>After costs, <b>{profitable} of {n}</b> sector accounts made money and <b>{beat} of {n}</b> beat daily entry in their own ETF. These answer different questions: staying in cash can beat a losing comparator without earning anything.</p>
<p>One US-listed ETF per S&amp;P 500 sector, in sector order. Each starts with its own $10,000. {model} All rows use the same {first['Sessions']} observed sessions ({first['From']} to {first['Through']}), opening limit, same-day exit and 5 bp per side. Daily entry is the same trade attempted every session, not overnight buy-and-hold. Drawdown is the worst fall from a previous closing account high.{stress}</p>
<p><b>What if you simply held the ETF?</b> Passive hold uses adjusted closes from the close before the first test session through the final close, including overnight moves and distributions, before investor trading costs. It is an alternative use of the money, not a test with identical market exposure.</p>
{table(display_rows(rows), 'Sector ETF replays: after-cost returns, matched benchmark, passive hold, fills and drawdown')}
<p>These are simulated fills on observed prices. Sector ETFs share market risk and the same year; this is neither {n} independent tests nor a portfolio. Test a later period before concluding the method generalizes.</p>
<small>Yahoo bars captured {escape(first['Captured UTC'])} · {link('../samples/sectors/us_sector_bars.json','Inspect shared sector prices')} · {link('../assets/sector_ledgers/'+lab.path.stem+'.csv.gz','Download this method’s dated sector ledgers (CSV.gz)')} · {link('../assets/sector_trading_summary.csv','Compare all methods (CSV)')}</small>
{block('uv run python examples/'+lab.path.name+' --sectors')}</section>"""


def research_section(results, stamp):
    p = results["predictions"]
    first = p[p["Signal date"] == p["Signal date"].min()]
    pick = first.loc[first["Ridge bp"].idxmax()]
    scores = results["summary"].set_index("Method")
    files = " · ".join(
        link(f"../assets/ml_research/{key}.csv", key.capitalize() + " CSV")
        for key in results
    )
    return f"""<section id="paper-lab"><p class="kicker">ADVANCED EXPERIMENT / CROSS-SECTIONAL FORECASTS</p>
<h2>Does a better forecast buy a better sector portfolio?</h2>
<p>The SPY exercise asks what one asset will earn. Here the question is which of {p.Ticker.nunique()} sectors will outperform their average next week. A sector can lead even when it loses money. Predict differences between sectors, then check separately whether their ordering is worth trading.</p>
<p>{ref(16)} motivates a comparison of linear and nonlinear forecasts. Ridge adds up four ranked signals; boosted stumps allow each signal to bend separately. Depth-two boosting can also make a momentum forecast depend on the level of volatility. {ref(17)} motivates a simpler rival: just buy the leaders by prior momentum. This is a teaching adaptation, not a replication of either paper.</p>
<p>Rank momentum, recent return, volatility and relative share volume at the last close of each week. Refit every 13 weeks, pooling only earlier completed outcomes. Form targets after the signal close; earn returns only from the <em>next</em> observed close to the following rebalance close. All five portfolios use that clock and the same 5 bp one-way cost. Equal weight owns every sector; the other four divide capital among the three highest scores, sharing ties.</p>
<h3>Forecast accuracy versus portfolio results</h3>{table(results['summary'], 'Sector forecasts and portfolios on the same holding periods')}
<p>Read across the two model rows: boosting reduced squared error by {scores.at['Boosting', 'OOS R2 %']:.3f}% versus zero and ridge by {scores.at['Ridge', 'OOS R2 %']:.3f}%. Their simulated portfolios returned {scores.at['Boosting', 'Net return %']:.3f}% and {scores.at['Ridge', 'Net return %']:.3f}% after costs. Squared error rewards getting magnitudes right across every sector; the portfolio cares about the few names at the top and how often they change.</p>
<p>OOS R² measures squared-error reduction versus forecasting zero sector outperformance, not percentage return. Rank IC measures how well the forecast orders the sectors within each week; a flat forecast has no rank IC. Momentum supplies an order, not a forecast in basis points, so its R² is blank. Mean traded counts both buys and sells; it can exceed 100%. Drawdown is measured at weekly closes, not intraday.</p>
<details><summary>Trace the first decision, not the best one</summary><p>At the {pick['Signal date']} close, ridge ranked {escape(pick.Ticker)} ({escape(pick.Sector)}) highest, forecasting {pick['Ridge bp']:+.3f} bp relative to equal weight. Its last training exit was {pick['Last training exit']}. From the {pick.Entry} entry close to the {pick.Exit} exit close the sector actually earned {pick['Relative bp']:+.3f} bp relative. Only the latter figure required future prices.</p></details>
<h3>Would a different sequence of weeks change the comparison?</h3>{table(results['uncertainty'], 'Paired stationary-bootstrap intervals')}
<p>Positive differences favor depth-two boosting. Following {ref(18)}, resample consecutive runs of weeks (mean length four); keep sectors and rival forecasts together. An interval spanning zero does not distinguish the methods on this evidence. One historical year and correlated ETFs are not a test of future profitability.</p>
<details><summary>Inspect all sectors: forecast skill and average allocation</summary>{table(results['sectors'], 'Forecast errors and target weights by sector')}</details>
<p>{link('../docs/ml-sector-research.md','Read the equations, assumptions and research exercises')} · {link('../examples/ml_research.py','Open the experiment source')} · {link('../samples/sectors/us_sector_bars.json','Inspect the saved prices')}</p>
{block('make ml-research')}<small>Saved Yahoo prices captured {escape(stamp)}. Export unrounded results: {files}.</small></section>"""


def financial_section(lab, *, student=False):
    question, example, interpretation = FINANCIAL_MEANING[lab.path.stem]
    # Some cross-checks refer to the historical replay or its provider.
    check = ""
    if not student:
        check = f"""<details class="cross-check"><summary>Check your reasoning</summary>
<p>{math_prose(CHECKS[lab.path.stem][1])}</p></details>"""
    return f"""<section id="financial-meaning" aria-labelledby="financial-meaning-title">
<p class="kicker">Financial meaning</p>
<h2 id="financial-meaning-title">{escape(question)}</h2>
<p>{math_prose(example)}</p>
<p>{math_prose(interpretation)}</p>{check}</section>"""


def lesson_page(lab, course, sector_rows=None, research_html=None):
    if lab.original_number == 107 and research_html is None:
        from examples import ml_research

        panel, stamp = ml_research.load_panel()
        research_html = research_section(
            ml_research.experiment(ml_research.dataset(panel)), stamp
        )
    sector_html = ""
    if lab.decision_code:
        if sector_rows is None:
            from sector_replay import compare, load_panel

            sector_rows, _ = compare(
                lab.path, runpy.run_path(str(lab.path))["explore"], *load_panel()
            )
        sector_html = sector_section(lab, sector_rows)
    download_detail = accounting_detail = worked_solution = ""
    if lab.path.stem in QUANT_READINGS:
        import quant_input

        dates = lab.sample["Date"]
        symbols = ", ".join(lab.sample.columns.drop("Date"))
        fetch_note = (
            f"`q.adjusted()` selects adjusted closes for {symbols}. This replay contains "
            f"{len(dates)} observed dates from {dates.min()} through {dates.max()}. "
            "Keep the observation dates distinct from the UTC time at which the prices were collected. "
            "The analysis rejects incomplete or nonpositive prices instead of bridging gaps."
        )
        notes = Reading(fetch_note, *QUANT_READINGS[lab.path.stem])

        if "q.account(" in lab.explore_code:
            accounting_detail = (
                f"<details><summary>Trace the holdings, turnover and fee calculation</summary>"
                f'{python_block(inspect.getsource(quant_input.account).rstrip(), "quant_input.py")}</details>'
            )
    elif lab.decision_code:
        import trade_replay as tr

        notes = Reading(
            "The saved input contains Yahoo daily OHLC, adjusted close and volume. Ticket prices use the ordinary, split-normalized USD open and close; adjusted prices used by a signal are not executable prices. The capture timestamp is not the trade date.",
            lab.steps.splitlines()[0],
            "",
        )
        timing = python_block(inspect.getsource(tr.signals), "trade_replay.py")
        decision_heading = "Fit the model and decide the allocation"
        preprocess = tr.panel
        if lab.ledger_group == "strategy":
            import strategy_replay as sr

            preprocess = tr.checked_bars
            timing = python_block(
                inspect.getsource(sr.signal) + inspect.getsource(sr.replay),
                "strategy_replay.py",
            )
            decision_heading = "Apply the fixed entry rule; no model is fitted"
        download_detail = f'<details><summary>Trace the feature dates</summary>{python_block(inspect.getsource(preprocess), "trade_replay.py")}</details>'
        accounting_detail = (
            f"<h3>3. {decision_heading}</h3>"
            + calculation_source(lab)
            + "<p>After the signal close, set a limit 2% above that close and round it down to a cent. Size whole shares against the limit plus entry costs using only available cash. If the next reported open exceeds the limit, the opening order expires. Otherwise model a full fill at the open and an exit at that day’s close. Charge 5 basis points (0.05%) on each notional. Daily bars do not establish auction fills, spreads, depth or market impact; idle cash earns nothing and taxes are excluded.</p>"
            + "<details><summary>Trace the timing and cash ledger</summary>"
            + timing
            + python_block(inspect.getsource(tr.account), "trade_replay.py")
            + "</details>"
        )
    else:
        notes = READINGS[lab.path.stem]

    terms = "".join(
        f"<dt>{escape(term)}</dt><dd>{annotated(meaning)}</dd>"
        for term, meaning in lab.model_terms
    )
    script = lab.path.read_text().split('"""', 2)[-1].strip()
    name = lab.path.name
    ledger = (
        link(
            f"../assets/{lab.ledger_group}_ledgers/{lab.path.stem}.csv",
            "Full dated ledger (CSV)",
        )
        if lab.decision_code
        else ""
    )
    paper = {76: 9, 78: 8, 84: 10, 99: 10}.get(lab.original_number)
    if 205 <= lab.original_number <= 209:
        paper = 8
    elif lab.original_number == 215:
        paper = 32
    background = (
        f"<p>Method background: {ref(paper)}. The paper motivates the concept, not the exact ETF rule or settings shown here.</p>"
        if paper
        else ""
    )
    if lab.ledger_group == "strategy":
        background = f"<p>Research context: {ref(14) if lab.original_number < 146 else ref(15)}. These historical studies motivate reversal or trend hypotheses; they do not validate this SPY rule, horizon, threshold or cost assumption.</p>"
    comparison = ""
    if lab.original_number == 150:
        branch = (
            lab.result.assign(Fills=lab.result.Shares.gt(0))
            .groupby("Branch")[["Fills", "Gross USD", "Costs USD", "Net USD"]]
            .sum()
            .reset_index()
        )
        worked_solution = (
            "<details><summary>Results by branch</summary>"
            + table(branch, "Capstone net P/L by branch, USD")
            + "</details>"
        )
        comparisons = pd.DataFrame(
            trading_summary(item) for item in course if item.ledger_group == "strategy"
        )
        cols = [
            "Lab",
            "Lesson",
            "Filled round trips",
            "Sessions invested %",
            "Gross USD",
            "Costs USD",
            "Net USD",
            "Net return %",
            "Excess vs daily entry pp",
            "Worst drawdown %",
        ]
        comparison = (
            '<section id="strategy-comparison"><h2>Compare all 15 rules on the same SPY sessions</h2>'
            "<p>Each account starts at $10,000. Drawdown measures the worst percentage decline from its previous closing equity peak (including starting cash). More time in cash can beat a losing benchmark without making a profit. Do not pick a rule on this year and call the same year independent evidence.</p>"
            + table(comparisons[cols], "Strategy comparison, in lesson order")
            + link(
                "../assets/strategy_trading_summary.csv", "Export the comparison (CSV)"
            )
            + "</section>"
        )
    if lab.original_number == 104:
        background = f"<p>Check the reporting basis: {ref(11)} reports both GAAP and adjusted diluted EPS. Match the basis before calling a surprise a beat.</p>"
    if 106 <= lab.original_number <= 111:
        import ml_input

        helpers = [ml_input.dataset, ml_input.split]
        if lab.original_number in (108, 111):
            helpers.append(ml_input.up_probability)
        helper_source = "\n\n".join(inspect.getsource(fn).rstrip() for fn in helpers)
        accounting_detail = (
            "<details><summary>Trace the features, labels and model timing</summary>"
            "<p>Stand at the close of the feature date. You can measure the inputs now; the next SPY return is not yet known. Follow <code>Outcome date</code> to see when it becomes a usable training label.</p>"
            f'{python_block(helper_source, "ml_input.py")}</details>'
        )
        background = f"<p>Method guide: {ref(12)}. The examples use chronological data splits, not random folds.</p>"
        if lab.original_number != 107:
            background += link(
                "132_ridge_returns.html#paper-lab",
                "Apply these ideas: a paper-based sector forecasting experiment →",
            )
        if lab.original_number == 109:
            background += f"<p>{ref(13)} introduces the estimator, not a claim that it forecasts SPY moves.</p>"
        if lab.original_number == 111:
            folds = lab.result.loc[lab.result["Fold"].ne("Pooled")]
            n = folds["Test N"]
            model_loss = (n * folds["Model Brier"]).sum() / n.sum()
            base_loss = (n * folds["Baseline Brier"]).sum() / n.sum()
            skill = mathml(
                r"\mathrm{Skill}=1-\frac{B_{\mathrm{model}}}{B_{\mathrm{base}}}"
                rf"\approx {100 * (1-model_loss/base_loss):.3f}\%"
            )
            worked_solution = (
                f"<details><summary>How the pooled Brier score is calculated</summary>"
                f"<p>Multiply each unrounded fold loss by its test count, sum, then divide by {n.sum()} predictions. "
                f"The pooled model loss is {model_loss:.5f} versus {base_loss:.5f} for the baseline. "
                f"Only now calculate skill: {skill}. "
                "A short final fold should not have the same influence as a full one.</p></details>"
            )
    news_extension = (
        "<p>Optional extension: "
        + link(
            "../docs/llm-news-trading.md", "LLM headline review to a paper-only ticket"
        )
        + ". Its classroom labels are invented; a real LLM call requires an API key.</p>"
        if lab.original_number == 223
        else ""
    )
    extras = []
    if sector_html:
        extras.append(("sector-comparison", "Sector comparison"))
    if lab.original_number == 105:
        extras.append(("desk-memo", "Worked research note"))
    if research_html:
        extras.append(("paper-lab", "Sector experiment"))
    if comparison:
        extras.append(("strategy-comparison", "Compare the rules"))
    extras.append(("sources", "Source and references"))
    preview_rows = lab.sample.head(3)
    preview_size = f"{len(lab.sample)} rows × {len(lab.sample.columns)} columns"
    if lab.original_number == 2:
        preview_size = f"{len(preview_rows)} of {len(lab.sample)} rows × {len(lab.sample.columns)} columns"
    body = f"""{financial_section(lab)}
<section id="terminology" aria-labelledby="terminology-title"><h2 id="terminology-title">New terminology</h2>
<p>Read these terms before the chart and calculation. Each explanation uses this lab’s conventions.</p><dl class="terminology">{terms}</dl><p><a href="../index.html#glossary">Browse the course glossary →</a></p></section>
{sample_theory_note(lab)}{theory_section(lab)}
{visual_section(lab, table)}
<section id="walkthrough"><h2>Code walkthrough</h2>{calculation_path(lab)}
<h3>1. Where the input comes from: <code>fetch()</code></h3>
<p>{annotated(notes.fetch)}</p>{python_block(lab.fetch_code, name)}{provider_detail(lab)}{download_detail}
<details><summary>Preview the input to <code>explore()</code> · {preview_size}</summary>
<p>These are the first {len(preview_rows)} rows of the {link('../samples/'+lab.path.stem+'.json', 'saved input (JSON)')}, after the live response was prepared by <code>fetch()</code> and before the calculation.</p>
{table(preview_rows, 'Saved input preview, horizontally scrollable')}</details>
<h3>2. How <code>explore()</code> turns that input into a result</h3>
<p>{annotated(notes.explore)}</p>{python_block(lab.explore_code, name) if lab.decision_code else calculation_source(lab)}{accounting_detail}{holding_period_detail(lab)}{tail_risk_detail(lab)}{volatility_detail(lab)}{option_desk_detail(lab)}{institutional_detail(lab)}{mpt_detail(lab)}{news_detail(lab)}</section>
<section id="result"><p class="kicker">OUTPUT / {escape(lab.source_mode.upper())}</p><h2>Read the result</h2>
<p>Collected <time>{escape(lab.captured)}</time>. First {min(6,len(lab.result))} of {len(lab.result)} result rows. Calculations use unrounded values. A dash means missing, not zero. Scroll wide tables horizontally.</p>
{result_trace(lab, 6)}
{table(lab.result.head(6), 'Sample output, horizontally scrollable')}{ledger}{trading_ticket(lab) if lab.decision_code else worked_reading(lab, notes)}
{worked_solution}{caution_section(lab)}</section>
{evidence_check(lab)}
{sector_html}{desk_memo(course) if lab.original_number == 105 else ''}{research_html or ''}{comparison}
<section id="sources"><h2>Source and references</h2>
{news_extension}<p>Reference: {ref(lab.source)} · {ref(27) if lab.original_number == 160 else ref(6)}</p>{background}
<p>{link('../examples/'+name, name)}</p>{python_block(script, name)}</section>"""
    return shell(lab.title, lab_layout(lab, course, body, extras), "../")


def shortlist(course):
    paths = [
        (
            "Learn yfinance",
            "Read a bar, compare adjusted and ordinary prices, then check a multi-ticker download. Finish by labeling the return an opening buyer could earn.",
            [
                (1, "Price bars"),
                (2, "Dividends"),
                (3, "Batch returns"),
                (47, "Audit bars"),
                (151, "Build the label"),
            ],
        ),
        (
            "Test a quantitative rule",
            "If you can read a price panel, follow one signal into a funded account. Deliver a ledger you can reconcile against both cash and daily entry.",
            [
                (38, "Drawdowns"),
                (42, "Overnight vs session"),
                (84, "Signal delay"),
                (95, "Turnover"),
                (152, "Reconcile a ticket"),
            ],
        ),
        (
            "Test an ML trading model",
            "Start with the order convention in Lab 130. Fit on earlier outcomes, compare with a simple forecast, then check profits after fees.",
            [
                (93, "Purge labels"),
                (107, "Ridge vs a baseline"),
                (111, "Walk-forward scores"),
                (112, "Fee hurdle"),
                (153, "Compare targets"),
            ],
        ),
        (
            "Audit a risk forecast",
            "Can the bond sleeve hurt more than stocks on the portfolio’s worst days? Attribute the loss, issue two limits, and see which model anticipated the severity of breaches.",
            [
                (154, "Attribute the tail"),
                (155, "Forecast the limit"),
                (156, "Check for clusters"),
                (157, "Score severity"),
            ],
        ),
        (
            "Read VIX and Korean volatility",
            "What did the options market price, and what did the stock index actually do? Compare a Korean forecast with its later outcome, then write a Seoul closing note without using a future US quote.",
            [
                (158, "Read VIX"),
                (159, "Measure KOSPI swings"),
                (160, "Check VKOSPI"),
                (161, "Align the two closes"),
            ],
        ),
        (
            "Price an option strategy",
            "Start with SPY’s implied volatility versus recent realized moves. Price the move you would need to buy, the range you could sell with protection, and the upside you would give up to hedge shares.",
            [
                (162, "Compare IV and RV"),
                (163, "Buy a straddle"),
                (164, "Stress an iron condor"),
                (165, "Hedge with a collar"),
            ],
        ),
        (
            "Brief a funding committee",
            "Learn to distinguish a yield from a return, a duration hedge from a payment match, and a stress deficit from a forecast.",
            [
                (166, "Read a yield move"),
                (173, "Price one basis point"),
                (180, "Break the hedge"),
                (198, "Bridge the surplus"),
                (200, "Write the stress memo"),
            ],
        ),
        (
            "Build and test an efficient portfolio",
            "Start with the dollars in each sleeve, rule out dominated mixes, then test whether the estimated winner beat equal weight after fees.",
            [
                (201, "Price to portfolio"),
                (207, "Draw the frontier"),
                (210, "Choose a risky fund"),
                (220, "Test frozen weights"),
            ],
        ),
        (
            "Audit news before using sentiment",
            "Normalize both Yahoo news payloads, abstain on ambiguous headlines, and audit one observed snapshot rather than inventing a historical news tape.",
            [
                (221, "Ticker news"),
                (222, "Search headlines"),
                (223, "Coverage and deduplication"),
            ],
        ),
    ]
    cards = []
    for title, goal, items in paths:
        sequence = " → ".join(
            link(course[new_id(n) - 1].url, f"{new_id(n):02d} {label}")
            for n, label in items
        )
        cards.append(
            f"<div><h3>{escape(title)}</h3><p>{escape(goal)}</p><p>{sequence}</p></div>"
        )
    return (
        '<section id="shortlist" class="goal-paths" aria-labelledby="goals-title"><h2 id="goals-title">Choose labs by goal</h2>'
        f'<p>Choose one path or follow an SPY trade from signal to outcome: <span class="sample-route">{new_id(151)} → {new_id(152)} → {new_id(153)}</span>.</p>'
        + '<div class="goal-grid">'
        + "".join(cards)
        + "</div></section>"
    )


def price_bar_figure(lab):
    """Draw the same unadjusted daily bars and dollar range used in lesson 01."""
    bars = lab.result
    complete = bars.dropna(subset=["Open", "High", "Low", "Close"])
    if complete.empty:
        return f'<figure class="bar-figure"><h2>Reading a price bar</h2><p>No complete price bars in the saved input.</p>{link(lab.url, "Open the lab →")}</figure>'
    low, high = complete.Low.min(), complete.High.max()
    span = high - low or 1
    bottom, top = low - span * 0.1, high + span * 0.1

    def level(price):
        return 100 * (price - bottom) / (top - bottom)

    marks = []
    days = []
    for row in complete.itertuples():
        day = pd.Timestamp(row.Date).strftime("%b %d")
        color = "rise" if row.Close >= row.Open else "fall"
        tip = f"{day} · Open ${row.Open:.2f}, high ${row.High:.2f}, low ${row.Low:.2f}, close ${row.Close:.2f}"
        marks.append(
            f"""<div class="session {color}" title="{escape(tip)}" style="--low:{level(row.Low):.4f}%;--high:{level(row.High):.4f}%;--base:{level(min(row.Open,row.Close)):.4f}%;--cap:{level(max(row.Open,row.Close)):.4f}%"><i></i><b></b></div>"""
        )
        days.append(f"<span>{day}</span>")
    ticks = "".join(
        f'<div class="gridline" style="bottom:{n}%"><span>{bottom + n / 100 * (top-bottom):.1f}</span></div>'
        for n in (0, 50, 100)
    )
    first = complete.iloc[0]
    date = pd.Timestamp(first.Date)
    rise = mathml(r"\mathrm{Close}\ge\mathrm{Open}")
    fall = mathml(r"\mathrm{Close}<\mathrm{Open}")
    return f"""<figure class="bar-figure">
<div class="figure-meta"><span>FIG. 01 / DAILY BARS</span><span>{escape(lab.source_mode.upper())}</span></div>
<h2>Reading a price bar</h2><p class="market-label">SPY <span>/</span> Price in USD <span>/</span> {date:%Y}</p>
<div class="bar-plot" role="img" aria-label="SPY daily candlesticks. Wicks span each session’s low to high. Bodies connect the open and close. The first session ranged from ${first.Low:.2f} to ${first.High:.2f}.">
<div class="plot-grid">{ticks}<div class="sessions">{''.join(marks)}</div></div>
<div class="plot-dates">{''.join(days)}</div></div>
<div class="plot-key"><span class="rise-key">{rise}</span><span class="fall-key">{fall}</span></div>
<p class="chart-reading">The wick spans the day’s low and high. The body connects its opening and closing prices.</p>
<figcaption><div><span class="figure-meta">{date:%b %d} / HIGH − LOW</span><strong>{mathml(f'{first.High:.2f}-{first.Low:.2f}')} USD</strong></div><div><span class="figure-meta">SESSION RANGE</span><strong>${first['Range USD']:.2f}</strong></div></figcaption></figure>"""


def book_page(stage, start, rows, pages):
    """One topic per page, linked across chapter boundaries in reading order."""
    position = pages.index(start)
    page = stage.tracks.index(start) + 1
    previous = (
        f'<a rel="prev" href="#track-{pages[position - 1]:02d}">← Previous</a>'
        if position
        else '<span aria-hidden="true"></span>'
    )
    following = (
        f'<a rel="next" href="#track-{pages[position + 1]:02d}">Next →</a>'
        if position + 1 < len(pages)
        else '<span aria-hidden="true"></span>'
    )
    return f"""<div class="lab-track" id="track-{start:02d}">
<nav class="turn-page" aria-label="Turn page">{previous}<span>Page {page} of {len(stage.tracks)}</span>{following}</nav>
<h4 tabindex="-1">{escape(TRACKS[start])}</h4>
<p class="topic-brief">{escape(TOPIC_BRIEFS[start])}</p><ol>{rows}</ol></div>"""


def course_directory(course, *, compact=False):
    route = []
    directory = []
    by_number = {lab.number: lab for lab in ordered_course(course)}
    guided = set(primary_order())
    pages = [start for stage in STAGES for start in stage.tracks]
    legacy_stages = (1, 13, 51, 101, 136, 166, 201)
    for i, stage in enumerate(STAGES, 1):
        count = sum(
            number in guided for start in stage.tracks for number in TRACK_LABS[start]
        )
        aliases = "".join(
            f'<span id="stage-{number}"></span>'
            for number in legacy_stages
            if STAGE_OF[new_id(number)] == stage
        )
        route.append(
            f"""<li><a href="#stage-{stage.slug}"><span class="route-number">{i:02d}</span>
<strong>{escape(stage.name)}</strong><span class="route-range">{count} labs <b aria-hidden="true">↘</b></span></a></li>"""
        )
        tracks = []
        for track_start in stage.tracks:
            track = TRACKS[track_start]
            labs = [by_number[n] for n in TRACK_LABS[track_start] if n in guided]
            rows = "".join(f"""<li><a class="lab-row" href="{lab.url}">
<span class="lab-id">{lab.number:02d}</span><span><strong>{escape(lab.title)}</strong><small>{escape(OPENINGS[lab.path.stem])}</small></span>
<code>{escape(lab.api)}</code></a></li>""" for lab in labs)
            if compact:
                tracks.append(book_page(stage, track_start, rows, pages))
                continue
            tracks.append(
                f"""<details class="lab-track" id="track-{track_start:02d}"{' open' if track_start == 1 else ''}>
<summary><span>{escape(track)}</span><small>{len(labs)} labs</small></summary>
<p class="topic-brief">{escape(TOPIC_BRIEFS[track_start])}</p><ol>{rows}</ol></details>"""
            )
        if compact:
            topics = "".join(
                f'<li>{link(f"#track-{start:02d}", TRACKS[start])}</li>'
                for start in stage.tracks
            )
            before = (
                link(f"#stage-{STAGES[i - 2].slug}", "← Prev chapter") if i > 1 else ""
            )
            after = (
                link(f"#stage-{STAGES[i].slug}", "Next chapter →")
                if i < len(STAGES)
                else ""
            )
            content = f"""<div class="chapter-title">{aliases}
<nav class="chapter-nav" aria-label="Chapter navigation">{link('#course', 'Contents')}{before}{after}</nav>
<p class="folio">Chapter {i:02d} / {len(STAGES):02d}</p><h3>{escape(stage.name)}</h3>
<p>{escape(stage.outcome)}</p>{chapter_start(stage)}<ol class="topic-list">{topics}</ol></div>
<div class="book-pages">{''.join(tracks)}</div>"""
        else:
            content = f"""<div class="stage-intro">{aliases}<p class="guide-label">Stage {i:02d} / {count} labs</p>
<h3>{escape(stage.name)}</h3><p>{escape(stage.outcome)}</p>{chapter_start(stage)}</div><div>{''.join(tracks)}</div>"""
        directory.append(
            f'<section class="stage" id="stage-{stage.slug}">{content}</section>'
        )

    archived = "".join(
        f'<li><a class="archive-row" href="{lab.url}">{lab.number:02d} · {escape(lab.title)}</a></li>'
        for lab in (by_number[number] for number in PRUNED_LABS)
    )
    label = f"{len(PRUNED_LABS)} optional comparison labs"
    back = link("#course", "← Contents", "book-back") if compact else ""
    directory.append(
        f'<section class="research-resources" id="optional-archive">{back}<h2>{label}</h2>'
        "<p>Overlapping diagnostics, portfolio-grid and trading-rule variants are outside the guided path. "
        "Their saved inputs, losing accounts and dated evidence remain available for auditing; "
        "they are not independent alpha discoveries.</p>"
        f'<ol class="archive-list">{archived}</ol></section>'
    )
    return "".join(route), "".join(directory)


def featured_bar(lab):
    """Illustrate the first complete saved session, with alternating labels."""
    bars = lab.result.dropna(subset=["Open", "High", "Low", "Close", "Range USD"])
    if bars.empty:
        return ""
    bar = bars.iloc[0]
    spread = bar["Range USD"]

    def y(price):
        return 24 + 152 * (bar.High - price) / spread if spread else 100

    top, bottom = sorted((y(bar.Open), y(bar.Close)))
    upper, lower = ("Open", "Close") if bar.Open >= bar.Close else ("Close", "Open")
    labels = "".join(
        f'<path d="M210 {y(bar[key]):.2f} L{x} {level}"/>'
        f'<text x="{x}" y="{level - 6}" text-anchor="{align}">{key}  ${bar[key]:.2f}</text>'
        for key, x, level, align in (
            ("High", 24, 30, "start"),
            (upper, 396, 63, "end"),
            (lower, 24, 147, "start"),
            ("Low", 396, 180, "end"),
        )
    )
    return f"""<figure class="plate">
<svg viewBox="0 0 420 200" role="img" aria-label="SPY open ${bar.Open:.2f}, high ${bar.High:.2f}, low ${bar.Low:.2f}, close ${bar.Close:.2f}">
{labels}<line x1="210" x2="210" y1="{y(bar.High)}" y2="{y(bar.Low)}"/>
<rect x="190" y="{top:.2f}" width="40" height="{max(1, bottom - top):.2f}" class="{'up' if bar.Close >= bar.Open else 'down'}"/></svg>
<figcaption>SPY · {pd.Timestamp(bar.Date):%d %b %Y} <strong>Range ${spread:.2f}</strong></figcaption></figure>"""


def home(course):
    route, directory = course_directory(course, compact=True)
    first = course[0]
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def pip_install(requirements):
        return block(
            "python -m pip install " + " ".join(f'"{item}"' for item in requirements)
        )

    navigation = f"""<div class="academy-nav">
{link('#course', 'Labs')}{link('#shortlist', 'Paths')}{link('#essential-guides', 'Guides')}{link('#glossary', 'Glossary')}{link('#setup', 'Setup')}</div>"""
    body = f"""<div class="guide-home academy">
<div class="view" id="course">
<article class="feature"><p class="folio">Featured lesson <span>01</span></p>
<h1>Reading a <em>price bar</em></h1>
<p class="standfirst">{escape(OPENINGS[first.path.stem])}</p>
{link(first.url, 'Read lab 01 →', 'button')}
{featured_bar(first)}</article>
<div class="chapters"><div id="reading-shelf" hidden></div><div class="contents-line"><h2>Chapters</h2>{link('capabilities.html', 'Course map ↗')}</div>
<div class="lab-search" hidden><input id="lab-query" type="search" aria-label="Search by topic, number or API" placeholder="Search all {len(course)} labs" aria-controls="lab-directory"><button id="clear-query" hidden>Clear</button></div>
<p id="lab-count" aria-live="polite"></p>
<nav class="book-contents" aria-label="Table of contents"><ol id="chapter-list">{route}</ol>
{link('#optional-archive', f'{len(PRUNED_LABS)} optional comparison labs →')}
<p class="catalog-note">{len(primary_order())} guided labs · Lab numbers follow the learning order.</p></nav></div>
<div id="lab-directory">{directory}</div></div>
<div class="view">{shortlist(course)}
<p class="supplement">{link('student_edition/workbook.html', 'Mastery workbook')} · {link('student_edition/trading_path.html', 'Trading practicum')}</p></div>
<div class="view">{glossary(course)}</div>
<div class="view">{guide_directory(course)}
<p class="supplement">{link('docs/institutional-desk.md', 'Institutional desk worksheet →')}</p>
<details class="comparisons"><summary>Compare strategy replays</summary>
<ul><li>{link('assets/ml_trading_summary.csv','24 ML trading replays (CSV)')}</li><li>{link('lessons/176_regime_switch.html#strategy-comparison','15 fixed-rule strategies')}</li>
<li>{link('lessons/132_ridge_returns.html#paper-lab','Research lab: does more accurate sector forecasting improve net returns?')}</li>
<li>{link('lessons/162_mean_reversion_zscore.html#sector-comparison','One dip-buying rule across 11 sectors')} · {link('assets/sector_trading_summary.csv','All sector results (CSV)')}</li></ul></details></div>
<div class="view">
<section id="setup" class="guide-setup"><div><p class="guide-label">Local setup</p><h2>Run your first lab</h2><p>Open any lesson directly from disk. To run the code, use Python 3.14 and uv. Installation needs an internet connection.</p></div>
<div><h3>1. Install the environment</h3><p>In the project directory, run</p>{block('uv sync --locked')}
<h3>2. Replay the saved session data</h3>{block('uv run --offline --no-sync python examples/01_first_bars.py')}
<p>In {link(first.url, 'lesson 01')}, follow the price range from the chart to the Python calculation and {link(first.url + '#result', 'see the result')}. Continue with {link(course[1].url, 'price changes and dividends')}.</p>
<details id="pip-setup"><summary>Alternative: install with pip instead of uv</summary><p>This route does not use the lockfile. Create a virtual environment with Python 3.14 (<code>python -m venv .venv</code>; use <code>python3</code> or <code>py</code> if that is your launcher). Activate it with <code>source .venv/bin/activate</code> on macOS/Linux or <code>.\\.venv\\Scripts\\Activate.ps1</code> in Windows PowerShell.</p>
<p>For replaying the examples, install the runtime dependencies:</p>{pip_install(manifest['project']['dependencies'])}
<p>In the activated environment replace <code>uv run --offline --no-sync python</code> in any replay command with <code>python</code>. For example:</p>{block('python examples/01_first_bars.py')}
<p>Only if you are building the HTML or student ZIP from the source checkout, also install the build dependencies:</p>{pip_install(manifest['dependency-groups']['dev'])}
<p>Then use <code>python build_site.py</code> for the guide or <code>python student_edition/build.py</code> for the ZIP. Reading the built pages requires neither installation.</p></details></div></section>
</div>
</div><script src="assets/guide.js" defer></script><script src="assets/reading.js" defer></script>"""
    return shell(
        "Start here", body, extra_css="assets/guide.css", navigation=navigation
    )


def capability_graph(course):
    """Render the curriculum as an offline stage → track → lab tree."""
    # Safari can suppress the list role when CSS hides markers outside navigation.
    # https://bugs.webkit.org/show_bug.cgi?id=259487
    by_number = {lab.number: lab for lab in ordered_course(course)}

    def tag(count, noun):
        return f'{count} {noun}{"s" if count != 1 else ""}'

    stages = []
    for i, stage in enumerate(STAGES, 1):
        branches = []
        for num in stage.tracks:
            title = TRACKS[num]
            labs = [by_number[number] for number in TRACK_LABS[num]]
            leaves = "".join(
                f'<li><a class="cap-leaf" href="{escape(lab.url)}">'
                f'<span class="cap-id">{lab.number:02d}</span><span><strong>{escape(lab.title)}</strong>'
                f"<code>{escape(lab.api)}</code><small>{escape(lab.output)}</small></span></a></li>"
                for lab in labs
            )
            branches.append(
                f"""<li><details class="cap-track"{' open' if num == 1 else ''}>
<summary><span>{escape(title)}</span><small>{tag(len(labs), 'lab')}</small></summary>
<ul class="cap-labs" role="list">{leaves}</ul></details></li>"""
            )
        stages.append(f"""<li><details class="cap-stage"{' open' if i == 1 else ''}>
<summary><span><span class="cap-id">Stage {i:02d}</span><strong>{escape(stage.name)}</strong></span>
<small>{tag(len(branches), 'track')} · {tag(sum(len(TRACK_LABS[start]) for start in stage.tracks), 'lab')}</small></summary>
<p class="cap-outcome">{escape(stage.outcome)}</p><ul class="cap-tracks" role="list">{''.join(branches)}</ul>
</details></li>""")

    return f"""<section class="cap-graph" id="capability-graph" aria-labelledby="cap-graph-title">
<p class="kicker">COURSE GRAPH</p><h2 id="cap-graph-title">Explore capabilities by topic</h2>
<p>Open a stage, then a track. Each lab node shows what it uses and what it produces.
Lines show how the course is organized, not prerequisites.</p>
<p>{link('#capability-table', 'Skip to the full table ↓')}</p>
<div class="cap-tree"><p class="cap-root"><strong>{COURSE_NAME}</strong>
<small>{tag(len(STAGES), 'stage')} · {tag(len(TRACKS), 'track')} · {tag(len(course), 'lab')}</small></p>
<ul class="cap-stages" role="list">{''.join(stages)}</ul></div></section>"""


def capability_table(course):
    rows = "".join(
        f'<tr id="track-{lab.number:02d}"><th scope="row">{link(lab.url, f"{lab.number:02d} · {lab.title}")}</th><td><code>{escape(lab.api)}</code></td><td>{escape(lab.output)}</td></tr>'
        for lab in ordered_course(course)
    )
    return f"""<section id="capability-table"><h2>All capabilities</h2>{track_links()}
<div class="scroll" role="region" aria-label="Capabilities table, scroll horizontally" tabindex="0"><table><thead><tr><th scope="col">Task & lesson</th><th scope="col">Python entry point</th><th scope="col">Output</th></tr></thead><tbody>{rows}</tbody></table></div></section>"""


def capabilities(course):
    releases = [
        ("1.4.x", 6, "Region-scoped sector and industry views."),
        (
            "1.5.x",
            5,
            "Valuation retrieval switched to the time-series API. 1.5.0 was retracted; study 1.5.1.",
        ),
        ("1.6.x", 7, "Dividend fields for equity screener queries."),
        ("1.7.x", 8, "Lazy access to tradingPeriods."),
        (
            "1.8.x",
            9,
            "Choose GAAP or normalized EPS; fetch multi-ticker calendars (lab 23) with bounded concurrency.",
        ),
    ]
    history = "".join(
        f'<li><b>{v}</b> {escape(s)} {link(course[new_id(n)-1].url,f"Open lab {new_id(n):02d} →")}</li>'
        for v, n, s in releases
    )
    body = f"""<p class="kicker">REFERENCE / CAPABILITY MAP</p><h1>What can I build?</h1><p class="lede">Match a task to its Python entry point and the actual output it produces.</p>
<p>Every lab can replay its <b>saved sample</b>, use <b>--practice</b> for invented data, or use <b>--input JSON</b> for a local experiment. These modes work offline after setup. <b>--csv PATH</b> exports all rows: look for <code>Captured UTC</code> for a provider capture, <code>Scenario</code> for classroom data, or parent source and input SHA-256 for an edited copy. Only <b>--live</b> and <b>--record</b> contact a provider.</p>
{capability_graph(course)}{capability_table(course)}
<section><p class="kicker">VERSION LENS</p><h2>Five release families in practice</h2><p>These are changes introduced in each family, all demonstrated on the pinned 1.8.0 environment. {ref(6)} · {ref(7)}</p><ul class="versions">{history}</ul></section>
<section class="caution"><h2>If a live request fails</h2><p>Read the error before retrying. With empty data, check the symbol, exchange suffix, date window and available fields. With a rate limit, stop and try a smaller request later. Remove --live to keep learning from the saved sample; the program never substitutes it silently.</p></section>
<h2>Sources & further reading</h2><ul>{''.join('<li>'+ref(i)+'</li>' for i in SOURCES)}</ul>"""
    return shell("Capability map", body, extra_css="assets/capability-graph.css")


if __name__ == "__main__":
    from sector_replay import compare, load_panel

    from examples import ml_research

    course = load_course()
    (ROOT / "lessons").mkdir(exist_ok=True)
    summaries = {"ml": [], "strategy": []}
    sector_panel = load_panel()
    research = ml_research.experiment(ml_research.dataset(sector_panel[0]))
    ml_research.export(research, sector_panel[1], ROOT / "assets/ml_research")
    research_html = research_section(research, sector_panel[1])
    sector_summaries = []
    sector_dir = ROOT / "assets/sector_ledgers"
    sector_dir.mkdir(parents=True, exist_ok=True)
    for item in course:
        sector_rows = None
        if item.decision_code:
            sector_rows, sector_days = compare(
                item.path, runpy.run_path(str(item.path))["explore"], *sector_panel
            )
            sector_summaries.append(sector_rows)
            sector_days.to_csv(
                sector_dir / f"{item.path.stem}.csv.gz",
                index=False,
                compression={"method": "gzip", "mtime": 0},
            )
            ledgers = ROOT / "assets" / f"{item.ledger_group}_ledgers"
            ledgers.mkdir(parents=True, exist_ok=True)
            item.result.assign(**{"Captured UTC": item.captured}).to_csv(
                ledgers / f"{item.path.stem}.csv", index=False
            )
            summaries[item.ledger_group].append(trading_summary(item))
        (ROOT / item.url).write_text(
            lesson_page(
                item,
                course,
                sector_rows,
                research_html if item.original_number == 107 else None,
            )
        )
    pd.concat(sector_summaries, ignore_index=True).to_csv(
        ROOT / "assets/sector_trading_summary.csv", index=False
    )
    for group, rows in summaries.items():
        pd.DataFrame(rows).to_csv(
            ROOT / "assets" / f"{group}_trading_summary.csv", index=False
        )
    (ROOT / "capabilities.html").write_text(capabilities(course))
    (ROOT / "index.html").write_text(home(course))
    (ROOT / "guides").mkdir(exist_ok=True)
    for essential in GUIDES:
        (ROOT / essential.url).write_text(render_guide(essential, course, shell=shell))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/financial-lab-review.md").write_text(financial_review(course))
    print(
        f"Built {len(course) + len(GUIDES) + 2} static pages "
        f'({len(course)} lessons, {len(GUIDES)} essential guides, two indexes): {ROOT / "index.html"}'
    )
