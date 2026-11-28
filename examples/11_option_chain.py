"""Inspect an option-chain snapshot

Which call strikes sit closest to the underlying quote, and do they have a usable spread?

List SPY expirations, select the first available expiry and request its option chain. Read the underlying quote from the same response.
Take the five call strikes nearest that quote. Keep the contract identifier, expiry, bid, ask and reported implied volatility.
Calculate a midpoint only for positive, non-crossed quotes. Show provider implied volatility as a percentage, not as a historical volatility estimate.

Compare bid, ask and midpoint. Which columns would stop you from mistaking this snapshot for an executable trading price?

A contract can have stale or missing quotes. Its midpoint is not an execution price, and one chain snapshot cannot tell you what the option was worth on earlier dates.

Theory
------
The midpoint is a valuation convention between two sides of a quote. Hypothetical bid/ask
pairs of $1/$3 and $1.90/$2.10 both give a $2 midpoint, yet an immediate buyer faces very
different asks. A mid by itself says little about executable cost. Implied volatility is a
separate model input inferred from a premium: a valid midpoint does not by itself validate
the provider’s IV for that strike.
"""

import yfinance as yf
import lab
from chain_input import iv_percentages


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    chain = stock.option_chain(expiries[0])
    spot = (chain.underlying or {}).get("regularMarketPrice")
    if not spot or not 0 < spot < float("inf"):
        raise ValueError("missing underlying quote")
    calls = lab.check(chain.calls)
    nearest = (calls["strike"] - spot).abs().nsmallest(5).index
    fields = ["contractSymbol", "strike", "bid", "ask", "impliedVolatility"]
    return calls.loc[nearest, fields].assign(Expiry=expiries[0], Spot=spot)


def explore(frame):
    valid = frame["bid"].gt(0) & frame["ask"].ge(frame["bid"]) & frame["ask"].lt(float("inf"))
    frame["Mid USD"] = ((frame["bid"] + frame["ask"]) / 2).where(valid)
    frame["Quoted IV %"], frame["Screened IV %"] = iv_percentages(frame.pop("impliedVolatility"))
    return frame.sort_values("strike")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
