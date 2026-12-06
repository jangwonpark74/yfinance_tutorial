r"""Is SPY option volatility above or below recent realized volatility?

A trader calls a one-month option expensive because SPY has barely moved this week. Does the comparison survive a longer lookback, and is either number the price of a trade?

Select the listed expiry closest to 30 calendar days within a 14–45 day band. At the strike nearest spot, compare the call and put IV only if both have usable quotes and pass the near-zero IV screen.
Calculate annualized close-to-close realized volatility (RV) over 10 and 20 returns strictly before the underlying quote’s New York session. Compare both with the same forward-looking implied volatility (IV).
Stress a long straddle at two hypothetical expiry prices, one RV-sized move on either side of spot. Pay the quoted asks plus two $0.65 entry fees; assume no other costs.

In a copy of the input, change the oldest closing price. Predict which RV window changes. Next, set only the ATM put IV to 0.00001: can the desk still report a two-sided IV comparison? Pass an independent expected_sessions list to explore and remove one older close row without changing that list.

The IV is a two-contract proxy, not VIX. Trailing SPY price volatility is not the subsequent realized volatility to expiry. Neither the volatility gap nor the difference in variances is an option return, an observed variance risk premium or an instruction to sell.

Theory
------
Think of two ways to arrive at a volatility number. One looks at what people are paying for options
and works backward through a pricing model. That is implied volatility (IV). The other measures how
much the underlying actually moved over a past window. That is realized volatility (RV). Even in the
same annual percentage units they answer different questions.

For IV, use the provider's decimal readings from the call and put at the same selected
near-the-money strike and expiry. Average the two and express the result in percent. If one is
unusable, leave the pair unavailable rather than switching strikes or using the remaining leg. The
0.00001 cutoff in raw decimal units screens suspiciously tiny values in this lab; it isn't a
universal minimum volatility.

Realized volatility looks backward. For n adjacent log price returns, \(\mathrm{RV}=100\sqrt{252}\,\operatorname{sd}(r_1,\ldots,r_n)\). Use \(n+1\) observed closes; never fill an unknown close or jump across it. An IV of 25% and trailing RV of 20% differ by 5 volatility points. The variance gap is the difference of their squares, \(25^2-20^2=225\) squared points, not the square of their difference (\(5^2\)). Neither calculation prices the spread crossing, time decay or terminal move of a straddle. A short lookback can change the sign without changing any option quote.

The default uses observed dates: a fully omitted close row cannot be detected from prices alone.
An independent schedule passed as expected_sessions tells the replay which prior sessions should
exist. Reindexing to it turns an omitted row into a missing close, so neither adjacent return is
counted. A scheduled closure creates no row or missing return. A gap can withhold the 20-return
comparison while leaving the last 10 returns, option IV and straddle debit intact. Supply the
complete prior-session span through the session before the spot quote; never infer it from the
observed rows or substitute a weekday rule for an exchange calendar.

An unreadable close (for example, a text placeholder) breaks the same two adjacent returns
as a blank close. An unreadable IV withholds the paired IV comparison but leaves the
straddle debit and RV-based payoff scenarios available when quotes and closes are usable.
A true/false flag is not a numeric bid, ask or IV. An unreadable bid or ask fails
the two-sided quote check; keep the historical RV but do not
report a partial straddle debit.

For a separate what-if, assume the trailing annual rate persists. A linear move scale in dollars is \(S_0\frac{\mathrm{RV}}{100}\sqrt{\frac{d}{365}}\). Set the hypothetical expiry price one such move above or below spot, flooring the downside price at zero. Price the straddle from its terminal distance to the strike, not to spot. This uses an annualized trading-session estimate on a calendar-time scale; it is an approximation, not an exchange-calendar count, a probability band or an expected profit.
"""

import lab
import numpy as np
import option_desk as desk
import pandas as pd

CAPABILITY = (
    "option_chain + Ticker.history",
    "ATM implied vs trailing realized volatility",
    2,
)


def fetch():
    return desk.capture(targets=(1.0,), history=True)


def explore(frame, *, expected_sessions=None):
    chain = desk.book(frame)
    strike = chain.strike(1.0)
    pair = (
        chain.rows.loc[chain.rows.strike.eq(strike)]
        .set_index("Side")
        .reindex(["call", "put"])
    )
    sides = pair["IV %"]
    iv = sides.mean(skipna=False)
    debit = desk.SHARES * pair.ask.sum(min_count=2) + 2 * desk.FEE
    days = (pd.Timestamp(chain.expiry) - pd.Timestamp(chain.date)).days
    close_rows = frame.loc[frame.Side.eq("close")].reindex(columns=["Date", "Close"])
    if expected_sessions is not None and close_rows.empty:
        prior = pd.Series(index=pd.Index([], dtype=str, name="Date"), dtype=float)
    else:
        closes = lab.daily_panel(close_rows)["Close"]
        prior = lab.usable_prices(
            pd.to_numeric(closes.loc[closes.index < chain.spot_date], errors="coerce")
        )
    if expected_sessions is not None:
        expected = lab.daily_panel(pd.DataFrame({"Date": expected_sessions})).index
        if (expected >= chain.spot_date).any():
            raise ValueError("expected sessions must precede the spot session")
        if len(prior.index[prior.index >= expected[0]].difference(expected)):
            raise ValueError(
                "unexpected observed close within the supplied schedule span"
            )
        prior = prior.reindex(expected)
    result = []
    for n in (10, 20):
        window = prior.tail(n + 1)
        returns = np.log(window).diff().iloc[1:]
        count = returns.count()
        rv = 100 * np.sqrt(252) * returns.std(ddof=1) if count == n else np.nan
        move = chain.spot * rv / 100 * np.sqrt(days / 365)
        down, up = np.maximum(0.0, chain.spot - move), chain.spot + move
        gap = iv - rv
        status = (
            "no paired IV"
            if pd.isna(iv)
            else (
                "incomplete RV"
                if pd.isna(rv)
                else (
                    "IV above trail"
                    if gap > 0
                    else "IV below trail" if gap < 0 else "equal"
                )
            )
        )
        result.append(
            {
                "RV window": n,
                "ATM IV %": iv,
                "Trailing RV %": rv,
                "IV minus RV pp": gap,
                "Variance gap pt²": iv**2 - rv**2,
                "Comparison": status,
                "RV move USD": move,
                "Down case P/L USD": desk.SHARES * abs(down - strike) - debit,
                "Up case P/L USD": desk.SHARES * abs(up - strike) - debit,
                "Straddle debit USD": debit,
                "Usable returns": count,
                "RV through": window.index[-1] if len(window) else None,
                "Spot session": chain.spot_date,
                "Chain date": chain.date,
                "Expiry": chain.expiry,
                "Days to expiry": days,
                "Spot USD": chain.spot,
                "Strike USD": strike,
                "Call IV %": sides["call"],
                "Put IV %": sides["put"],
            }
        )
        if expected_sessions is not None:
            result[-1]["Unavailable scheduled closes"] = int(window.isna().sum())
    return pd.DataFrame(result)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
