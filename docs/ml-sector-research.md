# Lab 107 research extension: does a better forecast buy a better portfolio?

**Better forecasts did not produce the better portfolio in this example.**
On the same 51 weeks, boosting made smaller forecast errors than ridge, but
its simulated portfolio earned **12.28%** after fees versus **18.38%** for
ridge. Equal weight earned **13.49%**.

The difference is simple: the forecast score checks all 11 sectors, while the
portfolio buys only the three top-ranked sectors and pays to switch between them.
The saved year illustrates why those scores can disagree. It does not tell you
which model will win next year.

## Run the example

From the project root, run `make ml-research`. It uses
[saved prices](../samples/sectors/us_sector_bars.json), so no live quotes or
orders are needed. In the [Lab 107 results](../lessons/107_ridge_returns.html#paper-lab),
compare **OOS R²** (how much the forecast reduced squared error) with
**Net return %** (what the simulated portfolio earned after fees).

## Explore one question at a time

- [Could the best result be luck?](#would-you-approve-the-best-looking-backtest)
- [What if fees are higher?](#does-the-ranking-survive-higher-fees)
- [Are the orders large for these ETFs?](#which-individual-orders-look-large-relative-to-usual-trading)
- [What if orders only partly fill?](#what-changes-when-only-part-of-a-rebalance-fills)
- [Does a later entry and exit change the ranking?](#does-one-extra-session-change-the-model-ranking)

For formulas, training dates, and the research behind the design, see
[Technical notes](#technical-notes).

## Read the result as evidence

In the saved 2025 replay, 51 complete holding periods produce 561 sector forecasts **per fitted method**, but only 51 paired weekly observations. The portfolios span the January 6 to December 29 closes, not the entire calendar year. Depth-two boosting improves pooled squared error versus zero by **0.399%**, against **0.277%** for ridge. Yet its simulated net return is **12.283%**, against **18.377%** for ridge and **13.494%** for equal weight. It trades more than ridge **and** its gross return is lower: fees alone do not explain the reversal.

For the first signal, January 3, ridge ranked consumer discretionary (XLY) highest at **+13.772 bp** relative to the basket. The last training exit was December 30, 2024. From the January 6 entry close to the January 13 exit close, XLY actually returned **−124.871 bp relative**. This is a ranking error; it is not a statement that XLY's absolute return was −1.249%. The dated file retains every forecast, not just this miss.

For inference, compute one difference per week on exactly matched outcomes. The stationary bootstrap draws 2,000 circular resamples, restarting at a random week with probability 0.25 and otherwise advancing one week. Take the 2.5th and 97.5th percentiles of the resampled means. Ridge MSE minus depth-two MSE is **+36.408 bp²** with interval **[−96.758, +173.147]**. Boosting minus ridge net return is **−9.833 bp/week** with interval **[−35.539, +12.977]**. Both signs remain plausible on these short data. These intervals describe paired historical differences, conditional on the fitted forecasts and block assumption. They do not refit the models, correct for trying many strategies, or predict next year's return.

### Would you approve the best-looking backtest?

Run `python examples/ml_research.py --family-audit --output output/ml_research` to add
`family_audit.csv`. Compare Momentum, Ridge, Stumps, and Boosting with equal weight on the
same 51 consecutive evaluation weeks. Subtract the benchmark's net return each week and
use the same block draw for all four strategies, preserving their dependence. For each
draw, divide each centered bootstrap mean by its bootstrap standard error. Use the
95th percentile of the **maximum** standardized error across the testable strategies
to construct simultaneous one-sided lower bounds. Show individual bounds alongside to
make the effect of looking across the family visible. Withhold bounds below 16 common
weeks or when a strategy's active series provides no variation.

Stumps led the saved replay at **19.31%** compounded net return versus **13.49%** for
equal weight. Its arithmetic mean active return was **+11.36 bp/week**, but the
simultaneous lower bound was **−12.10 bp/week**. No challenger cleared zero. That is not
evidence that all four have zero edge; it means this sample does not establish a
positive mean advantage after accounting for these comparisons. The bounds are
approximate, assume the resampled dependence is representative, and are conditional on
the fixed fitted forecasts and cost model. The audit covers only the four named
alternatives, not unrecorded research trials or model variants. See
[Politis and Romano on stationary bootstrap](https://doi.org/10.1080/01621459.1994.10476870)
and [White on data snooping](https://doi.org/10.1111%2F1468-0262.00152) for the motivation;
this is a single-step classroom audit, not the full Reality Check procedure.

### Does the ranking survive higher fees?

Run `python examples/ml_research.py --fee-audit --output output/ml_research` to add
`fee_audit.csv`. Reuse the same dates, forecasts and targets without refitting at
each cost. Apply 5, 10, 15 and 20 bp to each dollar bought or sold, using
cash-balanced orders as in the Lab 100 funding audit. The original scorecard
and its 5 bp turnover approximation remain unchanged.

On this saved path, Stumps leads at **5 bp** (19.31% vs Ridge’s 18.38%). Ridge
leads at **10 bp** (16.56% vs Stumps’ 16.18%). At **15 bp**, Stumps trails equal
weight (13.13% vs 13.31%). At **20 bp**, equal weight leads all four alternatives
(13.21% vs Ridge’s 13.02%). Mean weekly gross traded notional at 5 bp is about
104.36% of opening NAV for Stumps, 60.51% for Ridge and 3.26% for equal weight,
including the first purchase from cash. Gross traded notional counts both
sides, so it can exceed 100% of NAV without leverage. These are scenario
results from one already-inspected period, not estimates of spread, market
impact or capacity, and not a rule for selecting the best model.

### Which individual orders look large relative to usual trading?

Run `python examples/sector_trade_size.py --output output/sector_trade_size`.
This keeps the 5 bp cash-balanced replay and its targets fixed, then scales
the starting portfolio to $10M, $50M and $100M. Compare the absolute size of
each modeled buy or sell with that ETF’s median daily dollar-volume proxy:
ordinary close times share volume over the 20 reported sessions ending at
the signal. A rebalance is flagged once if any leg is strictly above the
illustrative 5% screen.

At $10M no rebalance is flagged. At $100M, the counts out of 51 are **0** for
equal weight, **9** for Momentum, **27** for Ridge, **31** for Stumps, and
**36** for Boosting. Ridge has fewer flags than Stumps but the larger peak
leg: a modeled **$35.09M XLRE buy** for the June 16, 2025 entry, about **21.41%**
of its pre-entry proxy. Keeping the worst leg visible matters even if
average turnover is lower. Inspect the signed amounts and the earlier
signal date in the exported $100M leg file.

This is a size screen, not an execution model. Daily trading volume is not
closing-auction depth, and a ratio below 5% does not establish a fill. Scaling
the portfolio here does not reprice spreads, impact, borrow or partial fills.

### What changes when only part of a rebalance fills?

Run `python examples/sector_partial_fills.py --output output/sector_partial_fills`.
Starting at $100M, compare the uncapped replay with a hypothetical dollar cap
of 5% of each ETF's signal-time volume proxy. On each rebalance, start from
the previous week's marked holdings, not its target. Execute capped sales
first, use only available cash and net sale proceeds for capped buys, reduce
all capped buys proportionally if needed, and cancel remaining orders. Charge
fees only on filled notional, then carry the resulting positions and cash.

At 5 bp per traded dollar, Stumps changes from **19.31%** uncapped to
**17.40%** capped, and Ridge from **18.38%** to **17.24%**. Stumps' lead over
Ridge shrinks from about 0.94 to 0.16 percentage points. One Stumps rebalance
leaves almost 30% in cash after fills. At 15 bp under the same cap, Ridge
leads Stumps instead. The weekly CSV shows opening equity, bought/sold
notionals, fees, canceled orders and cash separately. A cap changes later
orders as well as this week's fills, which is why the flagged counts need
not match the static order-size screen. This fill policy is a hypothetical
funding scenario, not an estimate of auction depth or real capacity.

### Does one extra session change the model ranking?

Run `python examples/sector_timing.py --output output/sector_timing`.
Keep every signal, forecast and target weight fixed. Move **both** the entry
and exit closes zero, one or two sessions later on the saved calendar. This
keeps the 51 holding periods, their lengths and their order. Use the same
shifted dates for equal weight and start each path from cash. Reprice adjusted
holding returns and charge fees on the exact cash-funded traded notional.
The final NAV is marked before liquidation.

| Extra sessions | Equal weight | Ridge | Stumps |
| ---: | ---: | ---: | ---: |
| 0 | 13.49% | 18.38% | **19.31%** |
| 1 | 14.10% | **21.92%** | 20.74% |
| 2 | 12.98% | 18.15% | **22.45%** |

These are net returns at 5 bp per dollar bought or sold. Stumps leads Ridge
at zero and two extra sessions, but Ridge leads at one. The weekly export
shows both original and shifted dates; the zero-delay check must reproduce the
saved holding returns exactly. Compare each method with its same-date
benchmark, not the benchmark from the original clock. This is a retrospective
timing sensitivity, not evidence that delaying orders improves execution.
It does not model auction liquidity or combine the delay with the fill cap.

## Audit it yourself

The same five CSVs appear in `output/ml_research/` after a run and [beside the static lesson](../assets/ml_research/). All carry the capture time; it is not the market, signal or training date.

| File | Task |
|---|---|
| `predictions.csv` | Select one signal date. Verify that the eleven relative outcomes sum to approximately zero and that each method's target weights sum to one. Follow `Last training exit`, `Fit as of`, `Signal date`, `Entry`, `Exit` in order. |
| `weekly.csv` | Compare the same `Exit` across methods. Rebuild net returns using `Gross` and `Traded` (decimal fractions). Stress the cost to 15 bp **without changing the forecasts**; then compound, do not sum. |
| `summary.csv` | Before looking at returns, choose whether your question concerns squared error, rank ordering or net wealth. Does your conclusion change when you ask a different question? |
| `sectors.csv` | Find a sector often selected despite weak sector-specific R². Why can a top-three rule buy it? Do not interpret an ETF's average portfolio weight as its own portfolio return. |
| `uncertainty.csv` | Compare depth two to stumps first (does permitting interactions help?) and then to ridge. Positive differences favor depth two. Check whether zero is excluded before calling either comparison decisive. |

**What would change the conclusion?** Fix the universe, costs, features, model settings and primary contrast before examining another period. Test on a longer, genuinely unseen sequence with point-in-time data and realistic costs. This is a later-retrieved Yahoo panel of eleven related US equity sectors and one repeatedly studied year, not eleven independent tests or a reproduction of published stock-level results.

## Technical notes

### Three research decisions, three sources

| Research decision | What the paper contributes | What changes here |
|---|---|---|
| Give a nonlinear model a linear and an additive rival. | Gu, Kelly & Xiu, *Review of Financial Studies* (2020), compare models of stock excess returns, find gains associated with nonlinear predictor interactions, and evaluate squared errors against a zero forecast.[1] | Our target is weekly **sector-relative** return, not a monthly stock return above a risk-free rate. We have four price/volume features, no point-in-time fundamentals or macroeconomic instruments. |
| Ask whether a model adds anything beyond buying past leaders. | Moskowitz & Grinblatt, *Journal of Finance* (1999), document momentum in industry portfolios.[2] | Our comparator ranks eleven broad sector ETFs by lagged momentum and holds the leaders long-only. The industries, holding periods and portfolio construction are not theirs. |
| Treat a week, not a sector-week row, as the unit of inference. | Politis & Romano, *Journal of the American Statistical Association* (1994), propose resampling random-length blocks for weakly dependent stationary observations.[3] | First average paired errors across sectors within each week, then resample the resulting weekly differences. The four-week mean block length is a teaching choice, not an estimate of optimal block length. |

### What the model could know

1. **Signal:** At the final observed close of a Friday-ending week, compute four features per ETF: adjusted return from session $t-126$ to $t-21$ (prior momentum), 21-session adjusted return, standard deviation of the last 21 daily adjusted returns, and today's share volume divided by its own trailing 21-session median. Relative volume is an activity proxy, not a bid–ask spread or a measure of executable depth.
2. **Scale:** Rank each feature across sectors *on that date*; map rank 1 to −0.5 and rank 11 to +0.5, averaging ties. This asks about relative characteristics and avoids fitting a scaler on evaluation dates. It also discards magnitude: a small volatility gap can move a sector one rank just as a large gap can.
3. **Enter and label:** Form weights after the signal close. Let $e_t$ be the next observed close and $e_{t+1}$ the next week's entry close. Using adjusted prices $P$, the actual return and the forecast target in basis points are

   $$r_{i,t}=P_{i,e_{t+1}}/P_{i,e_t}-1,\qquad y_{i,t}=10{,}000\left(r_{i,t}-\frac{1}{11}\sum_{j=1}^{11}r_{j,t}\right).$$

   The future sector average is part of the **outcome only**. Zero means “this sector will match the basket,” not “the market will be flat.” The signal-to-entry move is never earned. A missing future exit is an unlabeled observation, not a zero return.
4. **Fit:** Pool all sectors from previously labeled weeks. Refit on an expanding window every 13 evaluation signals, with at least 52 training weeks. Require each training exit to be **strictly earlier** than the fit date. Freeze parameters between refits. Earlier evaluation periods may become training data only after they finish. There is no random row split and no search over test-year scores.

**Using your own prices?** Pass an independent session list for the full input
range to `dataset(panel, expected_sessions=calendar_dates)`. A complete-looking
11-sector panel can still be missing an entire trading date. As a diagnostic,
remove the May 12, 2025 rows for every ETF from a copy of the saved panel.
Without the calendar check, the May 9 signal now enters on May 13 instead of
May 12. Holding the May 19 exit fixed, XLV flips from **−278.80 bp** relative
to the basket to **+32.71 bp**. The guarded call rejects the missing date
instead of moving the entry. The saved run already checks each ETF against
the saved SPY session reference; this additional guard is for custom inputs.
Do not derive the expected calendar from the same input you are checking.

### What the comparison identifies

**Ridge** fits an additive linear forecast on the ranked inputs, with a fixed penalty of 10. **Stumps** sum one-split trees: the effect of a signal can be nonlinear, but the trees cannot condition a split on another feature. **Boosting** uses depth-two trees, so it *can* condition on a second signal. Both tree models use 60 stages, learning rate 0.03, minimum 25 observations per leaf, and the same seed. Subtract each date's mean predicted return from each model's forecasts to match the relative target. This leaves its ranking unchanged. Depth also changes model capacity: a depth-two win would not prove that any particular economic interaction exists.

**Forecast score.** Pool all later sector errors, rather than averaging eleven sector R² values. Following the zero-benchmark logic of [1], adapted to our relative target:

$$R^2_{\mathrm{OOS}}=1-\frac{\sum_{t,i}(y_{i,t}-\hat y_{i,t})^2}{\sum_{t,i}y_{i,t}^2}.$$

The report prints $100 R^2_{\mathrm{OOS}}$. A value of 0.399% means 0.399% less squared error than zero, **not** a 0.399% portfolio return or a 39.9% improvement. The weekly **rank IC** is the Spearman correlation across sectors between forecast and outcome; average only weeks with a defined correlation and report their count. The momentum comparator predicts an ordering only, so it gets an IC but no squared-error score.

**Portfolio score.** The momentum and fitted methods give one-third weight to each of the three highest scores, splitting any tied boundary slots. The equal-weight comparator rebalances all eleven. Each starts in cash, has fractional long-only weights, pays 5 bp per dollar bought or sold, and ends marked to market without a forced sale. Targets apply from the entry close, not the signal close. If $w_t^-$ are weights after the prior period's market drift, traded notional is $T_t=\sum_i|w_{i,t}-w^-_{i,t}|$. The shared [account helper](../examples/quant_input.py) approximates fees against pre-fee wealth:

$$1+R^{\mathrm{net}}_t=(1-0.0005\,T_t)\left(1+\sum_i w_{i,t}r_{i,t}\right).$$

Leaving one fully invested basket for a disjoint basket counts both a sale and a purchase. Weekly drawdown includes starting capital, but misses losses and recoveries between weekly marks. No tax, market impact, liquidity constraint or guaranteed auction fill is modeled. The constant cost is an assumption; adjusted prices approximate reinvested-distribution returns, not a historical execution tape.

## Sources

[1] https://doi.org/10.1093/rfs/hhaa009 — Empirical Asset Pricing via Machine Learning
[2] https://doi.org/10.1111/0022-1082.00146 — Do Industries Explain Momentum?
[3] https://doi.org/10.1080/01621459.1994.10476870 — The Stationary Bootstrap
