"""Rank trailing momentum without the latest month

How does skipping recent returns change a trailing momentum ranking?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare a trailing 252-session return with the subwindow ending 21 sessions ago, using the same starting price.

Compare ranks before and after skipping the recent month. Which recent moves explain the changes?

A four-ETF cross-section is for demonstration. Lookbacks are trading-session approximations, not calendar months.

Theory
------
Did the fund have a strong year, or just a strong last month? Start both measurements at the same
adjusted price 252 observed sessions ago. One ends today; the skip-month measure stops 21 sessions
earlier. For example, a price path of 100, then 120, then 108 gained 20% before the last stretch but
only 8% overall. The last stretch multiplied 120 by 0.90; it didn't subtract ten percentage points
from the earlier gain. Here a “month” means a fixed count of sessions, not a calendar month.

The two ranks use the same assets and average tied positions. A positive rank
improvement means skipping the latest 21 intervals moves an asset closer to rank one.
Look at the separately compounded return on those excluded intervals to explain
the shift. The three dates identify observed closes; this is not a simulation of
a strategy or evidence that the improved rank predicts higher returns.

The separate synthetic case, python examples/110_skip_month.py --canary-case, audits an
absolute-momentum gate at exact calendar month labels rather than a relative rank.
Keller's Bold Asset Allocation working paper (2022, footnote 7, SSRN 4166845) uses
1-, 3-, 6- and 12-month net returns weighted 12:4:2:1 for its fast momentum score.
Subtracting one from each price ratio changes the weighted gross sum by exactly 19.
Thus the gross cutoff is 19, not zero, even though the same weights give the same
cross-sectional ordering. In the case, the 18.83 gross sum means −0.895% normalized
net momentum. Changing the weights to 40/30/20/10 yields +0.200% for the same canary.

This classroom gate uses two fictional canaries and treats zero as defensive by
convention, rather than claiming to reproduce the paper's strategy. Each endpoint
must already be known and on a consistent adjustment basis. Missing endpoints
withhold the entire gate; future months and nearby observations are not substitutes.
"""

import sys
from fractions import Fraction

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + skip month",
    "Rank trailing momentum without the latest month",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    if len(p) < 253:
        raise ValueError("need at least 253 closes")
    base = p.iloc[-253]
    full = p.iloc[-1] / base - 1
    skip = p.iloc[-22] / base - 1
    recent = p.iloc[-1] / p.iloc[-22] - 1
    full_rank = full.rank(ascending=False, method="average")
    skip_rank = skip.rank(ascending=False, method="average")
    out = q.by_asset(
        {
            "Full year %": 100 * full,
            "Skip month %": 100 * skip,
            "Skip rank": skip_rank,
            "Full rank": full_rank,
            "Rank improvement from skip": full_rank - skip_rank,
            "Latest 21 intervals %": 100 * recent,
            "Start close": p.index[-253],
            "Skip through": p.index[-22],
            "As of": p.index[-1],
        }
    )
    return out.sort_values(["Skip rank", "Asset"])


def canary_gate(tapes, decision_month):
    """Use known month-end levels keyed by YYYY-MM, not row offsets."""
    as_of = pd.Period(decision_month, freq="M")
    months = [str(as_of - m) for m in (0, 1, 3, 6, 12)]
    weights = (12, 4, 2, 1)
    alternate = (40, 30, 20, 10)
    rows = []
    for name, tape in tapes.items():
        if any(tape.get(m) is None for m in months):
            return months, [], "Withheld", "Withheld"
        latest, *lagged = [Fraction(str(tape[m])) for m in months]
        if min(latest, *lagged) <= 0:
            raise ValueError("month-end levels must be positive")
        ratios = [latest / price for price in lagged]
        net = [ratio - 1 for ratio in ratios]
        score = sum(w * r for w, r in zip(weights, net, strict=True)) / sum(weights)
        gross = sum(w * r for w, r in zip(weights, ratios, strict=True))
        alt = sum(w * r for w, r in zip(alternate, net, strict=True)) / sum(alternate)
        rows.append((name, score, gross, alt))

    def branch(scores):
        return "Offensive" if all(score > 0 for score in scores) else "Defensive"

    if not rows:
        return months, [], "Withheld", "Withheld"
    return months, rows, branch(r[1] for r in rows), branch(r[3] for r in rows)


def canary_fixture():
    # Fix today's level at 100 and back out exact historic levels.
    months = ("2024-11", "2024-09", "2024-06", "2023-12")
    ratios = (
        Fraction(975, 1000),
        Fraction(101, 100),
        Fraction(102, 100),
        Fraction(105, 100),
    )
    return {
        "A": {
            "2024-12": 100,
            **{m: 100 / r for m, r in zip(months, ratios, strict=True)},
        },
        "B": {"2024-12": 100, **dict.fromkeys(months, Fraction(10_000, 101))},
    }


def print_canary_case():
    tapes = canary_fixture()
    months, rows, original, alternate = canary_gate(tapes, "2024-12")
    print("Original synthetic teaching data | current, 1m, 3m, 6m, 12m")
    print(", ".join(months))
    print("Canary | 12:4:2:1 net % | Raw gross sum (cutoff 19) | 40/30/20/10 net %")
    for name, score, gross, alt in rows:
        print(
            f"{name} | {float(100 * score):+.3f}% | {float(gross):.2f} | {float(100 * alt):+.3f}%"
        )
    print(f"12:4:2:1: {original} | 40/30/20/10: {alternate}")
    flat = {"Flat": dict.fromkeys(months, 100)}
    print(f"Flat case: {canary_gate(flat, '2024-12')[2]} (exact zero)")
    del tapes["A"]["2024-09"]
    print(f"Missing endpoint: {canary_gate(tapes, '2024-12')[2]}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--canary-case"]:
        print_canary_case()
    else:
        lab.run(__file__, fetch, explore)
