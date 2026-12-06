r"""Buy strength above a prior price channel

When does a trend-following rule buy the move that a contrarian rule might fade?

Use the highest high from the previous 20 sessions as a fixed hurdle. Enter only when today’s ordinary close is strictly above it. The comparison excludes today’s high.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --channel-case to compare the two channel calculations. Run --auction-case to see how one missing bar can move an order to the wrong auction.

This is a one-session breakout test, not the original multi-day Turtle system. An overnight jump before entry is not earned.

Theory
------
Draw the ceiling before today's trading: it is the highest high in the previous 20 sessions. The
rule asks whether today's close finished strictly above that ceiling. A brief trade above it isn't
enough if the price falls back by the close. Including today's high in the ceiling would make the
test impossible on a valid bar, because today's close can't be above today's high.

Only the close confirms the signal. The test is whether strength continues from the next open to the
next close, not whether a buyer could have captured the breakout that first drew attention to it.

For ordinary highs \(H_i\) and close \(C_t\), the intended threshold is
\(U_t=\max(H_{t-20},\ldots,H_{t-1})\). If an implementation omits the
one-bar shift, the threshold instead includes \(H_t\):
\[
C_t\le H_t\le \max(H_{t-19},\ldots,H_t).
\]
The strict close-above test then cannot pass. This is self-inclusion
at the decision close, not a forecast that uses tomorrow's prices.

In the fictional exercise, the earlier ceiling is $100 and today reaches
$105 in each branch. A $99 close fails despite the intraday excursion;
a $100 close is only a tie; and a $103 close confirms. All three fail
the unshifted comparison against $105. The table audits signals only:
it does not assume anyone bought at $100 or earned the move into $103.

In the separate auction case, Wednesday's fictional breakout fixes a $105.06
opening limit. Thursday June 19, 2025 was a NYSE holiday. Friday is the next
scheduled session and opens at $106, so the order expires. If Friday's bar
vanishes, the default next-observed replay can instead match Monday's $104
open and show a $559.835 profit from an order that should have expired.

For local research, all fixed-rule labs (136–150) accept an optional
expected_sessions list in explore. Supply it independently of the bar file
and include every session in the input span, including the lookback period. The replay
rejects missing or unscheduled bars before computing signals or shifting
orders. A scheduled holiday is not a missing bar. The check does not fetch a
calendar or certify any fill. The dates use the NYSE Group holiday calendar;
all prices and fills in the case are fictional.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + channel breakout", "SPY rule readings and trade ledger", 3)
SCORE = "Breakout margin %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    ceiling = b.High.shift().rolling(20).max()
    margin = 100 * (b.Close / ceiling - 1)
    return sr.signal(margin > 0, **{SCORE: margin, "Prior ceiling USD": ceiling})


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def channel_case():
    """Vary only the fictional close against the same high and prior history."""
    rows = []
    for case, close in (
        ("Closes below", 99),
        ("Closes at ceiling", 100),
        ("Closes above", 103),
    ):
        bars = pd.DataFrame({"High": [100] * 20 + [105], "Close": [98] * 20 + [close]})
        signal = decide(bars).iloc[-1]
        unshifted = bars.High.rolling(20).max().iloc[-1]
        rows.append(
            (
                case,
                bars.High.iloc[-1],
                close,
                signal["Prior ceiling USD"],
                unshifted,
                signal["Rule state"],
                close > unshifted,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Today's high USD",
            "Today's close USD",
            "Prior ceiling USD",
            "Inclusive ceiling USD",
            "Prior-only rule",
            "Inclusive strict pass",
        ],
    )


def auction_fixture():
    """Fictional prices on a declared schedule that excludes two NYSE holidays."""
    weekdays = pd.bdate_range("2025-05-20", "2025-06-23").strftime("%Y-%m-%d")
    sessions = weekdays.drop(["2025-05-26", "2025-06-19"]).tolist()
    bars = pd.DataFrame(
        {"Open": 98.0, "High": 100.0, "Low": 97.0, "Close": 98.0},
        index=pd.Index(sessions, name="Date"),
    )
    bars.loc["2025-06-18"] = [99, 105, 97, 103]
    bars.loc["2025-06-20"] = [106, 107, 101, 102]
    bars.loc["2025-06-23"] = [104, 111, 103, 110]
    frame = bars.reset_index().assign(Ticker="DEMO", Volume=1000)
    frame["Adj Close"] = frame["Close"]
    return frame, sessions


def auction_case():
    """Trace the same Wednesday signal with and without Friday's observed bar."""
    frame, sessions = auction_fixture()
    missing = frame.loc[frame.Date.ne("2025-06-20")]
    rows = []
    for name, tape, schedule in (
        ("Complete, schedule checked", frame, sessions),
        ("Missing Friday, no schedule", missing, None),
        ("Missing Friday, schedule checked", missing, sessions),
    ):
        try:
            ledger = explore(tape, expected_sessions=schedule)
        except ValueError as error:
            rows.append((name, "2025-06-20", None, None, None, None, str(error)))
        else:
            ticket = ledger.loc[ledger["Signal date"].eq("2025-06-18")].iloc[0]
            rows.append(
                (
                    name,
                    "2025-06-20",
                    ticket["Trade date"],
                    ticket["Limit USD"],
                    ticket["Shares"],
                    ticket["Net USD"],
                    "Replayed",
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Intended date",
            "Replayed date",
            "Limit USD",
            "Shares",
            "Net USD",
            "Date check",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--channel-case"]:
        print("Original synthetic teaching data | signal checks only, no modeled fills")
        print(channel_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--auction-case"]:
        print("Original synthetic prices | June 19 was closed; June 20 was scheduled")
        print(
            auction_case().to_string(
                index=False, na_rep="Not replayed", float_format="{:.3f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
