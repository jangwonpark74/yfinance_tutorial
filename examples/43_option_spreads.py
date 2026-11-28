"""Compare spreads on a common scale

How wide is each near-the-money call spread relative to its own midpoint?

Take a small set of strikes near the reported underlying price at the first available expiry.
Require both quotes, a strictly positive bid, and an ask at least as large as the bid.
Divide ask minus bid by the midpoint. The student tape also screens both quote timestamps against a stated decision time.

Compare a $0.10 spread on a $1 option and on a $10 option. Then replay the synthetic tape: what happens when the bid is older than the ask?

Historical and live inputs do not establish when either side was available. Even a timestamp-qualified spread does not establish displayed size, quote persistence or a fill.

Theory
------
A dollar spread is ambiguous until you know the price of the option. A $0.20 spread around a
$2 midpoint is 10% of mid; the same spread around $0.50 is 40%. The ratio describes the full
distance from bid to ask relative to a common reference. Someone marking a single purchase at
mid incurs roughly half that spread if they buy at the ask; a round trip crosses both sides
if the quote stays unchanged.

The fictional tape supplies the times when each side was visible to the desk;
the last trade time is not a bid or ask timestamp. The classroom policy keeps
a quote only if both sides were available by the decision, neither is older
than 60 seconds, and the timestamps are no more than 10 seconds apart.
These thresholds are not a venue rule. Keep the raw prices and failure reason
even when the spread is withheld. With no side timestamps the historical and
live examples show arithmetic on displayed prices only, not a freshness test.
"""

import pandas as pd
import yfinance as yf
import lab
from chain_input import near_strikes

CAPABILITY = ("option_chain + bid/ask", "Relative quote spreads", 2)
CLOCKS = ("Bid available", "Ask available", "Decision time")
MAX_AGE_S = 60
MAX_SKEW_S = 10


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    supplied = set(CLOCKS).intersection(frame.columns)
    if supplied and supplied != set(CLOCKS):
        raise ValueError("provide all three quote clocks or none")
    cols = ["Expiry", "strike", "bid", "ask", *(CLOCKS if supplied else ())]
    rows = frame.loc[frame["Side"].eq("call"), cols].copy()
    bid, ask = rows["bid"], rows["ask"]
    valid = bid.gt(0) & ask.ge(bid) & ask.lt(float("inf"))
    if supplied:
        bid_at, ask_at, decision = (lab.exchange_times(rows[name], "UTC") for name in CLOCKS)
        bid_age = (decision - bid_at).dt.total_seconds()
        ask_age = (decision - ask_at).dt.total_seconds()
        skew = (bid_at - ask_at).abs().dt.total_seconds()
        status = pd.Series("Within time limits", index=rows.index)
        status.loc[skew.gt(MAX_SKEW_S)] = "Side timestamps too far apart"
        status.loc[bid_age.gt(MAX_AGE_S) | ask_age.gt(MAX_AGE_S)] = "Stale side"
        status.loc[bid_age.lt(0) | ask_age.lt(0)] = "Side not yet available"
        status.loc[bid_age.isna() | ask_age.isna()] = "Missing quote clock"
        rows["Oldest side age s"] = pd.concat([bid_age, ask_age], axis=1).max(axis=1, skipna=False)
        rows["Side timestamp skew s"] = skew
        rows["Quote time status"] = status
        valid &= status.eq("Within time limits")
    mid = (bid / 2 + ask / 2).where(valid)
    rows["Usable quote"] = valid
    rows["Spread / mid %"] = 100 * ((ask - bid) / mid)
    return rows.sort_values("strike")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
