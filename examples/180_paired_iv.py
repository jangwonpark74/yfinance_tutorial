"""Compare put and call IV at matched strikes

Does the vendor report the same volatility for a call and put at the same strike?

Validate each contract’s expiry, strike and side. Normalize strikes numerically and reject repeated keys before pairing.
Pivot to pair calls and puts only at identical expiry and strike. Treat a nonpositive quoted IV as unavailable.
Retain positive reported IVs in percent. Withhold the gap if either leg is missing or at most 0.001%: a tiny value warrants inspection, not a pricing conclusion.

Compare the paired gap across adjacent strikes. Try striking out one leg, then try a second row for the same expiry, side and strike written in a different numeric format.

Provider IV is model-derived; stale prices, tiny placeholder values and wide spreads can distort the comparison. This is not an arbitrage signal.

Theory
------
An option's implied volatility (IV) is a price translated into a model's volatility units, not a
return someone earned. Compare a call and a put with the same strike and expiration so that neither
the reference price nor the time remaining changes. A 28% put IV minus a 25% call IV is a gap of
three volatility points. Different quote times, model choices or an unreliable near-zero IV can all
produce a gap. It does not by itself identify a risk-free trade.

The comparison is only defined after the key is unambiguous. Numeric 100 and text
100.00 are the same strike; they should match across sides. But two call rows with
those labels and the same expiry are duplicates, not separate contracts. Reject the
input rather than averaging their IV or picking the first row. This key assumes
one underlying and a common deliverable; the example does not merge special
deliverables or other contract roots into the same key.

An expiry can arrive with no rows for one side of the chain. Keep the
reported IV on the other side, but leave the gap blank. An empty put
table does not make put IV zero or prove that puts are not listed.
If neither side has any rows, there is nothing to compare.
A status flag is neither a strike nor an IV quote. A flagged strike cannot
identify a contract; a flagged IV leaves only the other leg visible.
"""

import lab
import yfinance as yf
from chain_input import iv_percentages, near_strikes, numeric_field

CAPABILITY = ("option_chain + pivot", "Same-strike put/call IV gap", 2)


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0], allow_empty_side=True)


def explore(frame):
    strike = numeric_field(frame["strike"])
    keys_ok = (
        lab.valid_session_dates(frame["Expiry"])
        & strike.gt(0)
        & strike.lt(float("inf"))
        & frame["Side"].isin(["call", "put"])
    )
    if not keys_ok.fillna(False).all():
        raise ValueError("invalid expiry, side or strike; cannot pair contract")
    keyed = frame.assign(strike=strike)
    if keyed.duplicated(["Expiry", "strike", "Side"]).any():
        raise ValueError("duplicate contract key after strike normalization")
    raw = keyed.pivot(
        index=["Expiry", "strike"], columns="Side", values="impliedVolatility"
    ).reindex(columns=["call", "put"])
    reported, screened = iv_percentages(raw)
    pairs = reported.rename(columns={"call": "Call IV %", "put": "Put IV %"})
    pairs["Put minus call pp"] = screened["put"] - screened["call"]
    pairs["Pair check"] = "Above near-zero screen"
    pairs.loc[screened.isna().any(axis=1), "Pair check"] = "Near-zero IV; gap withheld"
    pairs.loc[reported.isna().any(axis=1), "Pair check"] = (
        "Incomplete pair; gap withheld"
    )
    return pairs.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
