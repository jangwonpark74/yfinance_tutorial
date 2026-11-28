"""Audit a cross-market date join

Which US and Korean prices actually coexist on the same date label?

Request SPY and the KODEX 200 ETF across a fixed window spanning US Thanksgiving.
Keep the union of provider date labels. Record whether each market supplied a price on that row.
Separate paired, US-only and Korea-only observations; never forward-fill to manufacture a match.

Compare with an inner join. Which dates disappear and what information about coverage disappears with them?

An absent quote may mean a holiday or a provider gap. Equal local date labels do not imply simultaneous closing times.

Theory
------
A common date label is weaker than a common information set. On a date with both
observations, the Korean close occurs before the US close, so today’s US close was not
available to someone at today’s Korean close. On a one-sided date, a blank could reflect
either a holiday or unavailable data. Forward-filling would turn that ambiguity into a zero
return and could make the two markets appear less volatile or shift their apparent lead–lag
relation.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("yf.download + outer alignment", "Cross-market date coverage", 3)


def fetch():
    symbols = ["SPY", "069500.KS"]
    raw = yf.download(
        symbols,
        start="2025-11-24",
        end="2025-12-03",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=symbols))


def explore(frame):
    us, kr = frame["SPY"].notna(), frame["069500.KS"].notna()
    status = pd.Series("neither", index=frame.index)
    status.loc[us & kr] = "paired date"
    status.loc[us & ~kr] = "US only"
    status.loc[kr & ~us] = "Korea only"
    return frame.assign(Coverage=status)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
