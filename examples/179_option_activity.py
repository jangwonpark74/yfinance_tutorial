r"""Separate trading volume from open interest

Can today’s trading volume exceed outstanding open interest?

Keep the same near-spot strike neighbourhood for calls and puts.
Reject duplicate contract keys, then sum volume and open interest by expiry and side, tracking the number of nonmissing fields.
Compare volume to open interest only for complete sides and a positive denominator.

Try a duplicate or a missing volume. Then run --interest-case: how many trades could have opened positions on both sides, even if volume and both open-interest snapshots are known?

Volume is turnover and open interest is a stock of contracts, often on a different refresh clock. Their ratio is not net buying or closing flow. Completeness checks apply to returned contracts; they cannot prove that no strike was omitted.

Theory
------
Imagine one existing option contract changing hands several times. Each transfer adds to trading
volume, but if an existing owner sells to a new owner, the number of contracts outstanding needn't
rise. That outstanding count is open interest. Volume can therefore exceed open interest without an
error.

To compare the whole group, add its contract volumes and divide by its total open interest.
Averaging the individual ratios would give a tiny strike as much weight as a busy one. Neither total
reveals which side initiated the trades.

Within this single-underlying slice, expiry, side and strike identify a
contract. Count it only once. An exact repeat and a conflicting repeat are
both ambiguous without separate evidence about which record is authoritative.
Reject the tape rather than deduplicating by row order or losing rows with a
missing expiry, side or strike in the aggregation. A nullable field is
not a valid key even if all other rows pass the checks.

Even perfectly matched dates do not identify the underlying trade mix. In the optional
single-contract case, 40 contracts trade while open interest rises from 100 to 110.
Trades with two opening sides add one, trades with two closing sides remove one,
and mixed trades do neither. Both 10 opening, 0 closing, 30 mixed and 25 opening,
15 closing, 0 mixed reconcile to the same observations. Here the opening counts
refer to trades with both sides opening, not buyer-initiated order flow.
Let \(V\) be volume, \(\Delta I\) the open-interest change and \(B\) the
number of both-open trades. Since both-close trades number \(B-\Delta I\)
and mixed trades number \(V-2B+\Delta I\), the feasible integer bounds are
\[\max(\Delta I,0)\leq B\leq\left\lfloor\frac{V+\Delta I}{2}\right\rfloor.\]
If \(|\Delta I|>V\), no trade-only mix can reconcile the observations.
This identity excludes exercises, expirations and adjustments and is not
a way to reconstruct flows from a yfinance snapshot.
"""

import sys

import lab
import pandas as pd
import yfinance as yf
from chain_input import near_strikes

CAPABILITY = ("option_chain + aggregation", "Volume vs open interest", 2)
KEY = ["Expiry", "Side", "strike"]


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    if not set(KEY).issubset(frame.columns):
        raise ValueError("need expiry, side and strike to identify each contract")
    strike = pd.to_numeric(frame["strike"], errors="coerce")
    valid = (
        lab.valid_session_dates(frame["Expiry"])
        & frame["Side"].isin(["call", "put"])
        & strike.gt(0)
        & strike.lt(float("inf"))
    )
    if not valid.fillna(False).all():
        raise ValueError("invalid expiry, side or strike; cannot identify contract")
    normalized_keys = frame[KEY].assign(strike=strike)
    if normalized_keys.duplicated().any():
        raise ValueError("duplicate contract key (expiry, side, strike)")
    rows = []
    for (expiry, side), g in frame.groupby(["Expiry", "Side"]):
        g = lab.whole_counts(g[["volume", "openInterest"]])
        n = len(g)
        volume = g["volume"].sum(min_count=n)
        oi = g["openInterest"].sum(min_count=n)
        rows.append(
            {
                "Expiry": expiry,
                "Side": side,
                "Contracts": n,
                "Volume fields": g["volume"].count(),
                "OI fields": g["openInterest"].count(),
                "Volume": volume,
                "Open interest": oi,
                "Volume / OI": volume / oi if oi > 0 else None,
            }
        )
    return pd.DataFrame(rows)


def interest_case():
    """Show extreme feasible trade mixes for one synthetic series and matched snapshots."""
    before, after, volume = 100, 110, 40
    change = after - before
    least = max(change, 0)
    most = (volume + change) // 2
    rows = []
    for label, both_open in [("Fewest both-open", least), ("Most both-open", most)]:
        both_close = both_open - change
        mixed = volume - both_open - both_close
        rows.append(
            (
                label,
                both_open,
                both_close,
                mixed,
                both_open + both_close + mixed,
                before,
                before + both_open - both_close,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Scenario",
            "Both open",
            "Both close",
            "Mixed",
            "Volume",
            "Start OI",
            "End OI",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--interest-case"]:
        print(interest_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
