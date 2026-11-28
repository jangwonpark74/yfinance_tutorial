"""Read a Korean stock and ETF in local units

How do you retain leading zeros, the .KS suffix and KRW units in a report?

Request Samsung Electronics and the KODEX 200 ETF as separate .KS listings.
Keep the exact Yahoo identifiers when converting the close panel to a long table.
Label the quoted currency and compare the latest date and price for each series.

Change the ETF to another independently verified Korean listing. What would converting the numeric part to an integer lose?

These are KRW price levels for two known listings, not USD returns. Suffixes and share classes are meaningful.

Theory
------
The natural key for a price here is (listing, session), not the company name or the number
printed before the exchange suffix. The unit is KRW for one share of the stock or one unit of
the fund. A cheaper fund unit does not mean a cheaper portfolio of companies: an issuer could
split every unit in two and halve the quoted price without changing the value held. Preserve
the identifier as text and use changes within each series to compare performance.
"""

import yfinance as yf
import lab

CAPABILITY = ("yf.download", "KRW close observations", 3)


def fetch():
    symbols = ["005930.KS", "069500.KS"]
    raw = yf.download(
        symbols,
        period="5d",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=symbols))


def explore(frame):
    return frame.melt(
        id_vars="Date", var_name="Yahoo symbol", value_name="Close KRW"
    ).sort_values(["Date", "Yahoo symbol"], ascending=[False, True])


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
