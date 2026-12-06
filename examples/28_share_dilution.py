r"""Distinguish basic and diluted share counts

How many additional weighted-average shares enter diluted EPS?

Read BasicAverageShares and DilutedAverageShares for each reporting year.
Subtract basic from diluted weighted-average shares and convert to millions.
Compare the share-count increment with the EPS reduction that the denominator alone would imply at fixed positive earnings.

Set basic shares to 100 million and diluted shares to 125 million. Reconcile the 25% share increment to the 20% reduction in EPS with fixed earnings. Then run --convertible-case: why do the same extra shares count in one case but not another?

Weighted-average shares are not period-end shares outstanding. Potentially anti-dilutive instruments may be excluded.

Theory
------
Imagine sharing the same $100 million of profit among more shares. Divided among 100 million shares
it is $1 each; divided among 125 million it is $0.80. A quarter more shares means a fifth less
earnings per share (EPS), not a quarter less. The counts here are averages weighted by how long
shares were outstanding, not a count taken on the last day of the year.

In the constant-earnings sensitivity, the EPS reduction fraction is one minus basic divided by
diluted, \(1-\frac{N_{\mathrm{basic}}}{N_{\mathrm{diluted}}}\). The reported EPS calculation can use
a different earnings numerator. These columns isolate denominator sensitivity; they do not
reconstruct actual diluted EPS.

The separate fictional convertible case holds the added shares at 25 million.
Assume one instrument outstanding all year, no other adjustments, and that all
earnings are from continuing operations attributable to ordinary shareholders.
Let \(E\) be those earnings after interest, \(I\) the after-tax interest saved
on assumed conversion, \(N\) the basic shares and \(Q\) the added shares:
\[
\mathrm{EPS}_{\mathrm{basic}}=\frac{E}{N},\qquad
\mathrm{EPS}_{\mathrm{if\ converted}}=\frac{E+I}{N+Q}.
\]
The candidate is lower than basic EPS exactly when \(IN<EQ\). Compare
unrounded values before choosing the denominator. At $100 million of earnings, a $10 million add-back reduces EPS to $0.88, but
a $30 million add-back raises it to $1.04. The latter candidate stays out of
diluted EPS. The $25 million break-even add-back leaves EPS unchanged. With a
$100 million loss and a $10 million add-back, conversion would reduce the loss
per share from $1.00 to $0.72 and is also excluded. This simplified inclusion
test illustrates IAS 33 paragraphs 32–34 and 41–43; it does not infer MSFT’s
contract terms, apply its accounting policies or issue any shares.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_income_stmt", "Dilutive share increment", 2)


def fetch():
    table = yf.Ticker("MSFT").get_income_stmt(freq="yearly")
    values = (
        lab.check(table)
        .reindex(["BasicAverageShares", "DilutedAverageShares"])
        .T.sort_index()
    )
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    basic = lab.usable_prices(data["BasicAverageShares"])
    diluted = lab.usable_prices(data["DilutedAverageShares"])
    available = basic.notna() & diluted.notna()
    inverted = available & diluted.lt(basic)
    extra = (diluted - basic).where(available & ~inverted)
    status = pd.Series("Comparable counts", index=data.index)
    status = status.mask(~available, "Unavailable: missing or invalid count")
    status = status.mask(inverted, "Review diluted below basic")
    return (
        data.index.to_frame(name="Fiscal end")
        .assign(
            **{
                "Basic shares mn": basic / 1e6,
                "Diluted shares mn": diluted / 1e6,
                "Extra shares mn": extra / 1e6,
                "Increment %": 100 * extra / basic,
                "Fixed-earnings EPS reduction %": 100 * extra / diluted,
                "Count status": status,
            }
        )
        .reset_index(drop=True)
    )


def convertible_case():
    """Single-instrument illustration; amounts and share counts are in millions."""
    shares, additional = 100, 25
    rows = []
    for label, earnings, addback in (
        ("Lower add-back", 100, 10),
        ("Break-even add-back", 100, 25),
        ("Higher add-back", 100, 30),
        ("Loss", -100, 10),
    ):
        basic = earnings / shares
        candidate = (earnings + addback) / (shares + additional)
        # Compare exact integer products before dividing or rounding EPS.
        include = addback * shares < earnings * additional
        rows.append(
            (
                label,
                earnings,
                addback,
                shares,
                additional,
                basic,
                candidate,
                include,
                candidate if include else basic,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Earnings USD mn",
            "After-tax add-back USD mn",
            "Basic shares mn",
            "Potential shares mn",
            "Basic EPS USD",
            "If-converted EPS USD",
            "Include?",
            "Illustrative diluted EPS USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--convertible-case"]:
        print(convertible_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
