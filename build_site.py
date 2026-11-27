"""Build the local field guide from executable lessons and their recorded inputs. No network."""
from __future__ import annotations


import inspect
import json
import re
import runpy
import sys
from dataclasses import dataclass
from html import escape
from numbers import Integral, Real
from pathlib import Path

import pandas as pd
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from financial_checks import CHECKS
from financial_meaning import FINANCIAL_MEANING
from lesson_visuals import visual_section
from quant_notes import QUANT_READINGS
from terminology import TERMINOLOGY
from walkthroughs import READINGS, Reading

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'examples'))

REF = 'https://ranaroussi.github.io/yfinance/reference/'
SOURCES = {
    1: ('yfinance documentation and data-use notice', 'https://ranaroussi.github.io/yfinance'),
    2: ('Ticker and Tickers API', REF + 'yfinance.ticker_tickers.html'),
    3: ('download API', REF + 'api/yfinance.download.html'),
    4: ('Sector and Industry API', REF + 'yfinance.sector_industry.html'),
    5: ('screen API', REF + 'api/yfinance.screen.html'),
    6: ('Versioned upstream changelog', 'https://github.com/ranaroussi/yfinance/blob/1.8.0/CHANGELOG.rst'),
    7: ('1.5.0 retraction and 1.5.1 release', 'https://github.com/ranaroussi/yfinance/releases/tag/1.5.1'),
    8: ('Markowitz (1952), Portfolio Selection', 'https://doi.org/10.2307/2975974'),
    9: ('Ledoit & Wolf (2004), A well-conditioned estimator for large-dimensional covariance matrices', 'https://doi.org/10.1016/S0047-259X(03)00096-4'),
    10: ('Moskowitz, Ooi & Pedersen (2012), Time series momentum', 'https://doi.org/10.1016/j.jfineco.2011.11.003'),
    11: ('Microsoft FY27 Q1 release and webcast (October 28, 2026)', 'https://www.microsoft.com/en-us/Investor/earnings/FY-2027-Q1/press-release-webcast'),
    12: ('scikit-learn: preprocessing, pipelines and data leakage', 'https://scikit-learn.org/stable/common_pitfalls.html'),
    13: ('Leo Breiman (2001), Random Forests, Machine Learning 45, 5–32', 'https://doi.org/10.1023/A:1010933404324'),
    14: ('Bruce Lehmann (1990), Fads, Martingales, and Market Efficiency', 'https://doi.org/10.2307/2937816'),
    15: ('Brock, Lakonishok & LeBaron (1992), Simple Technical Trading Rules and the Stochastic Properties of Stock Returns', 'https://doi.org/10.1111/j.1540-6261.1992.tb04681.x'),
}
# Code excerpts come from the examples; walkthroughs.py supplies commentary only.
META = [
    ('Ticker.history', 'OHLCV bars', 2), ('history(actions=True)', 'Dividend & return comparison', 2),
    ('yf.download', 'Aligned return panel', 3), ('history + resample', 'Weekly OHLCV', 2),
    ('get_valuation_measures', 'Current vs quarterly multiples', 2), ('yf.Sector', 'Regional constituents', 4),
    ('EquityQuery + screen', 'Filtered symbols', 5), ('get_history_metadata', 'Regular session hours', 2),
    ('get_earnings_estimate', 'GAAP vs normalized EPS', 2), ('Tickers.get_calendar', 'Watchlist event dates', 2),
    ('Ticker.option_chain', 'Call quotes & IV', 2), ('yf.download + to_csv', 'Dated watchlist CSV', 3),
]
TRACKS = {
    1: 'Price foundations', 5: 'Research tools', 9: 'Applied workflows',
    13: 'Financial statements', 19: 'Analyst expectations', 25: 'Funds and discovery',
    31: 'Markets, currencies and sessions', 37: 'Return and risk measurement',
    43: 'Option-chain research', 47: 'Data quality and capstone',
    51: 'Return distributions and path risk', 61: 'Risk estimation and inference',
    71: 'Portfolio construction and attribution', 81: 'Signals and factor research',
    91: 'Validation, execution and walk-forward research',
    101: 'Equity research desk: from thesis to paper trade',
    106: 'Financial machine learning with stock and bond prices',
    112: 'ML trading: return forecasts and entry rules',
    120: 'ML trading: probabilities, payoff and downside sizing',
    128: 'ML trading: regimes, refits and execution stress',
    136: 'Trading strategies: ten ways to test mean reversion',
    146: 'Trading strategies: trend, breakouts and regime switching',
}


def track_links():
    anchors = ' · '.join(link(f'#track-{n:02d}', f'{n:02d} {title}') for n, title in TRACKS.items())
    return f'<nav aria-label="Jump to a track"><b>Jump to a track:</b> {anchors}</nav>'


def link(href, title, css=''):
    return f'<a class="{escape(css)}" href="{escape(href)}">{escape(title)}</a>'


def ref(i):
    label, url = SOURCES[i]
    return link(url, f'[{i}] {label}')


def block(text):
    return f'<div class="terminal-block"><small>Terminal</small><pre tabindex="0"><code class="language-shell">{escape(text)}</code></pre></div>'


def python_block(text, filename):
    highlighted = highlight(text, PythonLexer(), HtmlFormatter(nowrap=True)).rstrip('\n')
    gutter = '\n'.join(str(n) for n in range(1, len(text.splitlines()) + 1))
    return f'''<div class="source-panel"><div class="source-label"><b>Python</b><span>{escape(filename)}</span></div>
<pre tabindex="0" aria-label="Python source, horizontally scrollable"><span class="line-numbers" aria-hidden="true">{gutter}</span><code class="language-python">{highlighted}</code></pre></div>'''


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
    exercise: str
    caution: str
    result: pd.DataFrame
    captured: str
    fetch_code: str
    explore_code: str
    sample: pd.DataFrame
    decision_code: str = ''
    model_terms: tuple = ()
    score_name: str = ''

    @property
    def url(self):
        return f'lessons/{self.path.stem}.html'

    @property
    def ledger_group(self):
        if not self.decision_code:
            return None
        return 'strategy' if 'Rule state' in self.result else 'ml'

    @property
    def track(self):
        return TRACKS[max(n for n in TRACKS if n <= self.number)]


def load_course():
    paths = sorted((ROOT / 'examples').glob('[0-9]*_*.py'), key=lambda p: int(p.stem.split('_')[0]))
    course = []
    for n, p in enumerate(paths, 1):
        if p.stem.split('_')[0] != f'{n:02d}':
            raise ValueError(f'Expected lesson {n:02d}, found {p.name}')
        m = runpy.run_path(str(p))
        api, output, source = META[n-1] if n <= len(META) else m['CAPABILITY']
        title, question, steps, exercise, caution = m['__doc__'].strip().split('\n\n')
        result, stamp, _ = m['lab'].evaluate(p, m['fetch'], m['explore'])
        saved = json.loads((ROOT / 'samples' / f'{p.stem}.json').read_text())
        sample = pd.DataFrame(saved['rows'], columns=saved['columns'])
        course.append(Lesson(p, n, api, output, source, title, question, steps, exercise, caution, result, stamp,
                             inspect.getsource(m['fetch']).rstrip(),
                             inspect.getsource(m['explore']).rstrip(), sample,
                             inspect.getsource(m['decide']).rstrip() if 'decide' in m else '',
                             tuple({**m.get('TERMS', {}), **dict(TERMINOLOGY[p.stem])}.items()), m.get('SCORE', '')))
    return course


def shell(title, body, local=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} · yfinance Field Guide</title>
<link rel="stylesheet" href="{local}assets/course.css"><link rel="stylesheet" href="{local}assets/lab.css"></head><body><a class="skip" href="#main">Skip to content</a>
<header><nav aria-label="Global"><a class="brand" href="{local}index.html"><b>yf</b> Field Guide</a>
<div>{link(local+'index.html#course','Lessons')} {link(local+'capabilities.html','Capability map')}</div></nav></header>
<main id="main">{body}</main><footer><span>Field Guide / Python / yfinance 1.8.0</span><span>Personal research · Saved outputs are not live quotes. {ref(1)}</span></footer></body></html>'''


def table(rows, label):
    cells = rows.to_html(index=False, border=0, classes='data', na_rep='—', escape=True,
                         float_format=lambda x: f'{x:,.3f}')
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{escape(label)}">{cells}</div>'


def annotated(text):
    """Style backticked Python names without accepting HTML in teaching notes."""
    return ''.join(f'<code>{escape(part)}</code>' if i % 2 else escape(part)
                   for i, part in enumerate(text.split('`')))


def display_value(value):
    if pd.isna(value):
        return '—'
    if isinstance(value, Integral) and not isinstance(value, bool):
        return f'{value:,}'
    if isinstance(value, Real) and not isinstance(value, bool):
        return f'{value:,.3f}'
    return str(value)


def worked_reading(lab, notes):
    # A fresh capture may have fewer rows. Always choose one the reader can see.
    number = min(notes.row, len(lab.result))
    row = lab.result.iloc[number - 1].to_dict()
    text = re.sub(r'\{([^{}]+)\}', lambda m: display_value(row[m.group(1)]), notes.result)
    return f'<h3>Follow one result row</h3><p><b>Row {number}.</b> {escape(text)}</p>'


def financial_review(course):
    """Refresh the instructor's evidence from the same replay used in each lesson."""
    sections = ['# Financial review of the yfinance labs',
                'For each lesson, inspect the named output, then try the countercheck before drawing a conclusion. The evidence below is the **first output row** from each saved replay, not a selected success. A dash means unknown, not zero. The capture time records retrieval, not when a fact first became public.',
                '**What changed:** Weekly session counts now survive a missing close; suspect option IVs remain visible but are excluded from comparisons; path and volatility estimates require enough observations; simulated accounts distinguish making money from merely losing less than a benchmark. See the [enhancement plan](plans/financial-lab-enhancements.md) for regression cases and research still needed.',
                '**Limits of the review:** Recomputing these outputs checks the examples, not the vendor. Revised adjusted prices, current analyst snapshots and bar-based simulated fills are not independent evidence of a tradable edge.']
    for lab in course:
        if lab.number in TRACKS:
            sections.append(f'## {lab.track}')
        field, check = CHECKS[lab.path.stem]
        value = display_value(lab.result[field].iloc[0])
        sections.extend([f'### {lab.number:02d}. {lab.title}', lab.question,
                         f'**Saved evidence:** `{field}` = **{value}** (row 1 of {len(lab.result):,}; captured {lab.captured}). [Lesson](../{lab.url}) · [Calculation](../examples/{lab.path.name})',
                         f'**Financial cross-check:** {check}', f'**Limit:** {lab.caution}'])
    return '\n\n'.join(sections) + '\n'


def desk_memo(course):
    """Assemble one analyst note from the same replays as its linked exhibits."""
    valuation, scenarios, funding, events, ticket = course[100:105]
    msft = valuation.result.set_index('Ticker').loc['MSFT']
    base = scenarios.result.set_index('Case').loc['Base']
    latest = funding.result.sort_values('Fiscal end').iloc[-1]
    paired = events.result.dropna(subset=['EPS surprise %', 'Relative gap pp'])
    beats = paired[paired['EPS surprise %'] > 0]
    under = int((beats['Relative gap pp'] < 0).sum())
    exits = ticket.result.set_index('Exit case')

    def exhibit(item):
        return link('../' + item.url, f'Lab {item.number}')

    def value(row, key):
        return escape(display_value(row[key]))

    return f'''<section id="desk-memo"><p class="kicker">RESEARCH DESK / WORKED NOTE</p><h2>MSFT: what would justify paying more?</h2>
<p><b>Thesis to test.</b> A higher multiple is easier to defend if earnings grow without consuming the cash needed for shareholder payouts. Relative cheapness alone is not the thesis.</p>
<p><b>Valuation evidence.</b> Using the {value(msft, 'Session')} close and the captured consensus, Microsoft trades at {value(msft, 'Forward P/E')}× next-fiscal-year EPS versus {value(msft, 'Other two P/E')}× for the other two firms ({exhibit(valuation)}). At an <em>assumed</em> {value(base, 'Assumed P/E')}×, the break-even EPS is ${value(base, 'Break-even EPS USD')} ({exhibit(scenarios)}). If estimates fall below that hurdle, this multiple no longer supports that case’s reference close.</p>
<p><b>Cash check.</b> In the year ended {value(latest, 'Fiscal end')}, free cash flow less dividends and gross buybacks was ${value(latest, 'Cash left USD bn')}bn ({exhibit(funding)}). At the next release, check whether operating cash keeps pace with capital spending. If not, revisit the valuation assumption before raising the target.</p>
<p><b>Counterargument.</b> Of {len(beats)} reported EPS beats with paired gaps in this capture, {under} opened weaker than QQQ on a relative basis ({exhibit(events)}). This count is not a trade probability. Guidance, margins and the price paid before the release can matter more than the beat.</p>
<p><b>Paper decision.</b> A fundamental case does not trigger an entry. With the {value(exits.loc['At stop'], 'Last bar')} setup, the modeled stop produces ${value(exits.loc['At stop'], 'Net P/L USD')} net; the gap stress produces ${value(exits.loc['Gap through stop'], 'Net P/L USD')}. If that stress is unacceptable, cut the size or pass. No fill or return is claimed.</p>
<small>Original educational analysis from separately dated Yahoo snapshots, not a Seeking Alpha rating or a live trade call. Follow each exhibit for its input and capture time.</small></section>'''


def trading_summary(lab):
    from trade_replay import START_USD

    r = lab.result
    peak = r['Equity USD'].cummax().clip(lower=START_USD)
    ending, benchmark = r['Equity USD'].iloc[-1], r['Benchmark USD'].iloc[-1]
    filled = r.Shares.gt(0)
    return {'Lab': lab.number, 'Lesson': lab.title, 'Ticker': r.Ticker.iloc[0], 'From': r['Trade date'].iloc[0],
            'Through': r['Trade date'].iloc[-1], 'Sessions': len(r), 'Filled round trips': int(filled.sum()),
            'Sessions invested %': 100 * filled.mean(),
            'Starting USD': START_USD, 'Gross USD': r['Gross USD'].sum(), 'Costs USD': r['Costs USD'].sum(),
            'Net USD': r['Net USD'].sum(), 'Ending USD': ending, 'Net return %': 100 * (ending / START_USD - 1),
            'Worst drawdown %': 100 * (r['Equity USD'] / peak - 1).min(),
            'Benchmark ending USD': benchmark, 'Excess vs daily entry pp': 100 * (ending - benchmark) / START_USD,
            'Captured UTC': lab.captured}


def trading_ticket(lab):
    r = lab.result
    filled = r[r.Shares > 0]
    s = trading_summary(lab)
    summary = (f'<h3>2025 execution audit · simulated USD</h3><p>Starting with ${s["Starting USD"]:,.2f}, '
               f'{s["Filled round trips"]} filled round trips over {s["Sessions"]} sessions produced '
               f'${s["Gross USD"]:,.2f} gross, ${s["Costs USD"]:,.2f} costs, and ${s["Net USD"]:,.2f} net. '
               f'Ending equity: ${s["Ending USD"]:,.2f}; same-ticker every-session benchmark: ${s["Benchmark ending USD"]:,.2f}. '
               'The benchmark uses the same opening limit and costs; it is not overnight buy-and-hold.</p>')
    summary += (f'<p><b>Did the account make money, or just lose less?</b> Its net return was '
                f'{s["Net return %"]:+.2f}% versus 0% for idle cash. Its return minus the daily-entry '
                f'benchmark return was {s["Excess vs daily entry pp"]:+.2f} percentage points. '
                f'It held shares on {s["Sessions invested %"]:.1f}% of sessions. That counts fills, '
                'not winning trades or the fraction of the account invested.</p>')
    if 'Stress equity USD' in r:
        summary += f'<p>With the same allocations but 15 bp per side, ending equity is ${r["Stress equity USD"].iloc[-1]:,.2f}.</p>'
    if filled.empty:
        return summary + '<h3>Follow one result row</h3><p>No order filled in this replay. Compare Requested and Shares to distinguish staying in cash from a missed opening limit.</p>'
    t = filled.iloc[0]
    if lab.number == 136:
        summary += (f'<p>Check the first entry yourself: (adjusted close {t["Adjusted close"]:.3f} − prior mean {t["Prior mean"]:.3f}) '
                    f'/ prior standard deviation {t["Prior SD"]:.3f} = {t["Price z"]:.3f}. It met the −1.5 cutoff. '
                    'That decides whether to submit an order, not whether the trade will be profitable.</p>')
    return summary + (f'<h3>Follow one result row · first filled ticket</h3><p>After the {escape(t["Signal date"])} close, '
                      f'{escape(lab.score_name)} was {t[lab.score_name]:.3f}. The signal allocated {100*t.Allocation:.1f}% and requested '
                      f'{int(t.Requested)} shares of {escape(t.Ticker)} with a ${t["Limit USD"]:.2f} opening limit. '
                      f'On {escape(t["Trade date"])} the reported open was ${t["Open USD"]:.2f} and the close was ${t["Close USD"]:.2f}. '
                      f'Modeled P/L = {int(t.Shares)} × (close − open) − ${t["Costs USD"]:.2f} in costs = <b>${t["Net USD"]:.2f}</b>. '
                      'This is the first fill in date order, not the best trade.</p>')


def lesson_page(lab, course):
    why, interpretation = FINANCIAL_MEANING[lab.path.stem]
    download_detail = accounting_detail = worked_solution = ''
    if lab.path.stem in QUANT_READINGS:
        import quant_input

        dates = lab.sample['Date']
        symbols = ', '.join(lab.sample.columns.drop('Date'))
        fetch_note = (f'`q.adjusted()` selects adjusted closes for {symbols}. This replay contains '
                      f'{len(dates)} observed dates from {dates.min()} through {dates.max()}. '
                      'Keep the observation dates distinct from the UTC time at which the prices were collected. '
                      'The analysis rejects incomplete or nonpositive prices instead of bridging gaps.')
        notes = Reading(fetch_note, *QUANT_READINGS[lab.path.stem])
        download_detail = (f'<details><summary>Inside the shared yfinance download</summary>'
                           f'{python_block(inspect.getsource(quant_input.adjusted).rstrip(), "quant_input.py")}</details>')
        if 'q.account(' in lab.explore_code:
            accounting_detail = (f'<details><summary>Trace the holdings, turnover and fee calculation</summary>'
                                 f'{python_block(inspect.getsource(quant_input.account).rstrip(), "quant_input.py")}</details>')
    elif lab.decision_code:
        import trade_replay as tr

        notes = Reading('The saved input contains Yahoo daily OHLC, adjusted close and volume. Ticket prices use the ordinary, split-normalized USD open and close; adjusted prices used by a signal are not executable prices. The capture timestamp is not the trade date.',
                        lab.steps.splitlines()[0], '')
        timing = python_block(inspect.getsource(tr.signals), 'trade_replay.py')
        decision_heading = 'Fit the model and decide the allocation'
        preprocess = tr.panel
        if lab.ledger_group == 'strategy':
            import strategy_replay as sr

            preprocess = tr.checked_bars
            timing = python_block(inspect.getsource(sr.signal) + inspect.getsource(sr.replay), 'strategy_replay.py')
            decision_heading = 'Apply the fixed entry rule; no model is fitted'
        download_detail = f'<details><summary>Trace the download and feature dates</summary>{python_block(inspect.getsource(tr.bars) + inspect.getsource(preprocess), "trade_replay.py")}</details>'
        accounting_detail = (f'<h3>3. {decision_heading}</h3>' + python_block(lab.decision_code, lab.path.name)
                             + '<p>After the signal close, set a limit 2% above that close and round it down to a cent. Size whole shares against the limit plus entry costs using only available cash. If the next reported open exceeds the limit, the opening order expires. Otherwise model a full fill at the open and an exit at that day’s close. Charge 5 basis points (0.05%) on each notional. Daily bars do not establish auction fills, spreads, depth or market impact; idle cash earns nothing and taxes are excluded.</p>'
                             + '<details><summary>Trace the timing and cash ledger</summary>' + timing + python_block(inspect.getsource(tr.account), 'trade_replay.py') + '</details>')
    else:
        notes = READINGS[lab.path.stem]
    if lab.number in (101, 102):
        from equity_input import snapshot

        download_detail = (f'<details><summary>How the close and EPS snapshot are matched</summary>'
                           f'{python_block(inspect.getsource(snapshot).rstrip(), "equity_input.py")}</details>')
    steps = ''.join(f'<li>{escape(s)}</li>' for s in lab.steps.splitlines())
    terms = ''.join(f'<dt>{escape(term)}</dt><dd>{annotated(meaning)}</dd>'
                    for term, meaning in lab.model_terms)
    script = lab.path.read_text().split('"""', 2)[-1].strip()
    name = lab.path.name
    cmd = f'uv run python examples/{name}'
    run_commands = f'{cmd}\n{cmd} --live'
    if lab.number == 12:
        run_commands += f'\n{cmd} --csv output/watchlist.csv'
    elif lab.number == 50:
        run_commands += f'\n{cmd} --csv output/research_scorecard.csv'
    elif lab.number == 100:
        run_commands += f'\n{cmd} --csv output/walkforward_audit.csv'
    elif lab.number == 105:
        run_commands += f'\n{cmd} --csv output/paper_trade_ticket.csv'
    elif lab.number == 111:
        run_commands += f'\n{cmd} --csv output/ml_probability_audit.csv'
    elif lab.decision_code:
        run_commands += f'\n{cmd} --csv output/{lab.path.stem}.csv'
    shared = ' · ' + link('../examples/chain_input.py', 'Option-chain helper ↗') if lab.number in (11, 43, 44, 45, 46) else ''
    if lab.path.stem in QUANT_READINGS:
        shared = ' · ' + link('../examples/quant_input.py', 'Price validation and portfolio accounting ↗')
    elif lab.number in (101, 102):
        shared = ' · ' + link('../examples/equity_input.py', 'USD valuation input helper ↗')
    elif lab.decision_code:
        shared = (' · ' + link('../examples/trade_replay.py', 'Trading and cash-account assumptions ↗')
                  + ' · ' + link(f'../assets/{lab.ledger_group}_ledgers/{lab.path.stem}.csv', 'Open the full dated ledger (CSV)'))
        if lab.ledger_group == 'strategy':
            shared += ' · ' + link('../examples/strategy_replay.py', 'Rule timing and missing indicators ↗')
    paper = {76: 9, 78: 8, 84: 10, 99: 10}.get(lab.number)
    background = (f'<p>Method background: {ref(paper)}. The paper motivates the concept, not the exact ETF rule or settings shown here.</p>' if paper else '')
    if lab.ledger_group == 'strategy':
        background = f'<p>Research context: {ref(14) if lab.number < 146 else ref(15)}. These historical studies motivate reversal or trend hypotheses; they do not validate this SPY rule, horizon, threshold or cost assumption.</p>'
    if lab.number == 150:
        branch = lab.result.assign(Fills=lab.result.Shares.gt(0)).groupby('Branch')[['Fills', 'Gross USD', 'Costs USD', 'Net USD']].sum().reset_index()
        worked_solution = '<details><summary>Check the branch attribution</summary>' + table(branch, 'Capstone net P/L by branch, USD') + '</details>'
        comparisons = pd.DataFrame(trading_summary(item) for item in course if item.ledger_group == 'strategy')
        cols = ['Lab', 'Lesson', 'Filled round trips', 'Sessions invested %', 'Gross USD', 'Costs USD', 'Net USD', 'Net return %', 'Excess vs daily entry pp', 'Worst drawdown %']
        background += ('<section id="strategy-comparison"><h2>Compare all 15 rules on the same SPY sessions</h2>'
                       '<p>Each account starts at $10,000. Drawdown measures the worst percentage decline from its previous closing equity peak (including starting cash). More time in cash can beat a losing benchmark without making a profit. Do not pick a rule on this year and call the same year independent evidence.</p>'
                       + table(comparisons[cols], 'Strategy comparison, in lesson order') + link('../assets/strategy_trading_summary.csv', 'Export the comparison (CSV)') + '</section>')
    if lab.number == 104:
        background = f'<p>Check the reporting basis: {ref(11)} reports both GAAP and adjusted diluted EPS. Match the basis before calling a surprise a beat.</p>'
    if 106 <= lab.number <= 111:
        import ml_input

        shared += ' · ' + link('../examples/ml_input.py', 'Features, outcomes and chronological splits ↗')
        helpers = [ml_input.dataset, ml_input.split]
        if lab.number in (108, 111):
            helpers.append(ml_input.up_probability)
        helper_source = '\n\n'.join(inspect.getsource(fn).rstrip() for fn in helpers)
        accounting_detail = ('<details><summary>Trace the features, labels and model timing</summary>'
                             '<p>Stand at the close of the feature date. You can measure the inputs now; the next SPY return is not yet known. Follow <code>Outcome date</code> to see when it becomes a usable training label.</p>'
                             f'{python_block(helper_source, "ml_input.py")}</details>')
        background = f'<p>Method guide: {ref(12)}. The examples use chronological data splits, not random folds.</p>'
        if lab.number == 109:
            background += f'<p>{ref(13)} introduces the estimator, not a claim that it forecasts SPY moves.</p>'
        if lab.number == 111:
            folds = lab.result
            n = folds['Test N']
            model_loss = (n * folds['Model Brier']).sum() / n.sum()
            base_loss = (n * folds['Baseline Brier']).sum() / n.sum()
            worked_solution = (f'<details><summary>Check your pooled Brier calculation</summary>'
                               f'<p>Multiply each unrounded fold loss by its test count, sum, then divide by {n.sum()} predictions. '
                               f'The pooled model loss is {model_loss:.5f} versus {base_loss:.5f} for the baseline. '
                               f'Only now calculate skill: 100 × (1 − model loss / baseline loss) = {100 * (1 - model_loss / base_loss):.3f}%. '
                               'A short final fold should not have the same influence as a full one.</p></details>')
    previous = link('../'+course[lab.number-2].url, '← '+course[lab.number-2].title) if lab.number > 1 else link('../index.html', '← Start here')
    nxt = link('../'+course[lab.number].url, 'Next: '+course[lab.number].title+' →') if lab.number < len(course) else link('../capabilities.html', 'Explore the capability map →')
    body = f'''<p class="kicker">LAB {lab.number:02d} / {len(course)} &nbsp; · &nbsp; {escape(lab.track)}</p>
<h1>{escape(lab.title)}</h1><p class="lede">{escape(lab.question)}</p>
<div class="tags"><code>{escape(lab.api)}</code><span>{escape(lab.output)}</span></div>
<nav aria-label="On this page">{link('#financial-meaning','Financial meaning')} · {link('#terminology','New terminology')} · {link('#visual','Visualization')} · {link('#walkthrough','Code walkthrough')} · {link('#result','Read the result')} · {link('#practice','Try it yourself')}{' · ' + link('#desk-memo','Worked research note') if lab.number == 105 else ''}</nav>
<section id="financial-meaning" aria-labelledby="financial-meaning-title"><h2 id="financial-meaning-title">Financial meaning</h2>
<p>{escape(why)}</p><p><strong>How to read this example.</strong> {escape(interpretation)}</p>
<p><strong>Financial cross-check.</strong> {escape(CHECKS[lab.path.stem][1])}</p></section>
<div class="spread"><section><h2>What you’ll do</h2><ol class="steps">{steps}</ol></section>
<aside><p class="kicker">RUN THE LAB</p><p>From the project directory, run the first command for the saved sample. Only the second contacts Yahoo.</p>{block(run_commands)}
{link('../examples/'+name, 'Open Python file ↗')} · {link('../samples/'+lab.path.stem+'.json','Inspect saved input ↗')}{shared}</aside></div>
<section id="terminology" aria-labelledby="terminology-title"><p class="kicker">VOCABULARY / THIS EXAMPLE</p><h2 id="terminology-title">New terminology</h2>
<p>Read these terms before the chart and calculation. Each explanation uses this lab’s conventions.</p><dl class="terminology">{terms}</dl></section>
{visual_section(lab, table)}
<section id="walkthrough"><p class="kicker">FROM INPUT TO ANSWER</p><h2>Code walkthrough</h2>
<h3>1. Where the input comes from: <code>fetch()</code></h3>
<p>{annotated(notes.fetch)}</p>{python_block(lab.fetch_code, name)}{download_detail}
<details><summary>Preview the input to <code>explore()</code> · {len(lab.sample)} rows × {len(lab.sample.columns)} columns</summary>
<p>These are the first {min(3, len(lab.sample))} saved input rows, after the live response was prepared by <code>fetch()</code> and before the calculation.</p>
{table(lab.sample.head(3), 'Saved input preview, horizontally scrollable')}</details>
<h3>2. How <code>explore()</code> turns that input into a result</h3>
<p>{annotated(notes.explore)}</p>{python_block(lab.explore_code, name)}{accounting_detail}</section>
<section id="result"><p class="kicker">OUTPUT / SAVED YAHOO SAMPLE</p><h2>Read the result</h2>
<p>Collected <time>{escape(lab.captured)}</time>. First {min(6,len(lab.result))} of {len(lab.result)} result rows. Calculations use unrounded values. A dash means missing, not zero. Scroll wide tables horizontally.</p>
{table(lab.result.head(6), 'Sample output, horizontally scrollable')}{trading_ticket(lab) if lab.decision_code else worked_reading(lab, notes)}</section>
{desk_memo(course) if lab.number == 105 else ''}
<details><summary>Read the working Python source</summary>{python_block(script, name)}</details>
<div class="spread"><section class="callout" id="practice"><h2>Try it yourself</h2><p>{escape(lab.exercise)}</p>{worked_solution}<small>Edit {'decide()' if lab.decision_code else 'explore()'} to practice on the sample; changes to fetch() need --live.</small></section>
<section class="caution"><h2>One thing to watch</h2><p>{escape(lab.caution)}</p></section></div>
<p>Reference: {ref(lab.source)} · {ref(6)}</p>{background}<nav class="pager" aria-label="Lesson navigation">{previous}{nxt}</nav>'''
    return shell(lab.title, body, '../')


def home(course):
    demo = course[1]
    amounts = demo.result[demo.result['Dividends'] > 0]
    if amounts.empty:
        exhibit = 'No cash dividend in this saved window. Compare the two return columns in lesson 02.'
    else:
        row = amounts.iloc[0]
        exhibit = f'''<small>SPY · {escape(row['Date'])} · saved sample</small><dl>
<dt>Cash dividend per share</dt><dd>${row['Dividends']:.3f}</dd><dt>Ordinary close change</dt><dd>{row['Close change %']:+.3f}%</dd>
<dt>Adjusted close change</dt><dd>{row['Adj Close change %']:+.3f}%</dd></dl>'''
    decks = ''
    for i, (start, track) in enumerate(TRACKS.items(), 1):
        cards = ''.join(f'''<a class="card" href="{lab.url}"><span class="kicker">LAB {lab.number:02d}</span><h3>{escape(lab.title)}</h3>
<p>{escape(lab.question)}</p><code>{escape(lab.api)}</code></a>''' for lab in course if lab.track == track)
        decks += f'<section id="track-{start:02d}"><h2><small>{i:02d} / </small>{track}</h2><div class="cards">{cards}</div></section>'
    body = f'''<div class="hero"><div><p class="kicker">PYTHON FIELD GUIDE &nbsp; / &nbsp; EDITION 1.8.0</p>
<h1>Learn yfinance,<br>one question at a time.</h1><p class="lede">Start with five daily bars. Build up to an ETF allocation audit, a company research note, or {link(course[105].url,'a machine learning forecast you can test against a baseline')}.</p>
<div class="actions">{link(course[0].url,'Start lesson 01 →','button')} {link(course[50].url,'Start quant labs at 51 →')} {link('#track-101','Open the equity research desk →')} {link('#track-106','Browse the 30 ML labs →')} {link('capabilities.html','Find a capability →')}</div></div>
<aside class="exhibit"><p class="kicker">FIELD NOTE / ONE DAY, TWO RETURNS</p>{exhibit}{link(demo.url,'Why are these different? →')}</aside></div>
<section class="setup" id="setup"><h2>Start here</h2><p>Read these pages directly from disk. To run the examples, use Python 3.11–3.14 and uv. Installation needs internet; the saved lessons do not.</p>
{block('cd ~/Project/yfinance_tutorial'+chr(10)+'uv sync --locked'+chr(10)+'uv run python examples/01_first_bars.py')}
<p>No uv? In this folder: <code>python3 -m venv .venv</code>, then <code>.venv/bin/python -m pip install 'yfinance==1.8.0' 'pandas&gt;=2.2,&lt;4' 'scikit-learn&gt;=1.5,&lt;2'</code>. Replace <code>uv run python</code> with <code>.venv/bin/python</code> when running labs.</p></section>
<div id="course"><p class="kicker">CURRICULUM / {len(course)} LABS</p><h2 class="large">The learning path</h2>
<p>In each lab, trace the Python that prepares the input, preview the saved data, then follow one result row through the calculation. For the 24 ML trading replays, {link('assets/ml_trading_summary.csv','compare costs, fills and benchmark balances (CSV)')}. For the 15 fixed-rule strategies, {link('#track-136','start with mean reversion')} or {link('lessons/150_regime_switch.html#strategy-comparison','compare all 15 results')}. Each is a separate simulated account, not a portfolio of strategies.</p>{track_links()}</div>{decks}'''
    return shell('Start here', body)


def capabilities(course):
    cols = ''.join(f'<tr id="track-{lab.number:02d}"><th scope="row">{link(lab.url, f"{lab.number:02d} · {lab.title}")}</th><td><code>{escape(lab.api)}</code></td><td>{escape(lab.output)}</td></tr>' for lab in course)
    releases = [ ('1.4.x', 6, 'Region-scoped sector and industry views.'), ('1.5.x', 5, 'Valuation retrieval switched to the time-series API. 1.5.0 was retracted; study 1.5.1.'), ('1.6.x', 7, 'Dividend fields for equity screener queries.'), ('1.7.x', 8, 'Lazy access to tradingPeriods.'), ('1.8.x', 9, 'Choose GAAP or normalized EPS; fetch multi-ticker calendars (lab 10) with bounded concurrency.') ]
    history = ''.join(f'<li><b>{v}</b> {escape(s)} {link(course[n-1].url,f"Open lab {n:02d} →")}</li>' for v,n,s in releases)
    body = f'''<p class="kicker">REFERENCE / CAPABILITY MAP</p><h1>What can I build?</h1><p class="lede">Match a task to its Python entry point and the actual output it produces.</p>
<p>Every lab supports <b>saved sample</b> (default, no Yahoo request), <b>--live</b> (fresh request) and <b>--csv PATH</b> (export with capture time).</p>{track_links()}
<div class="scroll" role="region" aria-label="Capabilities table, scroll horizontally" tabindex="0"><table><thead><tr><th>Task & lesson</th><th>Python entry point</th><th>Output</th></tr></thead><tbody>{cols}</tbody></table></div>
<section><p class="kicker">VERSION LENS</p><h2>Five release families in practice</h2><p>These are changes introduced in each family, all demonstrated on the pinned 1.8.0 environment. {ref(6)} · {ref(7)}</p><ul class="versions">{history}</ul></section>
<section class="caution"><h2>If a live request fails</h2><p>Read the error before retrying. With empty data, check the symbol, exchange suffix, date window and available fields. With a rate limit, stop and try a smaller request later. Remove --live to keep learning from the saved sample; the program never substitutes it silently.</p></section>
<h2>Sources & further reading</h2><ul>{''.join('<li>'+ref(i)+'</li>' for i in SOURCES)}</ul>'''
    return shell('Capability map', body)


if __name__ == '__main__':
    course = load_course()
    (ROOT/'lessons').mkdir(exist_ok=True)
    summaries = {'ml': [], 'strategy': []}
    for item in course:
        (ROOT/item.url).write_text(lesson_page(item, course))
        if item.decision_code:
            ledgers = ROOT/'assets'/f'{item.ledger_group}_ledgers'
            ledgers.mkdir(parents=True, exist_ok=True)
            item.result.assign(**{'Captured UTC': item.captured}).to_csv(ledgers/f'{item.path.stem}.csv', index=False)
            summaries[item.ledger_group].append(trading_summary(item))
    for group, rows in summaries.items():
        pd.DataFrame(rows).to_csv(ROOT/'assets'/f'{group}_trading_summary.csv', index=False)
    (ROOT/'capabilities.html').write_text(capabilities(course))
    (ROOT/'index.html').write_text(home(course))
    (ROOT/'docs').mkdir(exist_ok=True)
    (ROOT/'docs/financial-lab-review.md').write_text(financial_review(course))
    print(f'Built {len(course) + 2} static pages from saved samples: {ROOT / "index.html"}')
