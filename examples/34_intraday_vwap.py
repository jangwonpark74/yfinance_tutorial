"""Build an intraday volume-weighted price proxy

Why must a session-to-date volume-weighted average restart every morning?

Request regular-session 15-minute SPY bars with timezone-aware interval-start labels.
Approximate each bar’s typical price by averaging high, low and close, then multiply by volume.
Count the expected 15-minute starts from 09:30 through each observed bar. Accumulate price × volume and volume only on an unbroken session prefix.

Delete the 09:30 row from a copy of one session. How does the next bar differ from a run where the 09:30 row is present with zero volume? Check the first bar on the next date.

This is a bar approximation, not trade-level VWAP. A last observed bar can be intraday, not the closing bar. The check uses the SPY regular-session grid, not a holiday or halt calendar; a missing bar is not proof of zero trading.

Theory
------
A volume-weighted price answers “at what price did the average share trade?”, not “what was
the average bar price?” If two bars have representative prices $10 and $20 with volumes 100
and 300, the weighted price is $17.50 rather than $15. This lab gives every share in a bar
the same representative price, (high + low + close) / 3. The actual trades inside that bar
are unknown, so the session reset and volume weights cannot make it a tick-level VWAP.
"""

import pandas as pd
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
    starts = lab.exchange_times(frame["Bar start"], "America/New_York")
    if starts.isna().any() or starts.duplicated().any():
        raise ValueError("need one identified bar per observed instant")
    frame = frame.set_index(starts).sort_index()
    frame['Bar start'] = frame.index.map(lambda t: t.isoformat())
    session = frame.index.normalize()
    elapsed = frame.index - (session + pd.Timedelta(hours=9, minutes=30))
    interval = pd.Timedelta(minutes=15)
    slots = elapsed // interval  # 09:30 is slot zero; 15:45 is the last possible start
    if ((elapsed % interval != pd.Timedelta(0)) | (slots < 0) | (slots >= 26)).any():
        raise ValueError('expected a regular-session 15-minute SPY bar start')
    frame['Missing intervals'] = slots - frame.groupby(session).cumcount()
    prices = lab.usable_prices(frame[["High", "Low", "Close"]])
    price = prices.mean(axis=1, skipna=False).where(prices.Close.between(prices.Low, prices.High))
    volume = frame.Volume.where(frame.Volume.ge(0) & frame.Volume.lt(float('inf')))
    notional = (price * volume).where(volume.ne(0), 0.)  # no shares means no traded value
    value = notional.groupby(session).cumsum(skipna=False)
    cumulative = volume.groupby(session).cumsum(skipna=False)
    frame["VWAP proxy"] = value / cumulative.where((cumulative > 0) & frame['Missing intervals'].eq(0))
    edges = ~session.duplicated(keep="first") | ~session.duplicated(keep="last")
    return frame.loc[edges].reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
