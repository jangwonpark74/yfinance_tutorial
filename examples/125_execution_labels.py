r"""Build the return a next-open order could earn

SPY can show a positive adjusted close-to-close return while someone who buys at the open loses money. Which return should a daytime trading model learn?

Download ordinary and adjusted prices side by side. Select SPY by the named Ticker level, not by the position of a column.
Stand at one signal close. For the next observed session, separate the adjusted overnight move from the ordinary open-to-close move. Compound the two gross factors to recover the adjusted close-to-close return.

Find a pair of legs with different signs. Use the two ordinary execution prices to check what a one-share opening buyer would earn before fees. Run --basis-case to rebase the adjusted prices, or --label-date-case to see how a missing bar changes both targets.

An adjusted open is a comparison value, not a quoted fill. The opening buyer does not earn the preceding overnight move. Revised bars are not a point-in-time tape.

Theory
------
Suppose a fund closes at $100 and next opens and closes at $105, with no change in the adjustment
for distributions or splits. An overnight holder gained 5% (500 basis points); a buyer at $105 made
nothing before fees. A close-to-close forecast and an open-to-close trade therefore need different
return labels.

To split the holder's return on a consistent basis, multiply the next ordinary open by that day's
adjusted close divided by its ordinary close. This puts the opening value on the adjusted scale.
Multiplying the adjusted overnight growth factor by the ordinary close/open factor then gives the
adjusted close-to-close factor. That constructed open helps reconcile returns; it wasn't a price
available to trade.

Let \(A_t\) be the adjusted close and \(C_t,O_t\) the ordinary close and open.
On the trade date \(t\), use \(O_t^{\mathrm{adj}}=O_t A_t/C_t\). The factors reconcile as
\[
\frac{O_t^{\mathrm{adj}}}{A_{t-1}}\frac{C_t}{O_t}=\frac{A_t}{A_{t-1}}.
\]
Multiplying every adjusted close by the same positive constant changes the adjusted
price scale but cancels out of both adjusted ratios. It cannot change the ordinary
prices or the intraday buyer's return. The synthetic basis case shows the same
408.163 bp adjusted overnight move and −196.078 bp session move under both scales.
The shortcut \(O_t/A_{t-1}\) mixes bases and changes from 408.163 to 3010.204 bp
after rebasing. It only agrees in the first row because the ordinary and adjusted
prices happen to use the same scale on the trade date.

In the fictional date case, Monday closes at $100. Tuesday is scheduled:
it opens at $101 and closes at $99, giving a −100 bp close-to-close target
and about −198 bp open-to-close. If Tuesday disappears, next-observed mode
uses Wednesday's $103 open and $104 close instead. The apparent targets
become +400 bp and about +97 bp. The first now spans two scheduled sessions;
the second is still one session, but it is the wrong one.

Pass expected_sessions to explore in Labs 125, 130 and 137 when you have an
independent date list covering the full input, including any warm-up
history. The check refuses missing or extra bars before forming labels,
fitting, or simulating orders. It checks dates, not the prices or their
point-in-time provenance; no calendar is fetched.
"""

import sys

import holding_period as hp
import lab
import pandas as pd
import yfinance as yf

CAPABILITY = (
    "yf.download + named Ticker level",
    "Dated overnight and tradable-session labels",
    3,
)


def fetch():
    raw = yf.download(
        "SPY",
        start="2024-12-18",
        end="2025-01-09",
        interval="1d",
        auto_adjust=False,
        group_by="column",
        multi_level_index=True,
        threads=False,
        progress=False,
    )
    return lab.dated(lab.check(raw).xs("SPY", axis=1, level="Ticker")[hp.PRICES])


def explore(frame, *, expected_sessions=None):
    legs = hp.panel(frame, expected_sessions=expected_sessions)[
        [
            "Trade date",
            "Signal close USD",
            "Open USD",
            "Close USD",
            "Adjusted overnight bp",
            "Session bp",
            "Next adjusted bp",
        ]
    ].copy()
    overnight = 1 + legs["Adjusted overnight bp"] / 10000
    session = 1 + legs["Session bp"] / 10000
    legs["Rebuilt bp"] = 10000 * (overnight * session - 1)
    return legs.reset_index()


def basis_case():
    """Same fictional fills, two equivalent adjusted-close scales."""
    bars = pd.DataFrame(
        {
            "Date": ["2025-01-02", "2025-01-03"],
            "Open": [100.0, 102.0],
            "Close": [100.0, 100.0],
            "Adj Close": [98.0, 100.0],
        }
    )
    rows = []
    for scale in (1.0, 0.8):
        tape = bars.assign(**{"Adj Close": bars["Adj Close"] * scale})
        leg = explore(tape).iloc[0]
        wrong_gap = 10000 * (leg["Open USD"] / tape["Adj Close"].iloc[0] - 1)
        rows.append(
            {
                "Adjusted scale": scale,
                "Adjusted overnight bp": leg["Adjusted overnight bp"],
                "Session bp": leg["Session bp"],
                "Rebuilt bp": leg["Rebuilt bp"],
                "Mixed-basis gap bp (wrong)": wrong_gap,
            }
        )
    return pd.DataFrame(rows)


def label_date_fixture():
    """Original prices on three declared consecutive sessions."""
    sessions = ["2025-01-06", "2025-01-07", "2025-01-08"]
    frame = pd.DataFrame(
        {
            "Date": sessions,
            "Open": [100.0, 101.0, 103.0],
            "Close": [100.0, 99.0, 104.0],
            "Adj Close": [100.0, 99.0, 104.0],
        }
    )
    return frame, sessions


def label_date_case():
    """Compare Monday's labels on complete and incomplete versions of one tape."""
    frame, sessions = label_date_fixture()
    missing_tuesday = frame.loc[frame.Date.ne(sessions[1])]
    fields = ["Trade date", "Adjusted overnight bp", "Session bp", "Next adjusted bp"]
    complete = explore(frame, expected_sessions=sessions).iloc[0]
    observed = explore(missing_tuesday).iloc[0]
    try:
        explore(missing_tuesday, expected_sessions=sessions)
    except ValueError as error:
        strict = str(error)
    else:
        raise AssertionError("strict check accepted the missing Tuesday")
    return (
        pd.DataFrame(
            [complete[fields], observed[fields]], index=["Complete", "Missing Tuesday"]
        ),
        strict,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--basis-case"]:
        print(
            "Original synthetic teaching data | same ordinary prices and economic returns"
        )
        print(basis_case().to_string(index=False, float_format="{:.3f}".format))
    elif sys.argv[1:] == ["--label-date-case"]:
        report, refusal = label_date_case()
        print(
            "Original synthetic prices | two possible labels for the same Monday close"
        )
        print(report.to_string(float_format="{:.3f}".format))
        print(f"Strict check: {refusal}")
    else:
        lab.run(__file__, fetch, explore)
