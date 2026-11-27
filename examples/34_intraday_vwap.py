"""Build an intraday volume-weighted price proxy

Why must a session-to-date volume-weighted average restart every morning?

Request regular-session 15-minute SPY bars with timezone-aware interval-start labels.
Approximate each bar’s typical price by averaging high, low and close, then multiply by volume.
Accumulate value and volume within each local session and divide only after positive volume has traded.

Inspect the first bar on the second date. How would the value change if you forgot to reset the cumulative sums?

This is a bar approximation, not trade-level VWAP. A partial or missing interval can change the result.
"""

import yfinance as yf
import lab

CAPABILITY = ('history(interval="15m")', "Session-reset VWAP proxy", 2)


def fetch():
    bars = yf.Ticker("SPY").history(
        period="5d", interval="15m", prepost=False, auto_adjust=False
    )
    f = lab.check(bars)[["High", "Low", "Close", "Volume"]].copy()
    f.insert(0, "Bar start", f.index.map(lambda dt: dt.isoformat()))
    return f.reset_index(drop=True)


def explore(frame):
    session = frame["Bar start"].str[:10]
    price = frame[["High", "Low", "Close"]].mean(axis=1, skipna=False)
    volume = frame["Volume"].where(price.notna())
    value = (price * volume).groupby(session).cumsum(skipna=False)
    cumulative = volume.groupby(session).cumsum(skipna=False)
    frame["VWAP proxy"] = value / cumulative.where(cumulative > 0)
    edges = ~session.duplicated(keep="first") | ~session.duplicated(keep="last")
    return frame.loc[edges]


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
