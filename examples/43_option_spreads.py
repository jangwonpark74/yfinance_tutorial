"""Compare spreads on a common scale

How wide is each near-the-money call spread relative to its own midpoint?

Take a small set of strikes near the reported underlying price at the first available expiry.
Require both quotes, a strictly positive bid, and an ask at least as large as the bid.
Divide ask minus bid by the midpoint. Keep invalid rows visible with missing spread percentages.

Compare a $0.10 spread on a $1 option and on a $10 option. Which has the larger relative spread?

Quotes may be stale or nonsynchronous. A narrow displayed spread does not guarantee a fill.
"""

import yfinance as yf
import lab
from chain_input import near_strikes

CAPABILITY = ("option_chain + bid/ask", "Relative quote spreads", 2)


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    rows = frame.loc[
        frame["Side"].eq("call"), ["Expiry", "strike", "bid", "ask"]
    ].copy()
    bid, ask = rows["bid"], rows["ask"]
    valid = bid.gt(0) & ask.ge(bid) & ask.lt(float("inf"))
    mid = ((bid + ask) / 2).where(valid)
    rows["Usable quote"] = valid
    rows["Spread / mid %"] = 100 * (ask - bid) / mid
    return rows.sort_values("strike")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
