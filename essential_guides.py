"""Cross-lab decision guides: new learning routes, not invented market captures."""

from dataclasses import dataclass
from html import escape

from financial_checks import CHECKS
from lab_openings import OPENINGS


@dataclass(frozen=True)
class Guide:
    slug: str
    title: str
    question: str
    labs: tuple[int, ...]
    evidence: str
    exercise: str
    countercheck: str
    limit: str

    @property
    def url(self):
        return f"guides/{self.slug}.html"


GUIDES = (
    Guide(
        "price-basis",
        "Choose a price basis before claiming an investable return",
        "Can an adjusted shareholder return be mistaken for the price an opening buyer actually paid?",
        (2, 5, 125),
        "Compare Close, adjusted Close, cash distributions and split markers before choosing the overnight or daytime return label.",
        "Replay the dividend and split labs, then the tradeable-label lab. Record the signal close, next open and next close in separate columns.",
        "On an ex-dividend date, try adding the dividend to an already adjusted return; identify exactly where the cash was double-counted.",
        "A later-retrieved adjusted history is not a timestamped record of the share units or data available to a past trader.",
    ),
    Guide(
        "coverage-calendar",
        "Audit provider coverage against an independent session schedule",
        "Does a successful multi-ticker download prove that every required market session is present?",
        (3, 9, 15, 18),
        "List the expected exchange sessions and returned dates separately; count paired returns only on adjacent observed prices.",
        "Run the batch-return and bar-audit labs, then the coverage-gated scorecard on saved observations; explain every missing ticker or session.",
        "Delete one interior close in a copied input and compare the two affected adjacent return rows with the unaffected symbol.",
        "Weekdays are not an exchange calendar; a provider response alone cannot distinguish a holiday from a missing open session.",
    ),
    Guide(
        "intraday-decision",
        "Check intraday bar completion before using volume in a decision",
        "What changes when a volume spike is known only after the intended decision time?",
        (8, 13, 16),
        "Distinguish a close-to-open leg from an intraday execution and record the last completed price and volume bucket.",
        "Run the intraday price proxy and lagged-volume examples; mark the minute when each observation could have entered the signal.",
        "Remove one interior intraday bar: a zero-volume bar and a missing bar must not have the same availability diagnosis.",
        "Sample bar timestamps and observed sessions do not certify the venue calendar or the final state of a delayed bar.",
    ),
    Guide(
        "currency-cutoff",
        "Align Korean equity and foreign exchange marks by the desk cutoff",
        "Is the apparent dollar gain knowable when the currency quote arrives after the Korean closing mark?",
        (11, 12, 79),
        "Keep the instrument, quote currency, exchange-local close, conversion rate and US comparison cutoff in different fields.",
        "Replay the Korean listing, currency translation and Seoul cutoff examples before labeling a cross-market gain or risk change.",
        "In a paper timing ledger, move only the FX quote after the declared cutoff; the converted mark then becomes unavailable, not zero.",
        "A same-date join is not a synchronized tradable cross-market quote and a current conversion is not a historical fill.",
    ),
    Guide(
        "holdings-lookthrough",
        "Bound what incomplete fund holdings reveal about exposure",
        "Can a disclosed top-holdings list prove the full fund has no exposure outside those names?",
        (36, 37, 40),
        "Compare disclosed NAV weights, their known sum and overlapping names without rescaling partial holdings to full ownership.",
        "Run the asset-mix, concentration and overlap labs; reconcile the known lower bound with the unreported remainder.",
        "Remove one reported holding from a copied table and show that the overlap bound weakens, not that true overlap vanished.",
        "Constituents and weights are disclosure snapshots with distinct dates; neither a current list nor its omissions prove past membership.",
    ),
    Guide(
        "estimates-vintage",
        "Separate earnings basis and analyst vintage from event time",
        "Was a purported earnings surprise measurable using an estimate that the desk had before the release?",
        (22, 31, 33, 44),
        "Compare GAAP and normalized EPS on the same fiscal period, then distinguish estimate capture from release and opening-gap times.",
        "Run the EPS basis, trend, surprise and event-gap lessons; write down which timestamp each observation actually establishes.",
        "Push an estimate retrieval after the release in your research memo; do not backfill it into the before-release consensus.",
        "A current provider estimate snapshot is not an archived point-in-time analyst consensus or evidence of an earnings-trading edge.",
    ),
    Guide(
        "earnings-cash",
        "Reconcile fiscal earnings growth with the cash actually generated",
        "Does higher revenue or reported profit imply that cash available for distributions improved?",
        (24, 27, 29, 43),
        "Match fiscal ends and units before comparing signed capital spending, operating cash flow and shareholder payouts.",
        "Replay revenue growth, free cash flow, cash conversion and payout funding; write a bridge on matched fiscal years.",
        "Change one capex sign in a copied input and explain why the cash-flow bridge cannot silently treat an outflow as revenue.",
        "Statements may be restated after publication; a later retrieval does not establish the figures available on each fiscal close.",
    ),
    Guide(
        "valuation-paper-ticket",
        "Turn a valuation thesis into a bounded paper decision",
        "Which separately stated earnings, multiple and gap assumptions would invalidate a proposed entry?",
        (41, 42, 44, 45),
        "Keep the peer valuation basis, scenario P/E, release-time benchmark gap and cash-limited order size independently auditable.",
        "Replay the peer, scenario, event and paper-ticket lessons; record the negative case before inspecting the proposed order.",
        "Widen the next opening gap while leaving the projected earnings unchanged; the idea can survive while the planned fill cannot.",
        "A conditional paper ticket is not a broker fill or an independently validated forecast of the share price.",
    ),
    Guide(
        "return-risk-baseline",
        "Compare gains with volatility, path drawdown and tail loss",
        "Can a positive average return coexist with an unacceptable underwater period or single severe loss?",
        (46, 47, 51, 55),
        "Use matched adjusted-close intervals for compounding and uncertainty, then keep path order and tail severity visible.",
        "Replay volatility, drawdown, log compounding and tail-loss labs on their saved data; identify which metric ignores ordering.",
        "Construct two paper return sequences with the same observations in different orders; compare volatility with peak-to-trough loss.",
        "A short historical path cannot quantify an unseen crash probability, and descriptive losses are not a forecast.",
    ),
    Guide(
        "variance-forecast",
        "Validate a frozen risk forecast before interpreting exceptions",
        "Does a smaller fitted volatility predict future risk more accurately than a simpler baseline?",
        (61, 62, 71, 74, 75),
        "Separate the forecast date and realization date; inspect variance error, threshold breaches and exception clustering.",
        "Replay the lagged variance and risk-score lessons before comparing paired VaR and expected shortfall on the same later dates.",
        "Construct two hypothetical exception sequences with the same total breach count but different clustering of adjacent breaches.",
        "Shared overlapping test intervals and a short sample do not make a small score difference statistically conclusive.",
    ),
    Guide(
        "tail-attribution",
        "Trace a portfolio tail estimate back to holdings and breaches",
        "Which sleeve drives the same bad portfolio dates that a risk forecast is supposed to cover?",
        (55, 72, 73, 75),
        "Keep the dated portfolio loss, component contribution, forecast origin and jointly scored tail threshold together.",
        "Replay historical tail losses, expected-shortfall attribution and filtered forecasts, then score on common outcome sessions.",
        "Move one holding loss to a different date: the standalone tail may be unchanged while the portfolio contribution changes.",
        "A conditional tail average and a backtest score are model diagnostics, not a maximum future loss guarantee.",
    ),
    Guide(
        "correlation-regime",
        "Challenge a fitted hedge when joint losses change by regime",
        "Can a hedge look stable in the whole sample while failing on the market's worst days?",
        (49, 68, 69, 70),
        "Keep pairwise sample counts, lower-tail co-occurrence, downside slope and frozen subsequent hedge residual distinct.",
        "Replay paired correlations, joint tail counts, conditional beta and frozen hedge validation; compare the dates each uses.",
        "In a paper return table, flip one asset's sign only on stress days and ask whether pooled correlation hides the change.",
        "A same-window fitted hedge cannot be called protective without later matched outcomes and an instrument that can be held.",
    ),
    Guide(
        "feasible-portfolio",
        "Keep constraints and numerical conditioning visible in allocations",
        "Does a well-conditioned risk estimate produce a feasible funded portfolio when weights are constrained?",
        (86, 87, 89, 96, 97),
        "Check fully invested weights, covariance rank, risk contributions and feasibility before reading an efficient frontier.",
        "Replay inverse-vol weights, Euler contributions, covariance conditioning and return-floor selection with one disclosed asset set.",
        "Run Lab 89 with --rank-case: shrinking the duplicated series must not be mistaken for newly independent exposure.",
        "Historical covariance, assumed returns and a feasible mathematical set do not identify a future optimal investment.",
    ),
    Guide(
        "portfolio-holdout",
        "Test a frozen optimized portfolio against a same-date benchmark",
        "Do fitted weights still outperform equal weighting after later price movement and rebalancing fees?",
        (105, 106, 108, 109),
        "Hold the decision cutoff fixed; estimate means and covariance only before it and compare both funded books after costs.",
        "Replay mean shrinkage, uncertainty, frozen covariance and the holdout; reconcile the first funded interval as well as terminal cash.",
        "Increase one later asset return without touching training data and check that the chosen weights do not change.",
        "A historical holdout that has been inspected while designing this course is not a sealed future experiment.",
    ),
    Guide(
        "factor-diagnostics",
        "Distinguish predictive ranking from factor exposure and realized alpha",
        "Does a high cross-sectional ranking score survive adjustment for broad market exposure?",
        (110, 116, 119),
        "Separate signal dates, eligible universe, later outcomes and the factor returns used for an attribution baseline.",
        "Replay momentum ranking, rank correlation and fitted factor attribution; match labels to instruments before comparing scores.",
        "In a paper candidate universe, remove one poorly ranked ticker and check whether the remaining rank correlation improves.",
        "One selected cross-section and a full-sample fitted factor model cannot establish live tradable alpha after fees.",
    ),
    Guide(
        "falsification",
        "Register an adverse test before trusting the selected strategy",
        "Would the result remain impressive under a frozen holdout and a placebo that preserves serial structure?",
        (118, 120, 123, 124),
        "Keep every eligible event, reveal the full trial count and freeze the lookback before looking at final outcomes.",
        "Replay event study, dated holdout, block-sign placebo and frozen selection; record adverse outcomes alongside winners.",
        "Choose a different lookback after reading the holdout and explain why that period no longer serves as an honest test.",
        "A single favorable replay is dependent on the same sample and is not evidence from independent replications.",
    ),
    Guide(
        "label-availability",
        "Purge unavailable outcomes before scoring a tradeable label",
        "Could a model train on a next-session outcome that was unknown when its opening order was decided?",
        (122, 125, 130, 137),
        "Track feature close, training-label end, decision close, executable open and closing mark as separate clocks.",
        "Replay label purging and execution labels, then reconcile one funded ticket with the matched forecast-target audit.",
        "Change only the next day's opening price; a forecast at the prior close must stay fixed while the tradeable payoff changes.",
        "Adjusted close-to-close predictive skill does not transfer automatically to open-to-close financed orders.",
    ),
    Guide(
        "model-to-orders",
        "Carry forecasting evidence through fees into an executable account",
        "Can a lower forecast error produce fewer fills or worse net wealth under the same order policy?",
        (132, 136, 138, 161),
        "Align model and baseline on identical outcome rows, then compare sized fills, cash, fee drag and drawdown.",
        "Replay the ridge baseline, chronological scores, two-sided fee hurdle and fixed-order cost stress on saved prices.",
        "Compare both preset fee levels in Lab 161: forecast errors are unchanged even when a formerly attractive fill loses net cash.",
        "Later-retrieved bars and repeated inspection of the same year do not make the strategy out-of-sample today.",
    ),
    Guide(
        "no-fill-account",
        "Retain cash-only accounts as controls against selection bias",
        "Would the best-looking strategy still appear attractive if a no-fill policy and losing book remain visible?",
        (142, 155, 158, 161),
        "Compare absolute ending wealth, matched daily-entry excess and participation for the same instrument and fee rule.",
        "Replay the negative neighbor vote, zero-fill state policy, frozen gate and fee stress; do not rank by excess alone.",
        "In a paper ledger, raise the benchmark's loss while the candidate stays in cash: excess rises without a profitable fill.",
        "Multiple correlated strategy replays on one year cannot be read as independent discoveries or a live ranking.",
    ),
    Guide(
        "options-from-quote",
        "Carry option bid and ask quality into a bounded payoff",
        "Can a midquote opportunity still exist after entering at the ask and exiting at a realistic bid?",
        (177, 178, 182, 183),
        "Compare matched expiry and strike, both quote sides, screened IV, earlier realized risk and contract fees.",
        "Replay chain quality, spread, IV versus realized volatility and the straddle payoff; reconcile entry cash per contract.",
        "Blank one leg's ask in a copied chain and refuse to construct a purchasable straddle from the remaining midpoint.",
        "Hypothetical expiry payoffs omit interim exercise, changing spreads, borrow and liquidity; IV alone is not an order.",
    ),
    Guide(
        "hedge-liability",
        "Challenge a duration-matched hedge with a key-rate shock",
        "Can equal dollar sensitivity to a parallel move coexist with a funding deficit after a curve twist?",
        (193, 196, 199, 200),
        "Match bond and liability cash-flow dates, compute dollar duration, then stress the belly separately from endpoints.",
        "Replay DV01, liability valuation, barbell matching and key-rate twist; reconcile asset and liability dollars at the same mark.",
        "Move only the middle tenor in a copied curve: zero parallel DV01 gap should not force a zero surplus change.",
        "Yield-index marks are scenario proxies, not observed zero curves, and a modeled hedge is not a funded trade.",
    ),
    Guide(
        "news-availability",
        "Decide whether a headline was actually available to the desk",
        "Does a publication timestamp prove the headline and its sentiment were known at that earlier market close?",
        (221, 222, 223),
        "Keep article ID, ticker association, publication time, retrieval time, deduplicated coverage and abstentions together.",
        "Replay ticker-news provenance, search headline tone and snapshot coverage; label every usable time as observation, not prediction.",
        "Move publication after retrieval in a copied input and withhold it rather than manufacturing a past trading signal.",
        "The current Yahoo feed is partial and cannot reconstruct the historical first-availability time needed for a backtest.",
    ),
)


def directory(course):
    """Link every decision route from either offline edition's home page."""
    known = {lab.number for lab in course}
    if any(set(guide.labs) - known for guide in GUIDES):
        raise ValueError("essential guide references a missing lab")
    rows = "".join(
        f'<li><a class="essential-row" href="{guide.url}"><strong>{escape(guide.title)}</strong>'
        f"<span>{escape(guide.question)}</span></a></li>"
        for guide in GUIDES
    )
    return (
        '<section class="research-resources essential-guides" id="essential-guides">'
        f"<h2>{len(GUIDES)} essential guides</h2>"
        "<p>Choose a decision, then follow the labs in order. Each guide shows what to compare, "
        "what could change your interpretation and where the evidence stops.</p>"
        f'<ol class="essential-grid">{rows}</ol></section>'
    )


def render(guide, course, *, shell, stylesheet="../assets/guide.css"):
    """Use the edition's shell; link only to inputs and exercises present in both."""
    by_number = {lab.number: lab for lab in course}
    if guide not in GUIDES or set(guide.labs) - set(by_number):
        raise ValueError("unknown guide or missing labs")
    from curriculum import PRUNED_LABS

    if set(guide.labs) & set(PRUNED_LABS):
        raise ValueError("an essential route cannot require archived variants")
    labs = [by_number[number] for number in guide.labs]
    items = "".join(
        f'<li><a href="../{lab.url}">Lab {lab.number:02d} · {escape(lab.title)}</a>'
        f"<p>{escape(OPENINGS[lab.path.stem])}</p>"
        f'<a class="result-link" href="../{lab.url}#result">Read the result: '
        f"{escape(CHECKS[lab.path.stem][0])} →</a></li>"
        for lab in labs
    )
    inputs = "".join(
        f'<li>Lab {lab.number:02d} · <a href="../examples/{lab.path.name}">Python source</a> · '
        f'<a href="../samples/{lab.path.stem}.json">Saved input</a><br>'
        f"{escape(lab.source_mode)} ({escape(lab.captured)})</li>"
        for lab in labs
    )
    commands = "\n".join(
        "uv run --offline --no-sync python examples/" + by_number[number].path.name
        for number in guide.labs
    )
    position = GUIDES.index(guide)
    neighbors = "".join(
        f'<a href="../{GUIDES[index].url}">{escape(label)} · {escape(GUIDES[index].title)}</a>'
        for index, label in (
            (position - 1, "Previous guide"),
            (position + 1, "Next guide"),
        )
        if 0 <= index < len(GUIDES)
    )
    body = f"""<article class="essential-page"><p class="kicker">ESSENTIAL GUIDE / {position + 1:02d} OF {len(GUIDES)}</p>
<h1>{escape(guide.title)}</h1><p class="lede">{escape(guide.evidence)}</p>
<p><a href="../index.html#essential-guides">← All essential guides</a></p>
<section><h2>Follow the evidence</h2><ol class="guide-steps">{items}</ol></section>
<section><h2>Bring the results together</h2><p>{escape(guide.question)}</p><p>{escape(guide.exercise)}</p>
<details><summary>Replay offline · sources and commands</summary><ul>{inputs}</ul>
<div class="terminal-block"><small>From the checkout or extracted ZIP</small>
<pre tabindex="0"><code class="language-shell">{escape(commands)}</code></pre></div>
<p>Run each command from the source checkout after installing the locked environment. In the
student ZIP, use the same numbered scripts on its separately labeled synthetic inputs.</p></details></section>
<section><h2>Check an alternative interpretation</h2><p>{escape(guide.countercheck)}</p>
<p>When the input contains the field under test, use <code>--input</code> on an edited JSON copy.
Otherwise use the linked lab's named classroom case or a clearly hypothetical paper counterexample.
Never overwrite the saved input or present a thought experiment as a provider capture.</p></section>
<section class="caution"><h2>What this route cannot establish</h2><p>{escape(guide.limit)}</p></section>
<nav class="pager" aria-label="Essential guide navigation">{neighbors}</nav></article>"""
    return shell(guide.title, body, "../", extra_css=stylesheet)
