"""Compare put and call IV at matched strikes

Does the vendor report the same volatility for a call and put at the same strike?

Keep each contract’s expiry, strike, side and quoted IV.
Pivot to pair calls and puts only at identical expiry and strike. Treat a nonpositive quoted IV as unavailable.
Retain positive reported IVs in percent. Withhold the gap if either leg is missing or at most 0.001%: a tiny value warrants inspection, not a pricing conclusion.

Compare the paired gap across adjacent strikes. What happens if one side has no reported IV?

Provider IV is model-derived; stale prices, tiny placeholder values and wide spreads can distort the comparison. This is not an arbitrage signal.

Theory
------
Implied volatility is the volatility input that reconciles an option price with a pricing
model, not the option’s realized return. Pairing a put and call at the same strike and expiry
holds the contractual reference price and remaining life fixed. If the quoted IVs are 28% and
25%, the put-minus-call gap is 3 volatility points. Different quote times, pricing
assumptions or a suspect near-zero input can produce a gap without implying a riskless trade.
"""

import yfinance as yf
import lab
from chain_input import iv_percentages, near_strikes

CAPABILITY = ("option_chain + pivot", "Same-strike put/call IV gap", 2)


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    raw = frame.pivot(index=["Expiry", "strike"], columns="Side", values="impliedVolatility").reindex(
        columns=["call", "put"]
    )
    reported, screened = iv_percentages(raw)
    pairs = reported.rename(columns={"call": "Call IV %", "put": "Put IV %"})
    pairs["Put minus call pp"] = screened['put'] - screened['call']
    pairs['Pair check'] = 'Above near-zero screen'
    pairs.loc[screened.isna().any(axis=1), 'Pair check'] = 'Near-zero IV; gap withheld'
    pairs.loc[reported.isna().any(axis=1), 'Pair check'] = 'Incomplete pair; gap withheld'
    return pairs.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
