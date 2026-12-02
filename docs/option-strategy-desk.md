# Option strategy desk: from a volatility quote to a paper ticket

[162 · IV vs RV](../lessons/162_chain_iv_vs_rv.html) → [163 · Long straddle](../lessons/163_long_straddle.html) → [164 · Short iron condor](../lessons/164_credit_iron_condor.html) → [165 · Protective collar](../lessons/165_protective_collar.html)

**Desk question:** Someone says, “Options look expensive.” Expensive relative to what, and for which position? Hand in one volatility comparison, one ticket with its entry cash flow, and a settlement at which your preferred position loses. “There is not enough evidence to take a position” is a valid conclusion.

## 1. Hold the quote fixed; change the window

Goyal and Saretto compare historical realized volatility with at-the-money implied volatility **across stocks**.[1] Lab 162 asks a smaller question on **one SPY snapshot**. Write down the chain date, actual expiry and last close used for RV. The target is 30 calendar days, not a guarantee that a 30-day contract exists. RV uses the previous 10 or 20 adjacent log price returns on observed dates (sample standard deviation, annualized with $\sqrt{252}$). The underlying quote’s entire New York session is excluded, even when replaying after the close. The shared live capture rejects an underlying quote timestamp later than the time the chain response was received, even if both timestamps fall on the same New York date. This guards the underlying spot reference only: replay files have no response-receipt timestamp, and the check does not establish when the individual option bids or asks were available. A missing close is not an unchanged price. An absent calendar session is not independently detectable from this tape.

**Try the classroom data.** From the installed project or extracted student ZIP:

```sh
uv run --offline --no-sync python examples/162_chain_iv_vs_rv.py --practice --csv output/iv-rv.csv
```

The invented call and put IVs are 20% and 24% at the same strike, so the paired IV is 22%. The short lookback gives 8.367% RV and the longer lookback 29.362%. The comparison changes sign. **The options did not get cheaper.** Only the comparison period changed. On the same quotes, the straddle debit is $411.30 in both rows. At the illustrative RV-sized up move it would lose $179.548 under the short-window case and gain $401.928 under the long-window case. Neither was an actual outcome. Both the dollar cases and the squared-point variance gap answer different questions from the IV-minus-RV spread.


**Check for omitted dates.** Python callers can pass `explore(tape, expected_sessions=calendar_dates)`, where `calendar_dates` contains unique ISO dates from an independent schedule through the last session before the spot quote. Include at least 21 prior sessions to check the longer window. Remove an older close row without removing its scheduled date: the two adjacent returns become unavailable and the affected RV and payoff stresses are withheld, while ATM IV and the quoted debit stay visible. A market holiday belongs in neither list. With no supplied schedule, observed dates alone cannot reveal that both endpoints of a longer-than-intended return span a missing session.

## 2. Reconcile one package by hand

All numbers below are **invented classroom inputs**, not market observations. Prices in the bid and ask columns are USD per share. Use one standard 100-share contract per leg, $0.65 per contract opened, and no other costs. A purchase uses the ask; a sale uses the bid. Neither a spread crossing nor the availability of all legs at once is guaranteed. Short-option assignment, financing, dividends and taxes are not simulated.

| Lab | Opening ticket in the classroom case | One expiry check |
|---|---|---|
| **163 · Buy the move** | Buy the 100 call at 2.10 and the 100 put at 2.00. Pay $410 in premiums and $1.30 in fees. | At 100 the full $411.30 is lost; zero P/L occurs at 95.887 and 104.113. The long straddle pays for terminal distance from the strike, not activity along the way.[2] |
| **164 · Sell a protected range** | Sell the 98 put at 1.60 and the 102 call at 1.40. Buy the 95 put at 1.05 and the 104 call at 0.80. The four fees leave a credit of $112.40. | A finish at 100 keeps $112.40. The three-dollar put wing can lose $187.60 net, versus $87.60 on the two-dollar call wing. The wider side sets the maximum intact-package loss, not the sum of both sides.[3] |
| **165 · Hedge the shares** | Mark 100 existing shares at 100. Buy the 98 put at 1.85; sell the 102 call at 1.40. Pay $46.30 including both fees. | At 90 the shares alone lose $1,000, the put-only position loses $385.65 and the collar loses $246.30. At 110 the collar gains only $153.70. The written call helps fund the put by surrendering upside.[4] |

**Separate pin-risk case.** Run `python examples/164_credit_iron_condor.py --pin-case` to trace hypothetical short-put assignment and a later stock sale. The long put expires in that branch; the intact expiry payoff is a separate reference. [OIC explains exercise and assignment](https://www.optionseducation.org/news/understanding-the-life-cycle-of-an-option-trade).

**Separate assignment case.** Run `python examples/165_protective_collar.py --assignment-case` to compare delivery before the ex-date with delivery at expiry. The assumed earlier assignment gives up dividend entitlement even though both paths deliver shares at the same strike. This does not simulate an exercise decision or change the worksheet above.[4]

## 3. Try to break the argument

1. **Break-even is not a probability.** Use the input-copy instructions in Lab 163. Raise just the ATM call ask by $1. Before replaying, predict which two price hurdles shift and the change in dollar P/L at an unchanged settlement. Check your result with `--input`, not `--record`.
2. **A credit is not income without risk.** Set a short-leg bid to zero in a copy of Lab 164. The lab should refuse to price the package, not replace the missing quote with its last trade or remove the leg. With four usable legs but no net credit, this two-break-even example should also stop.
3. **Skew is not cash.** In Lab 165 raise only the put IV. Its IV gap should change while the hedge debit and all three payoff lines stay fixed. Then raise only the put ask. Which two positions pay more?
4. **Path versus endpoint.** Imagine two SPY paths ending exactly at the straddle strike. One was flat; the other swung violently. Explain why a long, unhedged straddle held to expiry has the same P/L on both paths even though realized volatility differs. Then run `.venv/bin/python examples/163_long_straddle.py --hedge-path-case`. Both straddles lose $411.30, but a one-time short of 50 shares at $110, covered at $100, earns $499 net of $1 of stock fees. That path ends at +$87.70 for the combined position. The flat path never trades stock and still loses $411.30. This ledger uses stipulated delta and fills, not a hedge backtest or a claim that short-sale proceeds are deployable cash.

**Check contract identity before choosing a strike.** Live capture checks the root, expiry, call/put flag and the last eight symbol digits, which encode the strike in thousandths of a dollar. For example, a regular SPY call ending in 00100125 must report a $100.125 strike. If the symbol and numeric strike disagree, the lab stops rather than pairing or pricing the wrong leg. This check does not certify a deliverable or the freshness of a quote. See the [Cboe OSI message example](https://www.cboe.com/document/tech-spec/document/technical-specifications/cboe-titanium-u.s.-options-auction-feed-specification).

**Evidence needed for a backtest:** a dated history of point-in-time chains and eligible expiries, trustworthy quote timestamps and deliverables, a fixed selection and execution rule, subsequent settlements and assignment/cost handling. The checkout’s saved Yahoo snapshots and the ZIP’s synthetic cases are deliberately not that dataset. `--live` requests a new snapshot; it does not backfill old option markets.

## Sources

[1] https://doi.org/10.1016/j.jfineco.2009.01.001

[2] https://www.optionseducation.org/strategies/all-strategies/long-straddle

[3] https://www.optionseducation.org/strategies/all-strategies/short-condor

[4] https://www.optionseducation.org/strategies/all-strategies/collar-protective-collar
