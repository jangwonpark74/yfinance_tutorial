# Modern portfolio theory with yfinance · Labs 201–220

**Question:** Would you choose a portfolio for its low volatility, for its return per unit of risk, or for its performance against a simple benchmark? These can be three different portfolios. Follow the same three ETFs from prices to a decision: **SPY** (US equities), **TLT** (long US Treasuries) and **GLD** (gold). If time is short, take **201 → 207 → 210 → 220**.

## Start at the API boundary

`yfinance` supplies observations, **not** an efficient frontier or expected returns. Run from the checkout after `make install`. The default is an offline replay; `--practice` substitutes clearly labeled invented prices.

```sh
.venv/bin/python examples/201_weighted_returns.py
.venv/bin/python examples/207_efficient_frontier.py --csv output/mpt-frontier.csv
.venv/bin/python examples/220_portfolio_holdout.py --csv output/mpt-holdout.csv
```

To request Yahoo data for the same historical window **without overwriting the lesson sample**:

```sh
.venv/bin/python examples/202_mean_vs_growth.py --live
```

Compare these three runnable acquisition patterns. All normalize to `Date, SPY, TLT, GLD` **before** calculating returns:

| Lab | API decision | Why it matters |
|---|---|---|
| [201: batch by field](../examples/201_weighted_returns.py) · [shared download](../examples/quant_input.py) | `yf.download(..., auto_adjust=False, group_by="column", multi_level_index=True)` → `bars["Adj Close"]` | One field across several tickers. Reorder columns explicitly so that a stock weight cannot accidentally apply to gold. |
| [202: individual history](../examples/202_mean_vs_growth.py) | `yf.Ticker(symbol).history(..., auto_adjust=True, actions=False)` → `bars["Close"]` | Here `Close` is already adjusted. Join by the local session date, not row position. Do not add dividends again. |
| [203: batch by ticker](../examples/203_covariance_bridge.py) | `yf.download(..., auto_adjust=False, group_by="ticker")` → `bars["TLT"]["Adj Close"]` | The two column levels are reversed. Selecting the same economic field should not change the covariance calculation. |

The dates are `start="2023-01-01"`, `end="2025-01-01"` (exclusive). Shipped historical inputs are projections of [the existing Yahoo capture](../samples/74_euler_risk.json), with its original UTC collection time and SDK version. They are not twenty independent datasets. A fresh request can differ after vendor revisions. No missing price is forward-filled. Annualization uses 252 daily observations. Cash rates, holdings and fees are model assumptions, not data from Yahoo.

## The learning sequence

### 201–205 · Build a portfolio from adjusted ETF returns

- [201 · Turn adjusted ETF closes into a portfolio return](../lessons/201_weighted_returns.html) — If stocks rise and bonds fall on the same day, what happens to a dollar split between them?
- [202 · Choose a return estimate for the optimizer](../lessons/202_mean_vs_growth.html) — Is the return investors compounded the same number that goes into a mean–variance objective?
- [203 · Reconcile six terms to portfolio variance](../lessons/203_covariance_bridge.html) — Where does portfolio risk come from when three individual volatilities do not add up?
- [204 · Hold volatility fixed and change correlation](../lessons/204_correlation_worlds.html) — What would disappear if all three funds moved in lockstep?
- [205 · Trace the stock–bond opportunity set](../lessons/205_two_fund_locus.html) — Why does average return follow a straight line in stock weight while risk can bend?

### 206–210 · Find efficient portfolios on a weight grid

- [206 · Can adding gold raise the minimum attainable risk?](../lessons/206_expand_feasible_set.html) — What changes if gold becomes eligible but nobody has to buy it?
- [207 · Draw the efficient frontier](../lessons/207_efficient_frontier.html) — Which portfolios survive when a saver wants more return and less risk?
- [208 · Buy the least risk that clears a return floor](../lessons/208_return_floor.html) — Does an ambitious required return leave any feasible allocation?
- [209 · Put a price on variance](../lessons/209_variance_utility.html) — Can two investors agree about every ETF and still rationally choose different mixes?
- [210 · Find the tangency fund for an assumed cash rate](../lessons/210_tangency_rate.html) — Which risky mix gives the most estimated excess return per unit of risk?

### 211–215 · Connect cash, constraints and asset pricing

- [211 · Mix a risky fund with cash](../lessons/211_capital_allocation_line.html) — What does a 50% cash allocation do to expected return and volatility?
- [212 · Separate fund choice from client risk tolerance](../lessons/212_two_fund_separation.html) — Can cautious and adventurous investors use the same risky fund?
- [213 · Measure the cost of a concentration limit](../lessons/213_weight_cap.html) — What return–risk trade-off is lost when no ETF may exceed half the account?
- [214 · Infer the premia that would justify a policy](../lessons/214_implied_premia.html) — Instead of asking for weights given expected returns, what returns make an existing portfolio look optimal?
- [215 · Compare a CAPM benchmark with realized returns](../lessons/215_security_market_line.html) — Does an ETF that is volatile on its own necessarily have a high market beta?

### 216–220 · Challenge portfolio estimates out of sample

- [216 · Shrink noisy means before choosing weights](../lessons/216_mean_shrinkage.html) — What happens when we trust the differences between asset means less?
- [217 · Put uncertainty around the estimated mean](../lessons/217_premium_uncertainty.html) — How precisely can a short daily history identify an annual equity or bond premium?
- [218 · Change the estimation window, not the decision date](../lessons/218_estimation_window.html) — How sensitive is a portfolio to the amount of history used to fit it?
- [219 · Test frozen risk estimates on later dates](../lessons/219_frozen_risk.html) — Did the mix with the least fitted risk actually fluctuate least in the holdout?
- [220 · Defend an optimized portfolio against equal weight](../lessons/220_portfolio_holdout.html) — After paying for the same daily rebalance policy, did optimization beat a simple three-way split?

## What a portfolio review should challenge

Each lab has a **Desk check** in its Theory section. The walkthrough displays the Python that produces the answer, including the shared portfolio grid, the fit/trade boundary and the fee calculation where relevant. The original observations and the full script remain available separately.

| Desk question | Evidence on the shipped historical tape | What it changes |
|---|---|---|
| Does the tangency fund still solve the mandate when borrowing is forbidden? (212) | At aversion 2, the common fund hits 100% risky and scores **21.040%** in annual utility; a fully invested grid alternative scores **22.273%** at the same aversion. | Clipping leverage sizes a particular fund. It does not prove that fund is optimal for the client. Utility is a preference score, not earned return. |
| How much trading would disagreement about the lookback require? (218) | Both fits stop on 2023-12-28. The full fit chooses 100% SPY; the recent-half fit chooses 70% SPY and 30% GLD. | Moving directly between the targets would sell 30% and buy 30% before costs. This is a sensitivity check, not a rule selected on 2024. Lab 218 also runs when the input ends in 2023. |
| Did minimizing fitted risk minimize later risk? (219) | The minimum-variance book goes from **9.300%** fitted volatility to **10.382%** realized; equal weight goes from **10.303%** to **9.408%**. | Equal weight was riskier in the fit and less risky in the holdout. A valid in-sample optimum and a reversed realized ranking can coexist. |
| Are fees paid the same as the terminal cost of fees? (220) | The all-SPY utility book paid **$0.050** per initial $100, almost entirely to get invested. Its gross and net end marks were **$124.886** and **$124.824**. | Fees are paid on dated traded dollars. The difference in ending wealth also includes the returns those dollars would subsequently have earned. Do not call it the broker bill. |

## Check your interpretation

- **Reconcile a dollar.** In Lab 201, if stocks gain 2%, bonds lose 1% and gold is flat, the 50/30/20 account gains 0.7%. In Lab 203, sum the six variance terms and compare with the annualized variance of those weighted returns. Taking six square roots and adding them will not work.
- **Read the right axis.** Lab 205 plots risk against the stock *weight*. Lab 207 plots expected return against *volatility*. The latter keeps only nondominated points from 496 fully invested long-only allocations in units of 1/30. It is a grid, not a claim to the continuous mathematical optimum. Labs 210–212 introduce cash separately; the base case earns an assumed 2% per year.
- **Audit the holdout.** Lab 220 fits through the penultimate observed 2023 close, funds each book at the last 2023 close and starts counting returns on the first observed 2024 close. Each starts from $100 cash, resets daily, pays 5 bp on every dollar bought or sold, and marks remaining positions without a liquidation fee. On the shipped historical example equal weight finishes at $113.781 net; the utility book finishes at $124.824. Inspect its weights in Lab 219: it chose **100% SPY**, not a diversified mix. The larger ending value here does not show that diversification outperformed. Run `--practice` to see why this ranking is not a property of the optimizer.

**Further reading:** [yfinance download reference](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html), [Markowitz (1952), *Portfolio Selection*](https://doi.org/10.2307/2975974), and [Sharpe (1964), *Capital Asset Prices*](https://doi.org/10.1111/j.1540-6261.1964.tb02865.x). The papers explain the models; they do not validate these ETF weights, parameter choices or sample-period performance.
