"""Switch between breakout and mean reversion

Can one explicit regime rule decide when to buy strength and when to buy weakness?

Compare the 100-session adjusted-close average with its value 20 sessions ago. When its slope is positive, require a close above the prior 20-session high. Otherwise require a close at least 1.5 standard deviations below the mean of the preceding 20 adjusted closes.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Split filled trades by Branch. For each branch compare its gross P/L, costs and net P/L before interpreting the combined ending balance.

Branch choices and thresholds are teaching assumptions. Comparing them on the same year is not an independent validation.

Theory
------
The gate compares today’s 100-session average with that average 20 sessions earlier. A
positive change selects a close above the prior channel; a flat or falling average selects a
negative prior-window z-score instead. Only the selected branch can request an order. The
breakout reading is a percentage and the reversion reading is in standard deviations, so
averaging the two displayed readings is meaningless. Attribute filled trades and net dollars
by branch to see which decisions actually drove the combined account.
"""

import lab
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


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
