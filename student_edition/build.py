"""Build a standalone, offline student ZIP from teaching source and invented inputs."""

import hashlib
import json
import sys
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_site as guide  # noqa: E402 - direct script execution needs the checkout root above
from essential_guides import GUIDES  # noqa: E402 - import after checkout root
from essential_guides import directory as guide_directory  # noqa: E402
from essential_guides import render as render_guide  # noqa: E402
from examples.practice_data import PROVIDER, SCENARIO  # noqa: E402 - same checkout root
from student_edition.verify import MANIFEST, verify  # noqa: E402 - same checkout root

DEST = ROOT / "output" / "quant-research-student.zip"
FILES = (
    "pyproject.toml",
    "uv.lock",
    "assets/course.css",
    "assets/lab.css",
    "assets/guide.css",
    "assets/guide.js",
    "assets/lab.js",
    "assets/capability-graph.css",
    "assets/fonts/dm-sans-latin.woff2",
    "assets/fonts/stix-two-text-latin.woff2",
    "assets/fonts/dm-sans-OFL.txt",
    "assets/fonts/stix-two-text-OFL.txt",
    "examples/lab.py",
    "examples/lab_ids.py",
    "examples/practice_data.py",
    "examples/quant_input.py",
    "examples/ml_input.py",
    "examples/equity_input.py",
    "examples/chain_input.py",
    "examples/trade_replay.py",
    "examples/strategy_replay.py",
    "examples/holding_period.py",
    "examples/tail_risk.py",
    "examples/volatility_input.py",
    "examples/option_desk.py",
    "docs/option-strategy-desk.md",
    "examples/institutional_desk.py",
    "examples/modern_portfolio.py",
    "examples/news_input.py",
    "examples/llm_news_trading.py",
    "docs/llm-news-trading.md",
    "student_edition/workbook.html",
    "student_edition/capstone.py",
    "student_edition/trading_path.html",
    "student_edition/desk_practicum.py",
    "student_edition/auction_cases.csv",
    "student_edition/research_record.md",
    "student_edition/fx_hedge_audit.html",
    "student_edition/fx_hedge_audit.py",
    "student_edition/fx_hedge_case.json",
    "student_edition/fx_performance.html",
    "student_edition/fx_performance.py",
    "student_edition/fx_case.csv",
    "student_edition/twr_audit.html",
    "student_edition/twr_audit.py",
    "student_edition/twr_case.csv",
    "student_edition/daily_reset_audit.html",
    "student_edition/daily_reset_audit.py",
    "student_edition/daily_reset_cases.json",
    "student_edition/settlement_audit.html",
    "student_edition/settlement_audit.py",
    "student_edition/settlement_cases.json",
    "student_edition/parity_audit.html",
    "student_edition/parity_audit.py",
    "student_edition/parity_cases.json",
    "student_edition/convexity_audit.html",
    "student_edition/convexity_audit.py",
    "student_edition/convexity_cases.json",
    "student_edition/revenue_vintage_audit.html",
    "student_edition/revenue_vintage_audit.py",
    "student_edition/revenue_vintages.csv",
    "student_edition/macro_vintage_audit.html",
    "student_edition/macro_vintage_audit.py",
    "student_edition/macro_vintages.json",
    "student_edition/feature_selection_audit.html",
    "student_edition/feature_selection_audit.py",
    "student_edition/feature_selection_case.csv",
    "student_edition/universe_audit.html",
    "student_edition/universe_audit.py",
    "student_edition/universe_case.json",
)

CASE_GROUPS = (
    (
        "Report portfolio performance",
        (
            (
                "fx_performance.html",
                "Translate USD performance into KRW",
                "Reconcile a portfolio and its benchmark using only exchange rates available by the cutoff.",
            ),
            (
                "twr_audit.html",
                "Separate deposits from investment returns",
                "Explain why account growth, investment profit and time-weighted return can point in different directions.",
            ),
            (
                "fx_hedge_audit.html",
                "Audit a fixed-notional currency hedge",
                "Reconcile forward settlement and the part of the portfolio that still moves with FX.",
            ),
        ),
    ),
    (
        "Reconstruct a research decision",
        (
            (
                "revenue_vintage_audit.html",
                "Replay revenue before a correction",
                "Use filing IDs and availability times to preserve the original growth decision.",
            ),
            (
                "macro_vintage_audit.html",
                "Replay a macro regime across GDP vintages",
                "Classify each cutoff using exact quarterly and monthly year-earlier levels.",
            ),
            (
                "universe_audit.html",
                "Freeze the eligible stock universe",
                "Recompute rank correlation without dropping a stock that was eligible at the signal.",
            ),
            (
                "feature_selection_audit.html",
                "Find a leaked feature choice",
                "Change only test outcomes and check which feature selector changes with them.",
            ),
        ),
    ),
    (
        "Audit product payoffs",
        (
            (
                "daily_reset_audit.html",
                "Link daily leveraged returns",
                "Compare +2× and −2× exposures with naive period multiples, before and after modeled fees.",
            ),
            (
                "parity_audit.html",
                "Check European option parity",
                "Use synchronized bid and ask quotes to test whether a midpoint gap survives the spreads.",
            ),
            (
                "convexity_audit.html",
                "Check call quote convexity",
                "Test whether three synchronized call quote bands admit a locally convex price slice.",
            ),
            (
                "settlement_audit.html",
                "Separate AM and PM settlement",
                "Reconcile official settlement values without calling a pending payoff zero.",
            ),
        ),
    ),
)

# These API exercises in the historical edition use live queries or a larger snapshot.
OFFLINE_EXERCISES = {
    3: "Locate the gap in QQQ. How many adjacent return rows does one missing price affect?",
    5: "Add a fictional quarter of P/E observations. Which value still represents Current?",
    6: "Add a third invented constituent with market weight 0.05. What can the three weights establish about omitted companies?",
    7: "Add a fictional row with an absent shortName. Which fields still identify a listing?",
    10: "Remove one event date. How does the count change, and why would a filled zero mislead?",
    20: "Compare the two horizons. Can a seven-day revision reverse the sign of the thirty-day change?",
    24: "Set the later median target to 120, keeping prices unchanged. Which effect vanishes, and can you reconcile the remaining distance change?",
    25: "Construct a second fund with 85% bonds and 10% stocks. Which allocations change? Then run --lookthrough-case and reconcile each fund’s technology equity weight to total NAV.",
    26: "Reconcile the final cumulative percentage to the two holdings. What would normalizing the list to 100% hide?",
    29: "Double the smaller company’s weight. What happens to the ratio against the leader?",
    31: "Round-trip the identifiers through a text column. What listing information would an integer discard?",
    46: "Raise only the far expiry’s call IV by 0.02. By how many percentage points does its reading change?",
    101: "Replace one peer’s earnings with a loss. Which premium comparisons still have two usable peers?",
}


def shell(title, body, prefix="", home=False, extra_css=""):
    theme = f'<link rel="stylesheet" href="{prefix}assets/guide.css">' if home else ""
    if extra_css:
        theme += f'<link rel="stylesheet" href="{prefix}{escape(extra_css)}">'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} · {guide.COURSE_NAME}</title>
<link rel="stylesheet" href="{prefix}assets/course.css"><link rel="stylesheet" href="{prefix}assets/lab.css">{theme}</head>
<body><a class="skip" href="#main">Skip to content</a><header><nav aria-label="Course"><a class="brand" href="{prefix}index.html">{guide.COURSE_NAME}</a>
<a href="{prefix}student_edition/workbook.html">Mastery workbook</a></nav></header><main id="main">{body}</main>
<footer>Student edition · Original synthetic data · {SCENARIO} · {guide.ref(1)}</footer></body></html>"""


def case_directory():
    groups = []
    for title, cases in CASE_GROUPS:
        entries = "".join(
            f'<li><a href="student_edition/{escape(path)}">{escape(label)}</a>'
            f"<p>{escape(task)}</p></li>"
            for path, label, task in cases
        )
        groups.append(f"<div><h3>{escape(title)}</h3><ul>{entries}</ul></div>")
    return f"""<section class="research-resources case-directory" id="professional-cases"
aria-labelledby="professional-cases-title"><h2 id="professional-cases-title">Professional cases</h2>
<p>Pick a reporting or research question. Each case includes an invented input, a standard-library replay and a check you can reproduce offline.</p>
<div class="case-directory-grid">{''.join(groups)}</div></section>"""


def start_page(course):
    route, directory = guide.course_directory(course)
    return shell(
        "Start here",
        f"""<div class="guide-home"><div class="guide-intro"><div class="intro-copy">
<p class="guide-label">Student edition · Python and yfinance</p><h1>yfinance quant<br><em>research labs.</em></h1>
<p class="intro-description">Build a price report, test a forecast against a baseline, and defend a trading decision after fees.
All {len(course)} labs run on original synthetic data.</p><div class="intro-actions">
<a class="button" href="student_edition/workbook.html">Start the workbook →</a><a href="student_edition/trading_path.html">Quant trading practicum (steps 6–12)</a><a href="#essential-guides">22 essential guides</a><a href="#professional-cases">Browse the professional cases</a><a href="capabilities.html">Capability map</a><a href="{course[0].url}">Try the first lab</a></div></div>
<p>{len(guide.primary_order())} guided labs · {guide.link('#optional-archive', f'{len(guide.PRUNED_LABS)} optional comparison labs')} remain available for specialist review.</p>
{guide.price_bar_figure(course[0])}</div>{guide.shortlist(course)}{guide_directory(course)}
<nav class="route" aria-labelledby="route-title"><h2 id="route-title">Choose a starting point</h2><p>Lab numbers follow this reading path in the Python files, sample inputs, and lesson navigation.</p><ol>{route}</ol></nav>
{case_directory()}
<section class="directory"><div class="directory-head"><h2>Lesson index</h2><div class="lab-search" hidden>
<label for="lab-query">Find a lab</label><input id="lab-query" type="search" aria-controls="lab-directory"></div></div>
<p id="lab-count" aria-live="polite"></p><div id="lab-directory">{directory}</div></section></div>
<script src="assets/guide.js" defer></script>""",
        home=True,
    )


def capability_page(course):
    return shell(
        "Capability map",
        f"""<p class="kicker">STUDENT EDITION / CAPABILITY MAP</p>
<h1>What can I build?</h1><p class="lede">Find a lab by topic, Python entry point, or output.
Every lab in this edition uses original synthetic data.</p>
{guide.capability_graph(course)}{guide.capability_table(course)}""",
        extra_css="assets/capability-graph.css",
    )


def lesson_page(lab, course):
    stem = lab.path.stem
    meaning = "".join(
        f"<p>{guide.math_prose(p)}</p>" for p in guide.FINANCIAL_MEANING[stem]
    )
    terms = "".join(
        f"<dt>{escape(k)}</dt><dd>{guide.annotated(v)}</dd>" for k, v in lab.model_terms
    )
    field, question = guide.CHECKS[stem]
    prompt = OFFLINE_EXERCISES.get(lab.original_number, lab.exercise)
    live_code = guide.python_block(lab.fetch_code, lab.path.name) + guide.ref(
        lab.source
    )
    live_note = "<p>This function illustrates the data interface. The classroom replay uses the supplied synthetic JSON.</p>"
    if 201 <= lab.original_number <= 220:
        live_example = (
            "<h3>Live data interface</h3>"
            + live_note
            + live_code
            + guide.mpt_download(lab)
        )
    else:
        live_example = (
            "<details><summary>Read the live data example</summary>"
            + live_note
            + "\n"
            + live_code
            + "</details>"
        )
    source = (
        guide.python_block(lab.explore_code, lab.path.name)
        + guide.holding_period_detail(lab)
        + guide.tail_risk_detail(lab)
        + guide.volatility_detail(lab)
        + guide.option_desk_detail(lab)
        + guide.institutional_detail(lab)
        + guide.mpt_detail(lab)
        + guide.news_detail(lab)
    )
    if lab.decision_code:
        source += guide.python_block(lab.decision_code, lab.path.name)
        explanation = lab.steps.splitlines()[0]
        worked = guide.trading_ticket(lab)
    else:
        if stem in guide.QUANT_READINGS:
            notes = guide.Reading("", *guide.QUANT_READINGS[stem])
        else:
            notes = guide.READINGS[stem]
        explanation = notes.explore
        worked = guide.worked_reading(lab, notes)
    previous, following = guide.lesson_neighbors(lab, course)
    back = (
        guide.link("../" + previous.url, "← Previous lab")
        if previous
        else guide.link("../index.html", "← Lesson index")
    )
    onward = (
        guide.link("../" + following.url, "Next lab →")
        if following
        else guide.link(
            "../student_edition/workbook.html#capstone", "Submit the capstone →"
        )
    )
    next_lab = (
        "<p>Optional extension: "
        + guide.link(
            "../docs/llm-news-trading.md", "LLM headline review to a paper-only ticket"
        )
        + ". The classroom example uses invented annotations; live scoring requires an API key.</p>"
        if lab.original_number == 223
        else ""
    )
    sections = [
        ("financial-meaning", "Financial meaning"),
        ("theory", "Theory"),
        ("terminology", "Terms and units"),
        ("walkthrough", "Trace the calculation"),
        ("visual", "Visualization"),
        ("result", "Check the result"),
        ("limits", "Limits of the result"),
        ("practice", "Try it yourself"),
    ]
    content = f"""<section id="financial-meaning"><h2>Financial meaning</h2>{meaning}</section>
{guide.theory_section(lab)}
<details id="terminology"><summary>Terms and units</summary><dl class="terminology">{terms}</dl></details>
<section id="walkthrough"><h2>Trace the calculation</h2><p>Use these rows from the {guide.link('../samples/' + stem + '.json', 'synthetic classroom input (JSON)')} to predict the first output.</p>
{guide.table(lab.sample.head(5), "First synthetic input rows")}
<p>{guide.annotated(explanation)}</p>{source}<p>{guide.link('../examples/' + lab.path.name, lab.path.name)}</p>
{live_example}</section>
{guide.visual_section(lab, guide.table)}
<section id="result"><h2>Check the result</h2><p>First {min(5, len(lab.result))} of {len(lab.result)} output rows.
Read <strong>{escape(field)}</strong> alongside its inputs.</p>{guide.table(lab.result.head(5), "Synthetic calculation results")}{worked}</section>
{guide.caution_section(lab)}{next_lab}
<section class="callout" id="practice"><h2>Try it yourself</h2><p>{guide.math_prose(prompt)}</p>
<details><summary>Review your interpretation</summary><p>{guide.math_prose(question)}</p></details></section>
<nav class="pager" aria-label="Lesson navigation">{back}{onward}</nav>"""
    return shell(lab.title, guide.lab_layout(lab, course, content, sections), "../")


def add(archive, name, data):
    entry = ZipInfo(name, date_time=(2025, 1, 1, 0, 0, 0))
    entry.external_attr = 0o100644 << 16
    if isinstance(data, str):
        data = data.encode("utf-8")
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return hashlib.sha256(data).hexdigest()


def build(destination=DEST):
    course = guide.load_course(practice=True)
    if {lab.path.stem for lab in course} != set(guide.CHECKS):
        raise ValueError(
            "student edition requires a reviewed lesson for each numbered example"
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        scratch = Path(temp.name)
    try:
        with ZipFile(scratch, "w") as archive:
            digests = {}

            def write(name, data):
                if name in digests or name == MANIFEST:
                    raise ValueError(
                        f"duplicate or reserved student payload name: {name}"
                    )
                digests[name] = add(archive, name, data)

            for name in FILES:
                write(name, (ROOT / name).read_bytes())
            write("index.html", start_page(course))
            write("capabilities.html", capability_page(course))
            for lab in course:
                write("examples/" + lab.path.name, lab.path.read_bytes())
                data = {
                    "lesson": lab.path.stem,
                    "provider": PROVIDER,
                    "scenario": SCENARIO,
                    "columns": list(lab.sample.columns),
                    "rows": json.loads(
                        lab.sample.to_json(orient="values", double_precision=15)
                    ),
                }
                write(
                    "samples/" + lab.path.stem + ".json",
                    json.dumps(data, allow_nan=False, indent=1) + "\n",
                )
                write(lab.url, lesson_page(lab, course))
            for essential in GUIDES:
                write(
                    essential.url,
                    render_guide(
                        essential, course, shell=shell, stylesheet="assets/guide.css"
                    ),
                )
            write(
                "START-HERE.txt",
                "Open index.html in your browser. Start the mastery workbook for setup and assignments.\n"
                "After step 5, open student_edition/trading_path.html for the seven-step paper-desk practicum.\n"
                "Open capabilities.html to explore the stage, track and lab graph.\n"
                "Open index.html#professional-cases to pick a standalone reporting, research or payoff audit.\n"
                "Open index.html#essential-guides for 22 cross-lab decision routes and adverse checks.\n"
                "All examples replay original synthetic data offline after installation. Dataset: classroom-v1.\n"
                "Source and design: examples/practice_data.py. No market-data subscription is included.\n",
            )
            add(archive, MANIFEST, json.dumps(digests, sort_keys=True, indent=2) + "\n")
        verify(scratch)
        scratch.replace(destination)
    finally:
        scratch.unlink(missing_ok=True)
    return destination


if __name__ == "__main__":
    print(build())
