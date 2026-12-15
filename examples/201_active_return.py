r"""Measure the manager against the mandate

How much did an active ETF mix beat its benchmark, and how much extra wealth is that relative to the benchmark?

Reset the manager to 70% QQQ / 30% TLT and policy to 60% SPY / 40% IEF before each observed return. Compare arithmetic difference and relative growth.

Set manager and benchmark returns to −10% and −20%. Explain why the two measures disagree.

Adjusted closes approximate reinvested returns. Daily resets are frictionless assumptions, not actual holdings or fills.

Theory
------
**Choose the base for the comparison.** Subtract benchmark return from manager return to get
active return in percentage points. To measure the lead per dollar of ending benchmark wealth,
calculate \((1+r_P)/(1+r_B)-1\), where P denotes the portfolio and B the benchmark.

Losing 10% while the benchmark loses 20% is +10 percentage points of active return and +12.5% relative growth. The manager still lost money.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + active return", "Active pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    _, p, b = d.sleeves(frame)
    return d.rows(
        {
            "Manager %": 100 * p,
            "Policy %": 100 * b,
            "Active pp": 100 * (p - b),
            "Relative growth %": 100 * ((1 + p) / (1 + b) - 1),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
