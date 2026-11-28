"""Which holding pays for the portfolio’s worst days?

A bond fund has losses of its own. Does it add to or absorb losses on the days a 60% SPY / 40% TLT portfolio suffers most?

Stand at the close before the first observed 2024 session. Use 125 previous paired returns and rank days by portfolio loss, not by either ETF alone.
Average each sleeve’s loss across the same worst 5% of scenario mass. Multiply by its capital weight, then compare with selecting each sleeve’s worst days separately.

Add the two Component ES pp entries. Now add the Weighted standalone pp entries. Which sum recovers portfolio expected shortfall? Why might a positive-weight holding have a negative contribution?

These are fixed one-session exposures before costs, not the drifted weights of a buy-and-hold account. A short window leaves only a few observations in the tail; it cannot represent every possible crisis.

Theory
------
Order scenarios by total portfolio loss before looking inside either sleeve. At 5% of 125
sessions the tail contains 6.25 days of probability mass. With distinct losses that means six
whole observations and one quarter of the seventh; ties share the remaining mass. Apply those
same normalized weights to both sleeves, then multiply by their capital weights. The
contributions must sum to portfolio expected shortfall because averaging and adding the
sleeve losses commute once the tail dates are fixed.

For example, on a portfolio-tail day when stocks lose 8% and bonds gain 2%, a 60/40 mix loses
4%: +4.8 points of stock loss and −0.8 points of bond loss. A bond can offset portfolio tail
risk even though its own worst days show a loss. Selecting its worst days separately breaks
that reconciliation.
"""
import lab
import quant_input as q
import tail_risk as risk

CAPABILITY = ('yf.download + historical ES attribution', 'Asset contributions on common portfolio tail dates', 3)


def fetch():
    return q.adjusted('SPY', 'TLT')


def attribute(losses):
    var, es, mass = risk.empirical_tail(losses @ risk.WEIGHTS)
    conditional = losses.T @ mass  # average signed loss per sleeve on PORTFOLIO tail days
    standalone = losses.apply(lambda asset: risk.empirical_tail(asset)[1])
    return q.by_asset({'Weight %': 100 * risk.WEIGHTS, 'Loss in portfolio tail %': conditional,
                       'Component ES pp': risk.WEIGHTS * conditional,
                       'Weighted standalone pp': risk.WEIGHTS * standalone,
                       'Portfolio VaR %': var, 'Portfolio ES %': es})


def explore(frame):
    losses = risk.asset_losses(frame)
    first = risk.evaluation_dates(losses.index)[0]
    history = losses.iloc[first - risk.WINDOW:first]
    return attribute(history).assign(**{'Window start': history.index[0], 'As of': history.index[-1],
                                        'Outcome date': losses.index[first], 'Scenarios': len(history),
                                        'Tail mass (days)': len(history) * risk.ALPHA})


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
