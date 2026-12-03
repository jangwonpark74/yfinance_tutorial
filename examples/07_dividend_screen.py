r"""Build a dividend screen

How do you ask Yahoo for five matching stocks instead of downloading hundreds?

Build a region-equals-US condition and a trailing-dividend-per-share-greater-than-zero condition. Join them with AND.
Submit the query with size=5. Take selected fields from each returned quote, rather than assuming every quote has a name.
Inspect the matching symbols and exchanges. These are five returned matches, not the five highest-yield stocks.

Raise the dividend-per-share threshold and rerun live. Why does filtering on cash per share differ from filtering on yield?

A trailing payment is not a promise of a future dividend. A missing response is not evidence that no companies pay dividends.

Theory
------
A dividend screen asks “Did it pay?” A yield calculation asks “How much did it pay for each dollar
the shares cost?” A $10 share that paid $0.50 and a $100 share that paid $1 both pass the screen.
The first paid less per share but more per dollar invested: 5% versus 1%. The first five matches
need not have the highest yields, and neither past payment promises another.

**Worked case: rank before limiting.** Run `--ranking-case` with seven synthetic quotes
from a declared universe, all in USD at the same observation cutoff. Six pass the
positive trailing-cash test. A mock provider page returns only the first five
matches in input order. It omits F, whose trailing cash yield of 6% ranks first
among the five eligible quotes with usable prices.

\[
y_i=\frac{D_i^{\mathrm{TTM}}}{P_i},\qquad P_i>0.
\]

\(D_i^{\mathrm{TTM}}\) is trailing cash paid per share, on the same share basis
as the price \(P_i\). B passes the cash filter but has no price, so its yield
and rank are unknown. G has no dividend observation; it is not a zero payer.
Sort the eligible, priceable names before limiting, and report coverage. This
fixture does not specify Yahoo's sort order or prove a complete vendor universe.
Even within a complete snapshot, trailing yield is neither a forward payout
estimate nor a historical point-in-time screen.
"""

import sys

import lab
import pandas as pd
import yfinance as yf


def fetch():
    Q = yf.EquityQuery
    query = Q(
        "and",
        [Q("eq", ["region", "us"]), Q("gt", ["dividendpershare.lasttwelvemonths", 0])],
    )
    quotes = yf.screen(query, size=5)["quotes"]
    return pd.DataFrame(quotes).reindex(columns=["symbol", "shortName", "exchange"])


def explore(frame):
    return frame.rename(
        columns={"symbol": "Symbol", "shortName": "Name", "exchange": "Exchange"}
    )


def ranking_case():
    rows = pd.DataFrame(
        {
            "Symbol": list("ABCDEFG"),
            "Price USD": [100, None, 20, 50, 50, 10, 10],
            "Trailing cash USD": [1, 1, 0.2, 1.5, 1, 0.6, None],
        }
    )
    cash, price = rows["Trailing cash USD"], rows["Price USD"]
    eligible = cash.gt(0)
    rows["Cash filter"] = eligible.map({True: "Pass", False: "Does not pass"})
    rows.loc[cash.isna(), "Cash filter"] = "Unknown"
    rows["In mock page"] = rows.index.isin(rows[eligible].head(5).index)
    rows["Trailing yield %"] = (100 * cash / price.where(price.gt(0))).where(eligible)
    ranked = rows.dropna(subset=["Trailing yield %"]).sort_values(
        ["Trailing yield %", "Symbol"], ascending=[False, True]
    )
    rows["Yield order"] = pd.Series(
        range(1, len(ranked) + 1), index=ranked.index, dtype="Int64"
    )
    return rows


if __name__ == "__main__":
    if sys.argv[1:] == ["--ranking-case"]:
        print(
            "Original synthetic data: compare a mock five-match page with the full fixture."
        )
        print(
            ranking_case().to_string(
                index=False, float_format=lambda value: f"{value:.2f}", na_rep="Unknown"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
