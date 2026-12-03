r"""Audit a stock split in price history

How does Yahoo represent NVIDIA’s split in June 2024?

Fetch a narrow event window with actions enabled and auto-adjust disabled.
Keep the split ratio next to the ordinary close rather than multiplying prices automatically.
Compare the supplied close change with a deliberately wrong second split adjustment. Zero in the action column denotes no recorded split on that row.

Locate the split row. Run the optional --case to compare the position value under two documented share bases. Can identical closes and split ratios imply different holder returns?

Yahoo ordinary closes can already reflect splits. The absence of an event inside a narrow window does not establish as-traded share units.

Theory
------
A split changes how many pieces you own, not how much of the business you own. One $100 share
becoming two $50 shares leaves you with $100. Some price histories have already rewritten
yesterday's $100 price as $50 per new share so you can compare like with like. In that history the
split can be real even if the two displayed closes are identical. Dividing yesterday's price by two
again would invent a gain.

If both supplied closes are $50 and the factor is 2-for-1, that mistake reports
\(\frac{50}{25}-1=+100\%\), not the observed 0%. The counterfactual is not a way to infer the
provider’s share basis from price movements. A missing or invalid action entry is not evidence of no
split.

The optional case keeps the same original holding of one share and the same 2-for-1 split
in three rows. With as-traded closes of $100 and $50 the position is worth $100 both times.
The same unchanged position can be recorded as $50 and $50 if the prior price and share
count are both stated in post-split units. But if $100 and $50 are already in post-split
units, the original one share was worth $200 and the two new shares are now worth $100.
The same visible $100-to-$50 price pair and ratio then imply a genuine 50% loss. Consult
the source's price-basis documentation; do not infer it from the size of the price move.

The optional synthetic cash case combines a 2-for-1 split with a separate
$2 dividend entitlement per new share. The split is already effective when
the holder establishes the entitlement. One old share bought at $100 becomes
two new shares worth $49 each. Keep the cash entitlement separate from
the marked shares:
\[
R_{\mathrm{holder}}=
\frac{2(49)+2(2)}{100}-1=2\%.
\]
The same result follows on a split-restated basis, with the previous close
quoted at $50 and the previous value measured in two new-share equivalents.
The share-price leg alone is −2%. Counting only one dividend entitlement
would instead report 0% and miss $2. The exercise values the gross cash
receivable at face value without reinvestment, tax or fees. It does not
presume payment has settled, or suggest adding the cash to a series whose
returns already include that distribution.

Run `uv run --offline --no-sync python examples/33_split_events.py --cash-basis-case`
to reconcile the ledger under both price bases.

"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history(actions=True)", "Split event and price context", 2)


def fetch():
    bars = yf.Ticker("NVDA").history(
        start="2024-06-06", end="2024-06-13", actions=True, auto_adjust=False
    )
    return lab.dated(lab.check(bars)[["Close", "Stock Splits"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    factor = pd.to_numeric(frame["Stock Splits"], errors="coerce")
    valid_action = factor.ge(0) & factor.lt(float("inf"))
    split = factor.gt(0) & valid_action
    change = lab.usable_prices(frame["Close"]).pct_change(fill_method=None)
    return frame.assign(
        **{
            "Split recorded": split.astype("boolean").where(valid_action),
            "Price move %": 100 * change,
            "Double-adjusted move % (wrong)": 100
            * ((1 + change) * factor.where(split) - 1),
        }
    )


def share_basis_case():
    """Reconcile a one-share position across a fictional 2-for-1 split, without cash flows."""
    old_shares, split_ratio = 1, 2
    event_shares, event_close = old_shares * split_ratio, 50
    rows = []
    for label, previous_close, restated in (
        ("As-traded, unchanged", 100, False),
        ("Restated, unchanged", 50, True),
        ("Restated, real loss", 100, True),
    ):
        previous_units = event_shares if restated else old_shares
        value_before = previous_close * previous_units
        value_after = event_close * event_shares
        rows.append(
            (
                label,
                previous_close,
                event_close,
                split_ratio,
                previous_units,
                event_shares,
                value_before,
                value_after,
                100 * (event_close / previous_close - 1),
                100 * (value_after / value_before - 1),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Price basis and outcome",
            "Previous close",
            "Event close",
            "Split ratio",
            "Previous shares in quoted units",
            "Event shares",
            "Value before",
            "Value after",
            "Price move %",
            "Holder return %",
        ],
    )


def cash_basis_case():
    """Reconcile a synthetic dividend entitlement stated in post-split shares."""
    old_shares, split_ratio = 1, 2
    new_shares = old_shares * split_ratio
    event_close, cash_per_new_share = 49, 2
    share_value = new_shares * event_close
    rows = []
    for label, prior_units, prior_close, entitlement_units in (
        ("As-traded close", old_shares, 100, new_shares),
        ("Split-restated close", new_shares, 50, new_shares),
        ("Old-share cash count (wrong)", old_shares, 100, old_shares),
        ("Omit entitled cash (price leg only)", new_shares, 50, 0),
    ):
        previous_value = prior_units * prior_close
        cash = entitlement_units * cash_per_new_share
        ending_value = share_value + cash
        rows.append(
            (
                label,
                prior_units,
                prior_close,
                previous_value,
                share_value,
                entitlement_units,
                cash,
                ending_value,
                100 * (ending_value / previous_value - 1),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Basis or diagnostic",
            "Previous shares in quoted units",
            "Previous close USD",
            "Previous value USD",
            "Ending share value USD",
            "Shares counted for dividend",
            "Cash entitlement counted USD",
            "Ending value counted USD",
            "Return %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(share_basis_case().to_string(index=False))
    elif sys.argv[1:] == ["--cash-basis-case"]:
        print(
            "Original synthetic data: 2-for-1 split, then a $2 gross entitlement per new share."
        )
        print(cash_basis_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
