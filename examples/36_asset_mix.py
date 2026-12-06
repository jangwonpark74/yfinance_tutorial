"""Read a fund’s asset mix

How much of SPY is reported as equities, cash or other assets?

Retrieve the fund’s asset_classes mapping rather than inferring allocation from its name.
Turn valid reported fractions into percentages without renormalizing the disclosed values.
Sort largest first and inspect small or zero positions alongside the dominant allocation.

Try a bond ETF. Which categories change and does the reported total equal exactly 100%? Run --lookthrough-case to convert a sector share of the equity sleeve into a share of the whole fund.

Keep reported zero distinct from unknown. The provider’s values need not add to 100%; do not assume the remaining weight is cash.

Theory
------
Imagine accounting for a dollar invested in a fund. If the disclosed classes are 70 cents of stocks
and 20 cents of bonds, you can explain 90 cents. Don't stretch those rows to fill the dollar or call
the missing ten cents cash. Even a complete class breakdown won't tell you which stock sectors the
fund owns or how much its bonds would lose if rates rose.

Convert finite numeric fractions only: booleans and unusable text do not measure an exposure. Keep a
signed provider value as reported, but check the provider’s definition before treating it as a
long-only allocation.

In the fictional look-through case, technology is 30% of each fund's equity
sleeve, but stocks are 70% of one fund and 40% of another. The two funds
therefore have 21% and 12% of total NAV in technology equities. These are
nested weights: multiply a sector share whose denominator is the equity sleeve
by the equity share of the whole fund. Never multiply a sector weight already
quoted as a share of total NAV. An unknown sleeve or sector share leaves
the result unknown in this example; no uncovered weight is assigned to cash.
Use matching dates and consistent treatment of overlapping holdings and
derivatives when applying this to actual portfolios.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("funds_data.asset_classes", "Reported asset allocation", 2)


def fetch():
    weights = yf.Ticker("SPY").funds_data.asset_classes
    return (
        pd.Series(weights, dtype=object)
        .rename_axis("Asset class")
        .reset_index(name="Weight")
    )


def explore(frame):
    result = frame.copy()
    raw_weight = result.pop("Weight")
    fractions = pd.to_numeric(
        raw_weight.mask(raw_weight.map(pd.api.types.is_bool)), errors="coerce"
    )
    percent = fractions.astype(float) * 100
    result["Weight %"] = percent.where(np.isfinite(percent))
    return result.sort_values("Weight %", ascending=False)


def lookthrough_case():
    """Fictional equity-sector weights with the denominator stated explicitly."""
    rows = pd.DataFrame(
        {
            "Fund": ["Equity-heavy", "Bond-heavy", "Undisclosed sleeve"],
            "Equities / NAV %": [70.0, 40.0, None],
            "Technology / equities %": [30.0, 30.0, 30.0],
        }
    )
    return rows.assign(
        **{
            "Technology equities / NAV %": rows["Equities / NAV %"]
            * rows["Technology / equities %"]
            / 100,
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--lookthrough-case"]:
        print(
            lookthrough_case().to_string(
                index=False, na_rep="Unknown", float_format="{:.2f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
