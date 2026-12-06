"""Scope a sector to one market

Which companies does Yahoo list in its UK technology sector view?

Set the sector key to technology and the region to GB rather than accepting the US default.
Read top_companies and retain its symbol index. Keep the first eight provider rows for this small lab.
Convert valid weights from fractions to percentages. Keep the provider’s row order and leave missing or invalid weights blank.

Change GB to US in fetch and run with --live. Does the same sector key return the same securities?

A region-scoped sector listing is a current provider view, not a historical membership file or a list of portfolio weights.

Theory
------
Read a company's regional sector weight as its slice of the whole sector in that region. A weight of
0.06 means six cents in every sector dollar, not six cents in every dollar held in the eight names
shown. Scaling just those eight to 100% changes the question. A company's slice can grow even if its
own value stands still, simply because the others shrink.

A fractional weight must be between 0 and 1, inclusive. A reported zero is 0%; missing values,
booleans, and out-of-range values are not weights. A numeric string such as 0.06 is read as a
fraction, not as a percentage string.
"""

import lab
import pandas as pd
import yfinance as yf


def fetch():
    companies = yf.Sector("technology", region="GB").top_companies
    return lab.check(companies).head(8).rename_axis("Symbol").reset_index()


def explore(frame):
    result = frame.reindex(columns=["Symbol", "name", "market weight"]).copy()
    weights = result.pop("market weight")
    # Do not turn True and False into 100% and 0%.
    fractions = pd.to_numeric(
        weights.mask(weights.map(pd.api.types.is_bool)), errors="coerce"
    )
    valid = fractions.between(0, 1)
    result["Market weight %"] = fractions.where(valid) * 100
    return result


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
