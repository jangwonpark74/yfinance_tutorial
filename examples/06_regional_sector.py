"""Scope a sector to one market

Which companies does Yahoo list in its UK technology sector view?

Set the sector key to technology and the region to GB rather than accepting the US default.
Read top_companies and retain its symbol index. Keep the first eight provider rows for this small lab.
Turn fractional market weight into a labelled percentage. Missing names or ratings stay missing.

Change GB to US in fetch and run with --live. Does the same sector key return the same securities?

A region-scoped sector listing is a current provider view, not a historical membership file or a list of portfolio weights.
"""

import yfinance as yf
import lab


def fetch():
    companies = yf.Sector("technology", region="GB").top_companies
    return lab.check(companies).head(8).rename_axis("Symbol").reset_index()


def explore(frame):
    result = frame.reindex(columns=["Symbol", "name", "market weight"]).copy()
    result["Market weight %"] = result.pop("market weight") * 100
    return result


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
