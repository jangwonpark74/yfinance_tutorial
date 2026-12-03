# Institutional portfolio desk · Labs 166–200

**Your assignment:** A sponsor holds equities and Treasuries and owes two future payments. Explain three different things: what changed in markets, what the manager contributed, and whether the promises remain funded under a stated stress. A benchmark win answers only the middle question.

Start with [Lab 03](../lessons/03_batch_returns.html) if field-by-ticker downloads are unfamiliar. [Lab 71](../lessons/71_weight_drift.html) explains why a daily-reset mix is not buy-and-hold. The lab IDs and URLs of the original course are unchanged. The seven tracks below are ordered by dependency; the manager and spending tracks can also be taken independently.

### 166–170 · Treasury curve

Read rate units before interpreting a slope, a belly residual or a parallel shock.

- [166 · Read a Treasury yield move](../lessons/166_yield_changes.html) — 10Y change bp.
- [167 · Measure the long–short yield spread](../lessons/167_curve_slope.html) — 30Y minus 5Y bp.
- [168 · Is the ten-year point off the line?](../lessons/168_curve_belly.html) — Belly residual bp.
- [169 · Which end drove the steepening?](../lessons/169_curve_twist.html) — Slope change bp.
- [170 · Separate a common yield move from a twist](../lessons/170_parallel_residual.html) — Largest miss bp.

### 171–175 · Bond pricing

Price fixed payments, put a dollar value on one basis point, and test duration against full repricing.

- [171 · Price a future dollar](../lessons/171_discount_dollar.html) — PV USD.
- [172 · Why does a bond trade away from par?](../lessons/172_coupon_par.html) — Price USD.
- [173 · Translate duration into dollars](../lessons/173_duration_dv01.html) — DV01 USD.
- [174 · When does the duration estimate miss?](../lessons/174_convexity_error.html) — Linear error USD.
- [175 · Can price fall while a bond earns its yield?](../lessons/175_bond_carry.html) — Holding return %.

### 176–180 · Liability hedging

Match the value and duration of two promises, then break the hedge with a twist.

- [176 · Put two promises on today’s balance sheet](../lessons/176_liability_strip.html) — Liability PV USD.
- [177 · When does a funded ratio improve without investment gains?](../lessons/177_funded_status.html) — Funded %.
- [178 · Measure the rate risk of a surplus](../lessons/178_surplus_dv01.html) — Asset DV01 USD.
- [179 · Build a two-bond liability hedge](../lessons/179_barbell_match.html) — Short sleeve USD.
- [180 · Break a duration hedge with a curve twist](../lessons/180_key_rate_twist.html) — After twist surplus USD.

### 181–185 · Manager evaluation

Compare an ETF mandate with policy in percentage points, relative growth, tracking risk and dollars.

- [181 · Measure the manager against the mandate](../lessons/181_active_return.html) — Active pp.
- [182 · Split participation into up and down markets](../lessons/182_market_capture.html) — Capture %.
- [183 · Can a frequent winner lose on average?](../lessons/183_active_payoff.html) — Mean active pp.
- [184 · Which sleeve creates tracking risk?](../lessons/184_tracking_variance.html) — Variance contribution.
- [185 · Reconcile active returns to a dollar gap](../lessons/185_active_wealth.html) — Wealth gap USD.

### 186–190 · Performance attribution

Separate allocation, selection and interaction; link the daily effects to a terminal wealth difference.

- [186 · Price the decision to overweight equity](../lessons/186_allocation_effect.html) — Allocation pp.
- [187 · Price the choice of funds at policy weights](../lessons/187_selection_effect.html) — Selection pp.
- [188 · Who gets credit for sizing a winning pick?](../lessons/188_interaction_effect.html) — Interaction pp.
- [189 · Reconcile the manager’s active return](../lessons/189_attribution_bridge.html) — Active pp.
- [190 · Link daily attribution to the terminal gap](../lessons/190_linked_attribution.html) — Linked gap pp.

### 191–195 · Spending policy

Distinguish asset performance from the checks it can support. Stress timing, return order, cash runway and cuts.

- [191 · Does the spending check clear before or after the market move?](../lessons/191_draw_timing.html) — Start draw balance USD.
- [192 · Reverse the market tape, not the spending plan](../lessons/192_sequence_risk.html) — Forward USD.
- [193 · Who bears the risk of a spending cut?](../lessons/193_variable_spending.html) — Fixed draw USD.
- [194 · How long does a cash reserve prevent forced sales?](../lessons/194_cash_runway.html) — Cash reserve USD.
- [195 · When can the committee cut the check?](../lessons/195_spending_guardrail.html) — Authorized draw USD.

### 196–200 · Funding committee

Reserve the near payment, solve the distant hurdle and write a stressed funding memo.

- [196 · Reserve the first payment before allocating risk capital](../lessons/196_reserve_first.html) — Risk sleeve USD.
- [197 · Solve the return the remaining capital must earn](../lessons/197_funding_hurdle.html) — Required annual %.
- [198 · Explain why surplus changed](../lessons/198_surplus_bridge.html) — Surplus change USD.
- [199 · Price the sponsor’s funding buffer](../lessons/199_funding_buffer.html) — Top-up USD.
- [200 · Write the funding committee’s stress memo](../lessons/200_committee_stress.html) — Cash call USD.

## What is observed, what is assumed?

- **Historical edition:** One shared Yahoo download, 64 observed dates from 2024-10-01 through 2024-12-31. Each numbered JSON contains its relevant columns, original collection time, SDK version and lesson ID. The fixed `--live` window ends at 2025-01-01 **exclusive**. `--record` refreshes only the chosen lab. Missing required cells stop the calculation; a missing date across *every* series is not detectable without an independent calendar.
- **Yield fields:** `Close` for `^FVX`, `^TNX`, `^TYX` represents five-, ten- and thirty-year yield-index levels in percent. These aren't total returns or executable bond prices. Pricing labs use them **as if** they were effective annual discount rates. This is neither a Treasury STRIPS curve nor a reconstruction of the [official Treasury par curve](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology). For the connection between price, duration and yield see [FINRA’s duration primer](https://www.finra.org/investors/insights/bonds-interest-rate-changes-duration).
- **ETF fields:** `Adj Close` for the US-listed ETFs approximates reinvested returns, not execution prices. The manager (70% QQQ / 30% TLT) and policy (60% SPY / 40% IEF) reset daily for attribution. By contrast, the committee's $60 SPY / $40 TLT **buy-and-hold** book drifts. Neither book includes transaction costs. Do not plug one book’s ending wealth into the other book’s memo.
- **Assumptions:** The $40 five-year and $80 ten-year payments keep constant horizons at every valuation to isolate changes in rates. The $1-per-interval withdrawals are deliberately large stresses on a *separate* $100 SPY account, not annual spending guidance. The student edition uses invented yield and ETF paths throughout.

## Answer key: three checks you can reproduce

1. **A hedge can pass one test and fail another.** On the opening curve, [179](../lessons/179_barbell_match.html) matches liability PV and parallel DV01. In [180](../lessons/180_key_rate_twist.html), cut only the ten-year mark by 50 bp. The five- and thirty-year assets do not move under this convention, while the ten-year promise costs more. The opening surplus falls by **$2.742** despite the duration match.
2. **A performance story must add up.** Export every interval from [190](../lessons/190_linked_attribution.html). The full-quarter linked effects are **+0.835** allocation, **−0.559** selection and **+0.876** interaction, in percentage points. The unrounded sum is **+1.153 points**. On $100 that matches [185](../lessons/185_active_wealth.html): manager **$101.195**, policy **$100.042**. Selection at policy weights detracted; calling the entire lead fund-picking skill would reverse that part of the story.
3. **A funding verdict must state the shock.** On October 1 the base plan had **$10.956** of surplus. Apply SPY −20%, TLT +5% and a 50 bp drop in both discount rates: assets fall to **$90.000**, against **$92.610** in liabilities. The full-funding shortfall is **$2.610 per initial $100**. On December 31 the identical scenario gives **$87.283** of assets and **$86.735** of liabilities: a **$0.548** cushion. This is a change in scenario coverage, not the return from a hedge or a forecast of sponsor default.

**If you are using the student ZIP:** do not try to reproduce the historical manager’s lead. On the supplied synthetic path, Lab 185 ends at **$96.921** for the manager and **$98.551** for policy. Lab 190’s three effects sum to **−1.630 points** on the same initial $100. The sign changes between editions; the accounting identity does not. Both Lab 190’s terminal output and its lesson page show the full-window totals; `--csv` retains each dated contribution.

### Four ways to challenge the answer key

- **Can a flat benchmark have a capture ratio?** In [182](../lessons/182_market_capture.html), give SPY a +6% return and IEF a −9% return over one interval. The 60/40 policy earns exactly zero. Count the interval as *Flat*; dividing the manager’s return by an essentially zero denominator is not evidence of exceptional performance. In [183](../lessons/183_active_payoff.html), give all four ETFs the same path. Both mixes tie every time, even if binary arithmetic leaves a tiny difference. Wins, losses and ties must add to the number of intervals.
- **Does the hedge exist before you stress it?** In [179](../lessons/179_barbell_match.html), short and long denote *maturities*, not a short sale and a purchase. If the two assets have indistinguishable modified durations, moving a dollar between them cannot reliably close the duration gap. No unique pair of holdings can be reported. [180](../lessons/180_key_rate_twist.html) can still price the liability shock on that row; it cannot report the surplus of a hedge it could not size.
- **Did spending exhaust the reserve or force a sale?** On the historical [194](../lessons/194_cash_runway.html) replay, the October 15 check spent the last dollar of cash but sold **$0** of equity. The October 16 check sold **$1**. Look at the two rows together. A zero closing reserve alone does not establish that a sale happened. In [195](../lessons/195_spending_guardrail.html), an account opening at exactly $90 still authorizes the full $1 check.
- **Is the required return meaningful?** In copies of the inputs for [196](../lessons/196_reserve_first.html) and [197](../lessons/197_funding_hurdle.html), set one `^FVX` quote to `-20` (an invented stress in percent, not a historical Treasury yield). A full near reserve costs $122.070. The fund can invest only $100, securing $32.768 of its $40 payment at maturity. It is short $22.070 **today**, leaving $0 for the distant goal. A blank hurdle means *no capital to compound*, not a required return of 0%.

Use `--input` on your own copy for these experiments; do not overwrite the captured or classroom inputs. Dollar decisions on the $100 account ignore differences of at most $0.000000000001 due to arithmetic, not every difference below one cent.

After setup, reproduce the three historical answer-key checks from the checkout, without downloading data:

```sh
uv run --offline --no-sync python examples/180_key_rate_twist.py
uv run --offline --no-sync python examples/185_active_wealth.py --csv output/active-wealth.csv
uv run --offline --no-sync python examples/190_linked_attribution.py --csv output/linked-attribution.csv
uv run --offline --no-sync python examples/200_committee_stress.py --csv output/committee-stress.csv
```

**Try to overturn the last verdict.** Copy `samples/200_committee_stress.json` to `output/my-stress.json`. In the last row cut only the `SPY` adjusted close by 10%; keep all other dates and fields intact. Run `uv run --offline --no-sync python examples/200_committee_stress.py --input output/my-stress.json --csv output/my-stress.csv`. The earlier rows and the stressed liability must not move. Before looking at the new cash call, predict how much of the old equity mark survives both the edit and the 20% scenario shock. Label the result a local experiment, not a corrected Yahoo quote.
