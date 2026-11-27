"""Compare put and call IV at matched strikes

Does the vendor report the same volatility for a call and put at the same strike?

Keep each contract’s expiry, strike, side and quoted IV.
Pivot to pair calls and puts only at identical expiry and strike. Treat a nonpositive quoted IV as unavailable.
Convert to percent and compute put minus call IV in percentage points.

Compare the paired gap across adjacent strikes. What happens if one side has no reported IV?

Provider IV is model-derived; stale prices, tiny placeholder values and wide spreads can distort the comparison. This is not an arbitrage signal.
"""

import yfinance as yf
import lab
from chain_input import near_strikes

CAPABILITY = ("option_chain + pivot", "Same-strike put/call IV gap", 2)


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    rows = frame.assign(
        IV=frame["impliedVolatility"].where(
            frame["impliedVolatility"].gt(0) & frame["impliedVolatility"].lt(float("inf"))
        ) * 100
    )
    pairs = rows.pivot(index=["Expiry", "strike"], columns="Side", values="IV").reindex(
        columns=["call", "put"]
    )
    pairs = pairs.rename(columns={"call": "Call IV %", "put": "Put IV %"})
    pairs["Put minus call pp"] = pairs["Put IV %"] - pairs["Call IV %"]
    return pairs.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
