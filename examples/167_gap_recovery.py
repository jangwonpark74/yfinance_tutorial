"""Buy after a downside gap is partly reclaimed

Does an overnight selloff followed by a partial same-day recovery carry into the next session?

Require the signal-day open to be at least 1% below the preceding ordinary close. Require the signal-day close to reclaim at least half that gap, measured against the midpoint of those two prices.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a qualifying day and mark the prior close, gap open, midpoint and actual close. Which overnight move is not earned by the replay? Run --dividend-gap-case to compare the same gap with and without a cash dividend.

A price-only gap may reflect a dividend. This rule buys the next session, not the gap open that armed the signal.

Theory
------
A recovery need not get the investor back to yesterday's price. After a $100 close, a $96 open
leaves a $4 gap. A $98 close recovers $2, half the gap, so it meets the recovery test despite still
being $2 below the previous close. The rule first requires an opening drop of at least 1%, then
checks how much of it was recovered.

The rebound used to recognize the pattern is not the strategy's profit. The closing price first
tells the rule that the recovery happened; its earliest possible purchase is in the following
session.

The cutoffs include exact ties. A $10.89 open after $11 is exactly
1% lower in quoted cents, and $9.03 is exactly halfway between $10
and $8.06. Binary arithmetic can put either tie just on the wrong
side of the comparison. Treat only machine-rounding-sized differences
as equal; a one-cent miss stays a miss. The ledger keeps the calculated
gap and recovery rather than rounding them to pass the rule.

**Worked case: a 2% price gap need not be a 2% economic loss.** The prior
close is $100, the next open $98 and the next close $99. The price-only
rule enters in both cases. Without a dividend, a previous holder is down
$2 per share at the open. With a $2 cash dividend, an entitled holder has
$98 of stock and a $2 receivable, so the combined opening value is still
$100 before tax or other adjustments. This is an accounting comparison,
not proof the dividend caused the entire price change.

The strategy compares traded prices and does not own the shares over that
overnight interval. Its later buyer gets neither the dividend nor the $1
recovery. In this example, it enters at $99.50 on the following session and
exits at $99.50, earning zero before fees. Do not substitute a total-return
adjusted close for the traded-price reference while leaving the open unadjusted.
"""

import sys

import lab
import numpy as np
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + gap recovery", "SPY rule readings and trade ledger", 3)
SCORE = "Opening gap %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    prev = b.Close.shift()
    ratio = b.Open / prev
    midpoint = (prev + b.Open) / 2
    gap = 100 * (ratio - 1)
    reclaim = b.Close - midpoint
    # Honor exact decimal-price ties lost to a few binary rounding steps.
    tolerance = 4 * np.finfo(float).eps
    gap_ok = (ratio <= 0.99) | np.isclose(ratio, 0.99, rtol=tolerance, atol=0)
    reclaim_ok = (b.Close >= midpoint) | np.isclose(
        b.Close, midpoint, rtol=tolerance, atol=0
    )
    return sr.signal(gap_ok & reclaim_ok, **{SCORE: gap, "Above midpoint USD": reclaim})


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def dividend_gap_case():
    """Hold the traded tape fixed and change only the preceding owner's entitlement."""
    bars = pd.DataFrame(
        {
            "Date": ["2025-01-06", "2025-01-07", "2025-01-08"],
            "Open": [99.0, 98.0, 99.50],
            "High": [100.0, 99.0, 99.50],
            "Low": [99.0, 98.0, 99.50],
            # The common input schema requires Adj Close, but this price-only rule never reads it.
            "Close": [100.0, 99.0, 99.50],
            "Adj Close": [100.0, 99.0, 99.50],
            "Volume": 1000,
            "Ticker": "SYNTHETIC",
        }
    )
    signal = (
        explore(bars).loc[lambda result: result["Trade date"].eq("2025-01-08")].iloc[0]
    )
    prior, opening = bars["Close"].iloc[0], bars["Open"].iloc[1]
    return pd.DataFrame(
        [
            {
                "Case": name,
                "Prior close USD": prior,
                "Signal day open USD": opening,
                SCORE: signal[SCORE],
                "Dividend receivable/share USD": dividend,
                "Prior holder open change %": 100
                * (opening + dividend - prior)
                / prior,
                "Rule state": signal["Rule state"],
                "Trade date": signal["Trade date"],
                "Trade open USD": signal["Open USD"],
                "Trade close USD": signal["Close USD"],
                "Strategy dividend USD": 0.0,
                "Strategy gross USD": signal["Gross USD"],
                "Strategy net USD": signal["Net USD"],
            }
            for name, dividend in (("No dividend", 0.0), ("Ex-dividend", 2.0))
        ]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--dividend-gap-case"]:
        print("Original synthetic bars | ordinary prices and prior-holder entitlement")
        print(
            dividend_gap_case()
            .set_index("Case")
            .T.to_string(float_format="{:.2f}".format)
        )
    else:
        lab.run(__file__, fetch, explore)
