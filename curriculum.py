"""Reader-facing curriculum in sequential learning-order lab numbers."""

from dataclasses import dataclass

from examples.lab_ids import new_id


@dataclass(frozen=True)
class Stage:
    slug: str
    name: str
    outcome: str
    tracks: tuple[int, ...]


# Preserve the earlier track definitions only as an auditable migration input.
_ORIGINAL_STAGES = (
    Stage(
        "data",
        "Market data and timing",
        "Read prices, reconcile corporate actions, align markets and audit data before using it.",
        (1, 8, 31, 47, 12),
    ),
    Stage(
        "research",
        "Companies, funds and research",
        "Separate snapshot data from decision-time evidence; write a bounded equity thesis.",
        (5, 9, 13, 19, 25, 101),
    ),
    Stage(
        "risk",
        "Returns, uncertainty and risk",
        "Measure paths and tails, then check whether risk forecasts survive later outcomes.",
        (37, 51, 61, 154, 158),
    ),
    Stage(
        "portfolio",
        "Portfolio design and holdout",
        "Build allocations, understand covariance and test frozen weights after costs.",
        (201, 71, 206, 211, 216),
    ),
    Stage(
        "inference",
        "Signals, validation and execution",
        "Freeze labels and decisions before testing forecasts on funded trades.",
        (81, 91, 151, 106),
    ),
    Stage(
        "strategies",
        "Trading methods as electives",
        "Compare model and rule families on the same dates, including failed and no-fill accounts.",
        (112, 120, 128, 136, 146),
    ),
    Stage(
        "options",
        "Options: quotes to payoff",
        "Audit quote quality before comparing volatility or pricing strategy tickets.",
        (11, 43, 162),
    ),
    Stage(
        "institutional",
        "Rates and institutional decisions",
        "Price and hedge liabilities, explain active results, then defend a funding memo.",
        (166, 171, 176, 181, 186, 191, 196),
    ),
    Stage(
        "news",
        "News evidence and headline tone",
        "Normalize ticker and search news, then audit tone and snapshot coverage.",
        (221,),
    ),
)

# The original topic groupings determine the sequence of the new contiguous IDs.
_ORIGINAL_TRACK_SPEC = {
    1: ("Price bars, return bases and corporate actions", (1, 2, 3, 4, 33, 35, 36, 42)),
    8: ("Exchange-local trading hours", (8,)),
    31: ("Identifiers, currencies and market calendars", (28, 31, 32, 34, 48)),
    47: ("Bar quality and prior-only inputs", (47, 49)),
    12: ("Auditable watchlists and scorecards", (12, 50)),
    5: ("Valuations, sectors and screens", tuple(range(5, 8))),
    9: ("EPS basis and event calendars", (9, 10)),
    13: ("Financial statements and cash conversion", tuple(range(13, 19))),
    19: ("Analyst estimates and revisions", tuple(range(19, 25))),
    25: ("Fund holdings and overlap", (25, 26, 27, 29, 30)),
    101: ("Equity thesis and paper ticket", tuple(range(101, 106))),
    37: ("Volatility, drawdown and dependence", tuple(range(37, 42))),
    51: ("Compounding, tails and path risk", tuple(range(51, 61))),
    61: ("Risk forecasts and backtests", (*range(61, 71), 98)),
    154: ("Portfolio tail-risk desk", tuple(range(154, 158))),
    158: ("VIX, VKOSPI and realized risk", tuple(range(158, 162))),
    71: ("Weights, covariance and risk budgets", tuple(range(71, 81))),
    201: ("Portfolio return and covariance inputs", tuple(range(201, 205))),
    206: ("Feasible sets, frontiers and objectives", tuple(range(205, 211))),
    211: ("Cash, constraints and asset pricing", tuple(range(211, 216))),
    216: ("Estimation risk and portfolio holdout", tuple(range(216, 221))),
    81: ("Signals and factor diagnostics", tuple(range(81, 91))),
    91: ("Research holdouts and falsification", (91, 92, 93, 94, 99)),
    151: ("Knowable labels and funded execution", (151, 95, 96, 97, 100, 152)),
    106: ("Chronological machine-learning forecasts", (*range(106, 112), 153)),
    112: ("ML forecasts to entry decisions", tuple(range(112, 120))),
    120: ("Probability, payoff and sizing", tuple(range(120, 128))),
    128: ("Regimes, refits and cost stress", tuple(range(128, 136))),
    136: ("Mean-reversion rules", tuple(range(136, 146))),
    146: ("Trend, breakouts and regime switches", tuple(range(146, 151))),
    11: ("Option-chain quote quality", (11,)),
    43: ("Option liquidity, skew and term", tuple(range(43, 47))),
    162: ("Option volatility and strategy payoffs", tuple(range(162, 166))),
    166: ("Treasury yields and curve shocks", tuple(range(166, 171))),
    171: ("Bond prices and rate sensitivities", tuple(range(171, 176))),
    176: ("Liabilities and key-rate hedges", tuple(range(176, 181))),
    181: ("Mandate-relative manager evaluation", tuple(range(181, 186))),
    186: ("Allocation, selection and linked attribution", tuple(range(186, 191))),
    191: ("Spending and sequence risk", tuple(range(191, 196))),
    196: ("Funding-committee stress decision", tuple(range(196, 201))),
    221: ("News retrieval and sentiment audit", (221, 222, 223)),
}


def _track_start(original_anchor):
    return new_id(_ORIGINAL_TRACK_SPEC[original_anchor][1][0])


STAGES = tuple(
    Stage(
        stage.slug,
        stage.name,
        stage.outcome,
        tuple(_track_start(start) for start in stage.tracks),
    )
    for stage in _ORIGINAL_STAGES
)
TRACK_SPEC = {
    _track_start(start): (name, tuple(new_id(number) for number in labs))
    for start, (name, labs) in _ORIGINAL_TRACK_SPEC.items()
}
TRACKS = {start: TRACK_SPEC[start][0] for stage in STAGES for start in stage.tracks}
TRACK_LABS = {start: TRACK_SPEC[start][1] for start in TRACKS}
TRACK_OF = {number: start for start, labs in TRACK_LABS.items() for number in labs}
STAGE_OF = {
    number: stage
    for stage in STAGES
    for start in stage.tracks
    for number in TRACK_LABS[start]
}


def learning_order():
    """List every stable ID once in the suggested reading sequence."""
    return tuple(
        number
        for stage in STAGES
        for start in stage.tracks
        for number in TRACK_LABS[start]
    )


# Archive only the guided route. Keep every numbered script, URL, sample and
# losing or no-fill comparison available for research and independent review.
PREVIOUS_PRUNED_LABS = (
    139,
    140,
    143,
    144,
    145,
    146,
    147,
    148,
    152,
    153,
    154,
    156,
    157,
    159,
    160,
    164,
    166,
    168,
    169,
    170,
    171,
    174,
)
ADDITIONAL_PRUNED_LABS = (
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
PRUNED_LABS = tuple(sorted((*PREVIOUS_PRUNED_LABS, *ADDITIONAL_PRUNED_LABS)))


def primary_order():
    """Course path, excluding audited variants rather than renumbering them."""
    archived = set(PRUNED_LABS)
    return tuple(number for number in learning_order() if number not in archived)


def ordered_course(course):
    """Reorder already-loaded lessons without changing their IDs or sample paths."""
    by_number = {lab.number: lab for lab in course}
    order = learning_order()
    if (
        len(by_number) != len(course)
        or len(order) != len(course)
        or set(by_number) != set(order)
    ):
        raise ValueError("Course lessons and curriculum IDs do not match")
    return [by_number[number] for number in order]


# Keep the observable skill and its measurement basis in each title.
TITLES = dict(
    enumerate(
        (
            "Inspect a daily OHLCV bar",
            "Reconcile price, dividends and adjusted returns",
            "Align multi-ticker returns without bridging gaps",
            "Aggregate daily OHLCV into weekly bars",
            "Interpret current and historical P/E snapshots",
            "Scope a provider sector to a region",
            "Filter a dividend-paying stock screen",
            "Read exchange-local regular session hours",
            "Match GAAP and normalized EPS estimates",
            "Inspect the completeness of a watchlist calendar",
            "Screen a call option chain for usable quotes",
            "Export a price watchlist with missing symbols",
            "Compare fiscal-year revenue on matching periods",
            "Bridge gross and operating profit margins",
            "Reconcile working capital and the current ratio",
            "Rebuild free cash flow from signed capex",
            "Compare basic and diluted weighted-average shares",
            "Compare operating cash flow with earnings",
            "Measure sales-estimate dispersion and coverage",
            "Compare EPS estimate snapshots for one horizon",
            "Measure the breadth of EPS revisions",
            "Check a reported earnings surprise against its basis",
            "Convert recommendation counts into proportions",
            "Compare analyst targets to one price mark",
            "Read a fund’s disclosed asset allocation",
            "Measure concentration without rescaling top holdings",
            "Compare sector tilts across two fund snapshots",
            "Search for a security without assuming identity",
            "Interpret weights in an industry peer list",
            "Bound fund overlap from incomplete holdings",
            "Read Korean stock and ETF bars in KRW",
            "Translate a KRW equity mark with a dated FX quote",
            "Check split adjustments in price history",
            "Estimate a volume-weighted price from intraday bars",
            "Keep missing dividends visible in a cash ledger",
            "Rebase adjusted price series to a common start",
            "Estimate annualized volatility from full return windows",
            "Measure peak-to-trough drawdown along a price path",
            "Include overnight gaps in true range",
            "Report correlations with paired sample counts",
            "Estimate benchmark beta on aligned returns",
            "Decompose a close-to-close return into two legs",
            "Scale option bid–ask spreads by midpoint",
            "Distinguish option volume from open interest",
            "Compare put and call IV at matched contracts",
            "Read IV across listed expiries without extrapolating",
            "Reject malformed OHLCV bars before analysis",
            "Expose missing dates in a cross-market join",
            "Compare volume with a prior-only baseline",
            "Build an ETF scorecard with a coverage gate",
            "Reconcile simple and log compounded returns",
            "Quantify arithmetic versus compounded growth",
            "Weight winning and losing payoffs into expectancy",
            "Measure downside deviation against a zero hurdle",
            "Distinguish empirical VaR from tail-average loss",
            "Find the worst overlapping five-session return",
            "Count open and completed underwater spells",
            "Measure persistent drawdowns with the Ulcer Index",
            "Inspect serial dependence in signs and magnitudes",
            "Compare variance scaling across disjoint blocks",
            "Forecast tomorrow’s variance with a lagged EWMA",
            "Score EWMA risk forecasts against a simple baseline",
            "Contrast MAD scale with conventional volatility",
            "Split squared-return variation into up and down",
            "Compare realized and bipower variation at daily frequency",
            "Estimate mean-return precision with HAC errors",
            "Bootstrap mean returns in dependent blocks",
            "Count joint lower-tail exceedances",
            "Estimate beta separately on up and down days",
            "Freeze a hedge ratio and check later residual risk",
            "Track buy-and-hold portfolio weight drift",
            "Compare constant mix with unbalanced holdings",
            "Allocate inverse-volatility weights as a benchmark",
            "Reconcile Euler risk contributions to total volatility",
            "Compare diversification ratios across weight choices",
            "Shrink a noisy covariance estimate",
            "Inspect concentration in covariance components",
            "Solve constrained two-asset minimum variance",
            "Balance correlated assets by risk contribution",
            "Attribute one portfolio stress day to holdings",
            "Rank momentum after skipping the latest month",
            "Measure momentum after removing market exposure",
            "Standardize a move using only earlier prices",
            "Compare signal delays on matched return dates",
            "Distinguish a breakout event from a held position",
            "Measure price-path efficiency without a direction bet",
            "Export all eligible cross-sectional rank-IC dates",
            "Count transitions between frozen volatility states",
            "Retain every eligible spaced selloff event",
            "Attribute ETF returns to a fitted factor model",
            "Compare training fit with a dated holdout",
            "Score expanding-window forecast errors by fold",
            "Purge training labels crossing the test boundary",
            "Challenge active timing with a block-sign placebo",
            "Calculate turnover from drifted pre-trade weights",
            "Stress fixed rebalancing against different fees",
            "Cap a volatility-targeted position without leverage",
            "Count rolling historical VaR breaches",
            "Freeze a lookback before reading holdout returns",
            "Audit a funded walk-forward ETF allocation",
            "Compare MSFT valuation with two peers",
            "Write MSFT price scenarios with explicit EPS assumptions",
            "Test whether cash flow covers payouts and repurchases",
            "Align an earnings release with the next opening gap",
            "Size a paper order against cash and gap risk",
            "Find nearest market sessions in training-scaled features",
            "Benchmark a ridge return forecast against zero",
            "Check held-out direction-probability calibration",
            "Benchmark predicted move sizes against history",
            "Assign market states using frozen cluster centers",
            "Score a direction model on successive future blocks",
            "Apply a two-sided fee hurdle to ridge entries",
            "Test a sparse Apple return forecast as an entry rule",
            "Limit outlier influence in an NVIDIA entry forecast",
            "Convert an IWM decision-tree leaf into an order",
            "Use neighboring Nasdaq sessions to gate entry",
            "Average randomized trees for a Microsoft entry",
            "Add boosted residuals to a SPY entry forecast",
            "Require agreement between two return forecasts",
            "Map a win probability to a trading budget",
            "Test Gaussian Bayes evidence before entering",
            "Use a shrinkage class boundary for entry",
            "Calibrate a nonlinear score before funding it",
            "Budget for payoff size as well as win frequency",
            "Size SPY orders against a lower-tail estimate",
            "Add a calibration-residual loss buffer",
            "Use local loss tails to size Microsoft orders",
            "Reject novel NVIDIA sessions as an entry policy",
            "Keep a zero-fill market-state policy in the audit",
            "Compress Nasdaq inputs before a return forecast",
            "Refit a Microsoft classifier on a frozen schedule",
            "Choose an entry gate before the replay year",
            "Reweight Apple training history toward recent dates",
            "Separate predicted direction from sizing risk",
            "Replay fixed entries at two fee levels",
            "Test a prior-window mean-reversion entry",
            "Define and trade a two-change RSI washout",
            "Test three down closes as a next-open signal",
            "Require re-entry above a lower price band",
            "Use weak closing location as a reversal signal",
            "Test a partial recovery after an opening gap",
            "Compare price with a volume-weighted close anchor",
            "Test a failed breakdown below prior support",
            "Gate pullback entries on a longer trend",
            "Test a high-volume selloff with lagged volume",
            "Trade a close above a prior channel high",
            "Count EMA crossover orders separately from fills",
            "Wait for a breakout after a narrow range",
            "Test agreement across two momentum horizons",
            "Switch between frozen reversion and breakout rules",
            "Separate overnight return from an open-to-close label",
            "Reconcile a lagged trend signal to a cash account",
            "Compare forecast labels under identical executions",
            "Attribute portfolio expected shortfall by holding",
            "Forecast portfolio tails with volatility filtering",
            "Diagnose clustering in risk-limit exceptions",
            "Score paired VaR and expected-shortfall forecasts",
            "Translate VIX into a 30-day move scale",
            "Compare KOSPI closes with intraday range risk",
            "Test VKOSPI against later KOSPI 200 variance",
            "Align VIX observations to a Seoul closing cutoff",
            "Compare SPY ATM implied and earlier realized volatility",
            "Calculate a long straddle’s fee-adjusted break-evens",
            "Stress both loss wings of a short iron condor",
            "Price the upside surrendered in a protective collar",
            "Translate Treasury yield changes into basis points",
            "Compare long and short Treasury yield spreads",
            "Measure a ten-year yield’s curve-belly residual",
            "Separate curve steepening into endpoint moves",
            "Decompose a parallel Treasury shift and twist",
            "Discount a future bond payment to today",
            "Reconcile coupon bonds with par pricing",
            "Convert duration into dollar DV01",
            "Check duration approximation against full repricing",
            "Separate bond carry from a falling market price",
            "Value two dated liability payments",
            "Distinguish funding-ratio gains from investment gains",
            "Measure the rate sensitivity of a funded surplus",
            "Match liabilities with a two-bond hedge",
            "Stress a duration hedge with a key-rate twist",
            "Measure an ETF manager relative to policy",
            "Compare manager capture in rising and falling markets",
            "Decompose active wins and losses into expectancy",
            "Attribute tracking variance to portfolio sleeves",
            "Reconcile active compounding to ending dollars",
            "Price an equity overweight as an allocation effect",
            "Measure fund selection at policy weights",
            "Separate interaction from allocation and selection",
            "Bridge daily attribution to active return",
            "Link allocation effects to terminal wealth",
            "Time spending checks around market returns",
            "Hold withdrawals fixed while reversing return order",
            "Evaluate a variable-spending cut policy",
            "Count how long a cash reserve avoids equity sales",
            "Trigger a spending guardrail from funded status",
            "Reserve the near liability before investing",
            "Solve the distant payment’s required return",
            "Bridge changes in funded surplus",
            "Price the sponsor’s funding buffer under stress",
            "Write a funding-committee stress memo",
            "Turn adjusted ETF closes into weighted returns",
            "Compare arithmetic and compounded return inputs",
            "Expand a portfolio variance into six terms",
            "Hold marginal risk fixed and change correlation",
            "Map the feasible stock–bond weight set",
            "Test whether adding gold expands feasible choices",
            "Plot the long-only efficient frontier",
            "Find the least-risk portfolio meeting a return floor",
            "Trade expected return against variance in utility",
            "Find a tangency fund for an assumed cash rate",
            "Combine a risky fund with a cash position",
            "Separate portfolio choice from client risk tolerance",
            "Measure the opportunity cost of a weight cap",
            "Infer premia consistent with a policy allocation",
            "Compare CAPM-implied and realized returns",
            "Shrink noisy expected returns before optimization",
            "Quantify uncertainty around a fitted mean return",
            "Vary the estimation window with a fixed decision date",
            "Test frozen covariance on later outcomes",
            "Compare optimized weights with equal weight after fees",
            "Audit ticker-news publication and ticker tags",
            "Score search-news headlines with explicit abstentions",
            "Deduplicate and audit a recent news snapshot",
        ),
        1,
    )
)
TITLES = {new_id(original): title for original, title in TITLES.items()}
