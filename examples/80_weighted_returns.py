r"""Turn adjusted ETF closes into a portfolio return

If stocks rise and bonds fall on the same day, what happens to a dollar split between them?

Download SPY, TLT and GLD together. Select Adj Close by field, order the columns by ticker, and apply starting weights of 50%, 30% and 20% to adjacent simple returns.

Multiply every GLD price in a copy of the input by ten. Which outputs change? Then change only one GLD close.

These are hypothetical daily rebalanced returns before fees. Adjusted closes are not executable prices; do not add dividends a second time.

Theory
------
One dollar starts each interval as fifty cents of US equity, thirty cents of long Treasuries and twenty cents of gold. You buy exposure, not equal numbers of shares. If stocks rise 2%, bonds fall 1% and gold is flat, the dollar gains 0.7 cents.

For an adjusted price series, \(r_{i,t}=P_{i,t}/P_{i,t-1}-1\). Each sleeve contributes \(w_i r_{i,t}\) to the portfolio return. Return percentages describe the whole account; contribution columns are percentage points of that same return.

**Desk check: which weights earned the return?** In the example above, the stock sleeve ends at $0.51 out of $1.007, or 50.645%. Tomorrow's stock contribution uses 50% only if the desk sells the excess at the rebalance. A buy-and-hold account uses the drifted weight. Reconcile the two books before attributing a difference to stock selection.
"""

import lab
import modern_portfolio as m
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Turn adjusted ETF closes into a portfolio return",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    r = m.returns(frame)
    out = (100 * r * m.POLICY).add_suffix(" contribution pp")
    out["Portfolio %"] = out.sum(axis=1)
    return out.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
