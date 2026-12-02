# Risk desk workbook: would you replace the portfolio’s loss model?

A desk holds 60% SPY and 40% TLT. It already sets a one-session loss limit from recent history. A colleague proposes adjusting old shocks for today’s volatility. **Your assignment is to decide whether the extra step earns its place.** The desk is asking about risk forecasts, not whether to buy either fund.

Start with [Lab 154](../lessons/154_tail_contributions.html), or review [historical expected shortfall](../lessons/55_tail_losses.html) and [VaR exceptions](../lessons/98_var_exceptions.html) first. Run these from the project root after installing the locked environment:

```sh
.venv/bin/python examples/154_tail_contributions.py
.venv/bin/python examples/155_filtered_tail.py --csv output/tail_risk/155_filtered_tail.csv
.venv/bin/python examples/156_breach_clusters.py
.venv/bin/python examples/157_joint_tail_score.py
```

The four shipped inputs copy the paired adjusted closes from [Lab 95’s saved Yahoo capture](../samples/95_drift_turnover.json): 502 observed dates in 2023–2024, yfinance 1.8.0, collected `2026-11-27T15:50:59+00:00`. Each lab can be re-recorded separately. Compare the capture stamps before reconciling exports. `--practice` uses an independently generated classroom panel; its numbers need not match this memo.

## 154 · Find the loss before attributing it

**Predict first:** if a bond fund lost money on its own worst days, must it make the portfolio’s tail worse? No: its worst days may be different days.

Let $r_{i,t}$ be an adjusted close-to-close simple return in decimal units. Sleeve loss in percent is $L_{i,t}=-100r_{i,t}$; portfolio loss is $L_t=0.6L_{\mathrm{SPY},t}+0.4L_{\mathrm{TLT},t}$. A gain is a negative loss. Each scenario starts with the same stated exposures: this is a revaluation of a portfolio for one session, not a buy-and-hold account or a net trading return.

Sort the last 125 **portfolio** losses from worst to best. At tail probability $\alpha=0.05$, use exactly 6.25 day-equivalents: if all observations differ, take six full days and one quarter of the seventh. The last included loss is our empirical VaR. Split leftover mass evenly across any ties at that cutoff. In a discrete sample, taking every observation at or above the cutoff is not generally the same as averaging the worst $\alpha$ of probability mass.[1]

Let $a_t$ be those tail weights, normalized to sum to one. A sleeve’s contribution is measured in **percentage points of portfolio value**:

$$
C_i=w_i\sum_t a_t L_{i,t},\qquad \sum_i C_i=\sum_t a_t L_t=\mathrm{ES}_{\alpha}.
$$

**Check the first forecast, as of December 29, 2023.** SPY contributed 0.676 points, TLT 0.913. The unrounded sum was a **1.590% portfolio ES**. Weighting each ETF’s *standalone* ES instead gives 1.836%. The difference is not a missing cash position; the second calculation lets the two sleeves have different worst days.

**Try a counterexample:** use sleeve losses of `(8%, −2%)` on one day and `(0%, 3%)` on each of three others. Identify the worst portfolio day. The bond then reduces portfolio ES by 0.800 points despite having a positive standalone ES. [See the executable check.](../tests/test_tail_risk_labs.py)

## 155 · Give an old shock today’s scale

[Lab 155: forecast tape](../lessons/155_filtered_tail.html). **Predict first:** an old 3% loss occurred when ex-ante daily volatility was 1.5%. If tomorrow’s volatility forecast is 0.5%, should that scenario now be smaller or larger? It was a two-volatility-unit shock; the filtered loss is **1%**, not 3%.

Hull and White adjust historical shocks for changes in volatility.[2] Here we filter the **portfolio loss**, not each risk factor. With a zero daily mean assumption, seed variance from the first 20 squared losses and update only after observing the next loss:

$$
\sigma_{t+1}^2=0.94\,\sigma_t^2+0.06\,L_t^2,\qquad
L^{*}_{s\mid t}=\frac{L_s}{\sigma_s}\sigma_{t+1},\quad s=t-124,\ldots,t.
$$

At close $t$, $\sigma_s$ was the scale **before** the old loss $L_s$; $\sigma_{t+1}$ is the scale for the next outcome. Compute VaR and ES twice with the same tail weights algorithm: once on the raw losses, once on the scaled scenarios. Do not interpret either ES as a second limit expected to break 5% of the time.

**Audit one date.** On February 12, 2024 the raw and filtered VaRs were 1.151% and 0.978%. The next close produced a 1.512% portfolio loss: the first raw breach of the year. That same loss was below raw ES (1.585%) but above filtered ES (1.343%). This one day illustrates the distinction; it does not rank the models. Change only the February 13 close: the forecasts **for** February 13 must stay fixed, although later forecasts can change.


**Separate ranking from scaling.** Run `.venv/bin/python examples/155_filtered_tail.py --scale-case`. This synthetic exercise uses a 30% tail over five sessions, so the cutoff contributes half a scenario. Dividing each raw loss by its own prior volatility can change which loss determines the cutoff. In this case, 1% forecast volatility gives 2% VaR (down from 4%) and 6% ES (up from 4.667%). Changing only the common forecast volatility to 2% doubles both filtered metrics without changing which losses enter the tail or their weights.

## 156 · Separate frequency from clustering

[Lab 156: breach transitions](../lessons/156_breach_clusters.html). Write $H_t=1$ if $L_t>v_t$ and zero otherwise, where $v_t$ was issued before $L_t$. Equality is not a breach here. Kupiec’s coverage diagnostic asks whether the overall hit frequency fits the target; Christoffersen’s independence diagnostic also asks whether one hit changes the odds of the next.[3][4]

With $N$ forecasts, $k$ hits and $\hat p=k/N$, the coverage likelihood ratio is

$$
\mathrm{LR}_{\rm uc}=2\left[k\log\frac{\hat p}{\alpha}+(N-k)\log\frac{1-\hat p}{1-\alpha}\right].
$$

A zero-count term contributes zero. For independence, count transitions $n_{ij}$ from yesterday’s state $i$ to today’s $j$. Compare the fit of two rates, $n_{01}/(n_{00}+n_{01})$ and $n_{11}/(n_{10}+n_{11})$, with a single pooled next-hit rate. Use the same **$N-1$ transitions** on both sides of that comparison. No previous hit means “cannot estimate the hit-after-hit rate,” not “zero probability.”

**Read the replay.** Raw history breached 13 times in 252 sessions; the filter breached 14 times; the nominal expectation was 12.6. Neither series had consecutive breaches. For the raw model, those 251 transitions were 225 quiet→quiet, 13 quiet→hit, 13 hit→quiet, and zero hit→hit. This is weak evidence about what happens after a breach: there were only 13 such predecessors. Try bunching the same hits together. Coverage is unchanged; the transition evidence is not.

**How ordinary is zero?** Conditional on $k>0$ hits in $N$ sessions and uniformly random hit placements, $r$ hit runs imply $k-r$ adjacent pairs. There are $\binom{k-1}{r-1}$ choices of positive run lengths and $\binom{N-k+1}{r}$ choices of quiet-day gaps to host the runs. Divide their product by $\binom{N}{k}$. No adjacency has probability $\binom{N-k+1}{k}/\binom{N}{k}$, about 52.19% for the 13-hit raw result and 46.68% for the 14-hit filtered result. This comparison assumes exchangeable hit positions and does not assess coverage or loss size.

Try `python examples/156_breach_clusters.py --adjacency-case`. In the two four-hit, 20-session examples, exact probabilities of zero and three adjacent pairs are 49.12% and 0.35%. The one-sided probability of at least the observed number of pairs is 100% at zero and 0.35% at three. Keep this clustering reference distinct from the likelihood diagnostics above.

**Check the calendar before counting pairs.** Run `.venv/bin/python examples/156_breach_clusters.py --missing-session-case`. Both models breach on Tuesday and Thursday, with a quiet Wednesday between them. Drop Wednesday and both models appear to have an adjacent pair. Thursday's 5% loss now spans two sessions and its forecast is dated Tuesday. On a new replay, pass an independent, exchange-appropriate list of expected dates as `expected_sessions` to any of the four labs' `explore` functions. Include the full input span, including warm-up closes, and exclude exchange holidays. A missing or unexpected session raises an error before calculating losses. Do not make the schedule from the bars you are trying to check. The default CLI uses observed rows without this calendar check.

**Why “nominal” matters.** For 125 past losses our raw VaR is the seventh largest. If all 126 losses, including the next one, were exchangeable and had no ties, the next loss would have a uniform rank. It would exceed this estimated limit in seven ranks out of 126 (5.556%), not exactly 5%. The LR here tests the desk’s stated 5% target. Do not confuse that target with an exact finite-sample property of an estimated quantile, or apply the rank argument unchanged to the filtered model.

## 157 · Score the promise about severity

[Lab 157: compare the forecasts](../lessons/157_joint_tail_score.html). **Predict first:** two models issue the same VaR, but one forecasts twice as much ES. They will have identical breach counts. How will you tell which model better anticipated the losses beyond the limit?

Use the loss-positive form of Patton, Ziegel and Chen’s FZ0 score (equation 6).[5] Let $L$ be the realized loss, $v$ the forecast VaR and $e$ the forecast ES; all three are in percentage points, $e\ge v$, $e>0$. Lower average score is better. The logarithm uses $e$ in units of one percentage point.

$$
S(L,v,e)=\frac{\max(L-v,0)}{\alpha e}+\frac{v}{e}+\log(e)-1.
$$

The first term charges for the part of a breach above the limit. A large ES makes that charge smaller, but it is not free: $\log(e)$ increases even on quiet days. **Hand check:** in an invented sample with nineteen zero losses and one 10% loss, hold VaR at 2%. An ES of 4% gets mean score **2.886**; ES of 10% gets **2.303**. Both had one breach. Switching from percent to decimal units shifts both score levels by the same constant; their difference does not change.

**Decision on the saved data.** Over the same 252 dates the raw score averaged **0.353** versus **0.422** for filtered history. The filtered-minus-raw difference was **+0.069**. A 95% percentile interval from 2,000 resamples of paired five-session circular blocks was **[−0.021, +0.179]**. Raw history scored better *in this replay*, but the interval includes zero: there is no clear case here for replacing it with the filter. Resampling the paired daily differences keeps the realized market shock common to both forecasts. It does not refit models or protect against regimes absent from the sample.

**Explain an apparent lead.** Run `.venv/bin/python examples/157_joint_tail_score.py --attribution-case`. For each category, divide the sum of paired differences by all 20 dates, not just that category's count. Model B wins on the 19 dates when neither breaches; the single shared breach still reverses the full-sample ranking. An empty category has zero contribution and an undefined group mean. The grouping is retrospective, so keep all dates in the score and don't use a quiet-date-only mean to choose the model.

**Your memo:** cite one date, reconcile one component or transition count, and distinguish which model looked better from whether you have enough evidence to switch. Specify an untouched future window and a decision criterion *before* trying new portfolio weights, decay rates or tail levels. These papers motivate the methods, not this particular 60/40 book, horizon or parameter choice. Later-retrieved adjusted closes are not an as-traded archive, and these exercises do not establish regulatory compliance.

## Sources

[1] https://doi.org/10.1016/S0378-4266(02)00283-2 — Carlo Acerbi & Dirk Tasche (2002), On the coherence of expected shortfall
[2] https://doi.org/10.21314/JOR.1998.001 — John Hull & Alan White (1998), Incorporating volatility updating into the historical simulation method for value-at-risk
[3] https://doi.org/10.3905/jod.1995.407942 — Paul H. Kupiec (1995), Techniques for Verifying the Accuracy of Risk Measurement Models
[4] https://doi.org/10.2307/2527341 — Peter F. Christoffersen (1998), Evaluating Interval Forecasts
[5] https://doi.org/10.1016/j.jeconom.2018.10.008 — Andrew J. Patton, Johanna F. Ziegel & Rui Chen (2019), Dynamic semiparametric models for expected shortfall (and Value-at-Risk)
