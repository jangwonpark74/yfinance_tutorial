r"""Switch between breakout and mean reversion

Can one explicit regime rule decide when to buy strength and when to buy weakness?

Compare the 100-session adjusted-close average with its value 20 sessions ago. When its slope is positive, require a close above the prior 20-session high. Otherwise require a close at least 1.5 standard deviations below the mean of the preceding 20 adjusted closes.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Split booked P/L by Branch, then run --branch-case. Is subtracting the reversion subtotal the same as never placing those orders?

Branch choices and thresholds are teaching assumptions. Comparing them on the same year is not an independent validation.

Theory
------
Think of this rule as a switch, not an average of two signals. Compare the 100-session average with
where it stood 20 sessions earlier. If it rose, look for a close above the previous 20-session high.
If it was flat or fell, look instead for a close at least 1.5 standard deviations below the previous
20-close average. Only the selected test can trigger an order.

Don't average the displayed readings: a percentage above a ceiling and a number of standard
deviations below a mean have different units. To understand the combined outcome, look at which
branch actually bought shares and how many net dollars those trades made or lost.

Booked attribution reconciles realized dollars inside one chronological book.
Let \(E_T\) be the combined ending equity and \(P_{\mathrm{rev}}\) its booked
reversion subtotal. Replaying breakout alone generally gives
\[
E_T^{\mathrm{breakout}}\ne E_T-P_{\mathrm{rev}}.
\]
An earlier branch changes the available cash for sizing later orders, even
when the later decisions and price marks do not change.

In the fictional case, a reversion ticket nets $959.815 on 97 shares.
That increases the funded quantity on the next, losing breakout to 107
shares. Combined equity ends at $9,879.650. Subtracting the booked
reversion gain leaves $8,919.835, but rerunning breakout alone from
$10,000 ends at $9,020.785 because it buys only 97 shares. The $100.950
difference reflects the size of the remaining loss, not a changed signal.
The branch labels are assigned for this accounting exercise. No counterfactual
refits the regime rule, and the example does not rank the live branches.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + regime switch", "SPY rule readings and trade ledger", 3)
SCORE = "SMA slope %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    ma = c.rolling(100).mean()
    slope = 100 * (ma / ma.shift(20) - 1)
    margin = 100 * (b.Close / b.High.shift().rolling(20).max() - 1)
    w = c.shift().rolling(20)
    sd = w.std()
    z = (c - w.mean()) / sd.where(sd > 0)
    trend = slope > 0
    # Only the active branch needs a valid reading.
    reading = margin.where(trend, z)
    enter = (trend & (margin > 0)) | (~trend & (z <= -1.5))
    out = sr.signal(enter, **{SCORE: slope, "Active reading": reading})
    out["Branch"] = trend.map(
        {True: "Breakout (margin %)", False: "Reversion (z)"}
    ).where(slope.notna())
    return out


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def replay_without_branch(ledger, branch):
    """Keep chronological prices and decisions, zero one branch, and restart cash."""
    allocation = ledger.Allocation.where(ledger.Branch.ne(branch).fillna(True), 0.0)
    return tr.account(ledger, allocation)


def branch_case():
    """Audit bookkeeping versus a separately funded policy on two invented tickets."""
    ledger = pd.DataFrame(
        {
            "Signal close USD": [100, 100],
            "Open USD": [100, 100],
            "Close USD": [110, 90],
            "Allocation": [1.0, 1.0],
            "Branch": ["Reversion", "Breakout"],
        }
    )
    combined = tr.account(ledger, ledger.Allocation)
    knockout = replay_without_branch(ledger, "Reversion")
    tickets = pd.DataFrame(
        {
            "Branch": ledger.Branch,
            "Combined shares": combined.Shares,
            "Combined net USD": combined["Net USD"],
            "Breakout-only shares": knockout.Shares,
            "Breakout-only net USD": knockout["Net USD"],
        }
    )
    ending = combined["Equity USD"].iloc[-1]
    subtotal_only = (
        ending - combined.loc[ledger.Branch.eq("Reversion"), "Net USD"].sum()
    )
    actual = knockout["Equity USD"].iloc[-1]
    summary = pd.Series(
        {
            "Combined ending USD": ending,
            "Combined less booked reversion USD": subtotal_only,
            "Breakout-only ending USD": actual,
            "Replay less subtraction USD": actual - subtotal_only,
        }
    )
    return tickets, summary


if __name__ == "__main__":
    if sys.argv[1:] == ["--branch-case"]:
        print("Original synthetic teaching data | fixed branch labels and prices")
        tickets, summary = branch_case()
        print(tickets.to_string(index=False, float_format="{:.3f}".format))
        for label, amount in summary.items():
            print(f"{label}: {amount:.3f}")
    else:
        lab.run(__file__, fetch, explore)
