"""How to derive history-based estimates and interpret source fields, by lab ID."""

METHODS = {
    2: (
        r"100(P_t/P_{t-1}-1)",
        "Use adjusted closes for both prices P. The first date has no preceding observation; do not fill it with zero.",
    ),
    3: (
        r"100(S_t/S_{t-1}-1)",
        "Take adjacent adjusted SPY prices S. Calculate the QQQ return separately before comparing dates.",
    ),
    4: (
        r"N=\sum_{i\in W}1",
        "Group the supplied daily rows by week W. Count each row once, then check whether its prices were usable. A row count is not an exchange calendar.",
    ),
    5: (
        r"",
        "Read the split field on the event date. A recorded factor describes a corporate action, not a second adjustment to apply to the chart.",
    ),
    6: (
        r"D_q=\sum_{t\in q}d_t",
        "Group cash distributions d by quarter q. Check every supplied dividend field before adding dollars per share; omitted dates cannot be ruled out by this sum.",
    ),
    7: (
        r"I_t=100P_t/P_0",
        "Choose the shared base observation at time zero first. Divide each later adjusted price by its own starting price, then scale to 100.",
    ),
    9: (
        r"h=(t_{end}-t_{start})/3600",
        "Measure elapsed seconds between timezone-aware endpoints, then divide by the number of seconds in an hour. Converting both endpoints to Seoul leaves the duration unchanged.",
    ),
    10: (
        r"",
        "Keep the search rank and compare quoteType with EQUITY. A missing type remains unknown; a match is only a candidate until the listing is checked.",
    ),
    11: (
        r"",
        "Keep date and Yahoo symbol together as the key. Read the Korean-won closing quote for that listing; no currency conversion has happened yet.",
    ),
    13: (
        r"\frac{\sum_i V_i(H_i+L_i+C_i)/3}{\sum_i V_i}",
        "Within one session, average high, low and close for each bar. Weight by volume V and divide by cumulative volume. The printed edge rows alone cannot recover the intervening bars.",
    ),
    14: (
        r"",
        "Align the two listing calendars without filling prices. Inspect which close exists on each date before treating the row as a paired observation.",
    ),
    15: (
        r"",
        "Check timestamps before prices. Inspect the audit flags together: a duplicate date and an invalid price can affect the same row.",
    ),
    17: (
        r"",
        "Inspect the latest usable observation for each requested ticker. Keep the status with its date; a stale mark cannot stand in for a fresh return.",
    ),
    18: (
        r"100(r_i-r_{SPY})",
        "Use the same endpoints for the ETF and SPY. Subtract their decimal returns and convert to percentage points only after the coverage check.",
    ),
    19: (
        r"P/E_{forward}",
        "Interpret the provider’s multiple as price per unit of expected earnings. The lab reads a snapshot; the displayed ratio does not identify the forecast vintage.",
    ),
    20: (
        r"w_{\%}=100w",
        "Check that the supplied fractional weight w lies between zero and one. Convert it to percent without renormalizing the displayed subset.",
    ),
    21: (
        r"",
        "Keep each symbol paired with its exchange. A name match is not enough to identify an investable security, and the order of the response is not a ranking of quality.",
    ),
    23: (
        r"N=\sum_j 1_{\mathrm{present}(j)}",
        "Inspect the three calendar fields independently. Count nonmissing fields, not distinct dates or completed events.",
    ),
    26: (
        r"R=A/L",
        "Match current assets A and current liabilities L at the same reporting date. Divide only for positive liabilities. The ratio has no currency unit.",
    ),
    36: (
        r"100w_i",
        "Read each reported asset-class fraction w separately. Scale it to percent; an absent classification does not justify setting its exposure to zero.",
    ),
    37: (
        r"C_k=\sum_{i=1}^{k} w_i",
        "Order positions by reported weight. Add percentage weights through rank k. A partial known total is not a complete cumulative weight when values are missing.",
    ),
    39: (
        r"w_i/\max_j w_j",
        "Find the positive leader weight among the eligible peers. Divide each comparable weight by it. One means parity with the leader, not ownership of the entire industry.",
    ),
    40: (
        r"\sum_{i=1}^{k}\min(w_{i,A},w_{i,B})",
        "Match symbols first. Take the smaller disclosed weight for each shared position and accumulate it once. Undisclosed holdings can change total overlap.",
    ),
    46: (
        r"100\sqrt{252}\,s_{20}",
        "Build 20 adjacent adjusted returns, compute their sample standard deviation s and annualize. Twenty returns need 21 usable prices.",
    ),
    49: (
        r"N=\sum_t 1_{A_t,B_t\ \mathrm{valid}}",
        "Form returns before matching the two assets. Count dates with both returns present. A missing price can invalidate two adjacent returns.",
    ),
    50: (
        r"\beta=\frac{\mathrm{Cov}(Q,S)}{\mathrm{Var}(S)}",
        "Pair QQQ returns Q with SPY returns S. Center both on those dates. Divide their covariance by SPY variance only when SPY varies.",
    ),
    51: (
        r"100[\prod_t(1+r_t)-1]",
        "Convert each decimal return r into a wealth factor. Multiply in sequence, subtract the starting dollar and convert to percent. A sum of returns omits compounding.",
    ),
    54: (
        r"100\sqrt{\frac{252}{n}\sum_t\min(r_t,0)^2}",
        "With a zero target, keep negative returns and replace gains with zero. Divide by all n observations before taking the annualized square root.",
    ),
    55: (
        r"\sum_t 1_{L_t\ge q_{0.95}}",
        "Convert returns to losses L. Find the empirical 95th percentile q, then count losses at or above it. Ties can change the count without changing the chosen percentile.",
    ),
    56: (
        r"",
        "Compound each eligible five-session window. Compare outcomes, then read the end date of the worst window. Its start date and overlap with nearby windows matter.",
    ),
    57: (
        r"",
        "Walk through closes in order. Reset the underwater count at a new or recovered peak; otherwise increment it. The final count can be smaller than the longest spell.",
    ),
    58: (
        r"\sqrt{\frac{1}{n}\sum_t D_t^2}",
        "Compute each drawdown D in percent from the running peak. Include the zero depths at peaks. Square, average and take the square root to restore the original units.",
    ),
    59: (
        r"N_k=n-k",
        "For a complete series of n returns, shifting by k drops k pairs at the edge. Count only valid pairs if gaps remain. The absolute-return comparison uses the same lag.",
    ),
    60: (
        r"\lfloor n/5\rfloor",
        "Start at the chosen alignment and retain complete five-return blocks only. Recount after shifting the starting point; do not use a partial final block.",
    ),
    61: (
        r"v_{t+1}=\lambda v_t+(1-\lambda)r_t^2",
        "Blend prior variance v with the latest squared return. Take the square root for volatility. The last input date must precede the forecast outcome.",
    ),
    63: (
        r"100\sqrt{252}(1.4826)\,\mathrm{median}(|r-m|)",
        "Find the median return m. Take the median absolute distance from m, apply the normal-reference factor and annualize. The factor is a convention, not a normality test.",
    ),
    64: (
        r"100\frac{\sum_{r_t<0}r_t^2}{\sum_t r_t^2}",
        "Square daily returns. Divide the sum on losing days by the sum on all days. A few large losses can dominate despite a low frequency of losses.",
    ),
    66: (
        r"\sqrt{(\gamma_0+2\sum_k w_k\gamma_k)/n}",
        "Center returns, estimate lag covariances γ and apply Bartlett weights w. Divide long-run variance by the observation count n, take the root and convert to basis points.",
    ),
    67: (
        r"",
        "Choose the block length before resampling. Draw consecutive observations with wraparound and compare the resulting sample means. The block length is an input, not a fitted return.",
    ),
    68: (
        r"\sum_t 1_{r_{SPY,t}\le q_{0.10}}",
        "Find the SPY lower-decile cutoff and count all qualifying SPY dates, including ties. This is the denominator for conditional co-occurrence, not the joint count.",
    ),
    69: (
        r"",
        "Partition the aligned returns by the stated market condition. Count pairs within each subset before fitting beta. A smaller subset can also have less benchmark variation.",
    ),
    70: (
        r"100\sqrt{252}\,s(r_Q-\beta r_S)",
        "Estimate beta on the earlier segment and freeze it. Subtract the fitted SPY exposure from QQQ returns, then measure sample volatility on the evaluation segment.",
    ),
    71: (
        r"",
        "Use only the preceding window for each loss threshold. Count dates with an eligible forecast and outcome; the warm-up window is not part of the denominator.",
    ),
    73: (
        r"L_i^*=L_i\sigma_{next}/\sigma_i",
        "Divide each past loss by its prior volatility estimate, then apply the new forecast. Rank the resulting scenarios and average the prescribed worst tail mass.",
    ),
    81: (
        r"100\times252\bar r",
        "Average the daily decimal returns, then multiply by 252 and convert to percent. This estimate does not describe a compounded wealth path.",
    ),
    82: (
        r"w^T\Sigma w=\sum_{i,j}w_iw_j\Sigma_{ij}",
        "Apply both portfolio weights to each annual covariance. Count a diagonal once and combine both symmetric off-diagonal terms for a distinct pair.",
    ),
    83: (
        r"\sigma_p=\sqrt{w^T\Sigma w}",
        "Keep weights and individual risks fixed. Rebuild the covariance matrix for each correlation assumption, then take the root of portfolio variance.",
    ),
    85: (
        r"W_t=W_{t-1}(1+w^Tr_t)",
        "Multiply starting wealth by each interval’s portfolio growth factor. Reset weights at the specified intervals; the buy-and-hold comparison allows weights to drift.",
    ),
    86: (
        r"w_i=\frac{1/\sigma_i}{\sum_j1/\sigma_j}",
        "Invert each positive volatility, then normalize across the whole portfolio. Equalizing these scaled exposures ignores pairwise correlations.",
    ),
    89: (
        r"\kappa=\lambda_{max}/\lambda_{min}",
        "Blend the covariance matrix with its diagonal. Compare the largest and smallest eigenvalues. A tiny positive denominator signals sensitivity to estimation noise.",
    ),
    90: (
        r"100\lambda_i/\sum_j\lambda_j",
        "Order the eigenvalues of the selected matrix. Divide one by their sum. Changing from correlation to covariance also changes what the sum measures.",
    ),
    91: (
        r"w^*=\frac{v_B-c}{v_S+v_B-2c}",
        "For stock and bond variances v and covariance c, minimize the two-asset variance. Check the denominator and apply the permitted weight interval before reporting stock exposure.",
    ),
    92: (
        r"b_i=\frac{w_i(\Sigma w)_i}{w^T\Sigma w}",
        "Start with the target budget b. Solve for positive weights and check the implied risk share against the target. A risk budget is not a capital allocation.",
    ),
    94: (
        r"w=(x,1-x,0)",
        "Sweep the stock fraction x against bonds. Apply the covariance matrix to each mix, then take the square root of variance. Gold has zero weight along this edge.",
    ),
    95: (
        r"\min_w w^T\Sigma w",
        "Search the stock–bond grid first. Add gold without removing the old candidates, then compare the minimum volatility in each feasible set.",
    ),
    96: (
        r"\mu_p=w^T\mu",
        "Multiply estimated annual means by portfolio weights and add. Sort candidates by risk and retain a point only when it improves on the best mean available at lower or equal risk.",
    ),
    97: (
        r"w^T\mu\ge m",
        "Keep only portfolios whose estimated mean reaches floor m. Minimize variance among survivors. If no portfolio qualifies, volatility is unavailable rather than zero.",
    ),
    98: (
        r"U=w^T\mu-\frac{\gamma}{2}w^T\Sigma w",
        "Express returns as decimals. Subtract the variance penalty at risk aversion γ and select the highest utility. Report the selected portfolio’s volatility, not its utility.",
    ),
    100: (
        r"\mu_p=y\mu_f+(1-y)r_c",
        "Put fraction y in the selected risky fund with mean μ and the remainder in cash at rate r. Use funded weights rather than the request if the fund is unavailable.",
    ),
    102: (
        r"S=(\mu_p-r_c)/\sigma_p",
        "Screen the risky mixes under each cap. Compare excess mean per unit of positive risk. A cash-only outcome does not have a Sharpe ratio of zero.",
    ),
    103: (
        r"\pi=4\Sigma w",
        "Multiply the annual covariance matrix by the policy weights. Scale each exposure by risk aversion four to infer the corresponding excess return.",
    ),
    105: (
        r"\Sigma_a=(1-a)\Sigma+a\,\mathrm{diag}(\Sigma)",
        "Reduce off-diagonal covariances while keeping individual variances fixed. Recalculate the weights and measure their volatility under the specified estimate.",
    ),
    107: (
        r"",
        "End both lookbacks at the same information cutoff. Fit separate covariance matrices, solve each allocation and compare stock weights. Extra history changes the estimate, not the decision date.",
    ),
    108: (
        r"100\sqrt{252}\,s(w^Tr_t)",
        "Keep the fitted weights fixed as daily targets. Compute later gross portfolio returns and annualize their sample standard deviation. Do not refit on the evaluation dates.",
    ),
    109: (
        r"W_{net}-W_{equal,net}",
        "Find the equal-weight row for the same test dates. Subtract its ending wealth after fees from the selected book’s ending wealth after fees.",
    ),
    110: (
        r"P_{t-21}/P_{t-252}-1",
        "Use a shared starting close and stop 21 intervals before the decision date. Rank those returns across the eligible assets, not through time.",
    ),
    111: (
        r"\sum_t(r_{Q,t}-a-br_{S,t})",
        "Estimate intercept a and beta b on the earlier 126 returns. Freeze them and sum 21 later residuals. Convert to percentage points; this is not compounded wealth.",
    ),
    112: (
        r"z_t=(r_t-\bar r_{prior})/s_{prior}",
        "Estimate the sample mean and standard deviation before adding today’s return. Use the prior scale in the denominator, not one enlarged by today’s shock.",
    ),
    113: (
        r"1+e_{t-2}r_t",
        "Use the signal e from two closes earlier for the delayed interval. Multiply the growth factors over the full path, including dates omitted from the compact output.",
    ),
    114: (
        r"",
        "Update the position only after an entry or exit condition changes it. Carry the state between signals, then shift by two observations to identify exposure during the interval.",
    ),
    116: (
        r"\mathrm{corr}(\mathrm{rank}(s),\mathrm{rank}(r))",
        "Rank signals s and later returns r across the same assets. Correlate those ranks on one signal date. All-tied inputs cannot identify a correlation.",
    ),
    117: (
        r"",
        "Form adjacent pairs in time order. Group by the first state and count eligible successors. The final observation cannot supply its own next state.",
    ),
    118: (
        r"100(P_{t+6}/P_{t+1}-1)",
        "Detect the event on day t using the prior threshold. Enter at the following close and measure five intervals to the exit. Exclude the triggering loss.",
    ),
    119: (
        r"\beta_j\bar f_j",
        "Multiply each fitted loading by that factor’s mean, then express the contribution in basis points. Include the intercept separately when reconciling the fitted mean.",
    ),
    121: (
        r"",
        "Assign each eligible outcome to a chronological fold. Count actual scored observations, not the requested fold width. The final fold can be shorter.",
    ),
    123: (
        r"",
        "Partition the active return history into the specified blocks. Apply one random sign to the whole block, not to each observation, before aggregating the simulated mean.",
    ),
    124: (
        r"",
        "Compare candidate lookbacks only on their common training dates. Freeze the selected window before evaluating the later segment. A lookback is a rule setting, not a performance statistic.",
    ),
    128: (
        r"100\sqrt{252}\,s(e_t r_t)",
        "Set exposure e from an earlier volatility estimate. Multiply by the subsequent asset return and measure realized variation across the resulting portfolio returns.",
    ),
    130: (
        r"10000(P_t/P_{t-5}-1)",
        "Measure five adjusted-price intervals ending at the signal close. Convert the simple return to basis points. The next opening price belongs to the execution step.",
    ),
    131: (
        r"",
        "Compute distances to the query using the training transformation. Sort earlier neighbors by distance and read each neighbor’s outcome date before averaging subsequent returns.",
    ),
    132: (
        r"\sqrt{\frac{1}{n}\sum_t(\hat r_t-r_t)^2}",
        "Subtract actual returns from forecasts on common test dates. Square each error, average and take the root. Express both inputs in percentage points for this output.",
    ),
    133: (
        r"",
        "Place each test forecast in one probability band. Count individual observations in that band before comparing its average forecast with the observed success rate.",
    ),
    135: (
        r"",
        "Freeze centers fitted on training features. Assign each later observation to its nearest center and count assignments. A large count alone says nothing about distance from training support.",
    ),
    136: (
        r"\frac{1}{n}\sum_t(p_t-y_t)^2",
        "Use the training baseline probability p for each later binary outcome y. Square errors before averaging within each fold. Lower loss indicates better probability accuracy.",
    ),
    180: (
        r"",
        "Match the expiry and strike before comparing call and put volatility. Inspect the pair status first. A rejected near-zero quote must not create an apparent volatility gap.",
    ),
    181: (
        r"",
        "Read the actual days supplied for the chosen expiry. A short or long target selects a contract; it does not replace that contract’s actual time to expiry.",
    ),
    186: (
        r"100(y_t-y_{t-1})",
        "Read adjacent ten-year yield quotes in percent. Subtract the previous level and multiply the percentage-point change by 100 to express it in basis points.",
    ),
    194: (
        r"P(1-D\Delta y)-P_{exact}",
        "Use the starting price P and modified duration D to approximate the shocked price. Subtract the fully repriced value. Positive error means the linear estimate was too high.",
    ),
    199: (
        r"x_s+x_l=V",
        "Match total market value V with short and long sleeves. Add the dollar-duration equation and solve both together. Check the hedge status before relying on the solution.",
    ),
    200: (
        r"V_s+V_l-L_5-L_{10}^{shock}",
        "Keep the hedge wings fixed under this isolated twist. Reprice the ten-year liability and subtract both obligations from the asset value.",
    ),
    204: (
        r"\mathrm{Cov}(a_i,\sum_j a_j)",
        "Form total active return from the sleeves. Take each sleeve’s covariance with that total. Summing the contributions restores tracking variance, not tracking volatility.",
    ),
    211: (
        r"(W-D)(1+r)",
        "Pay the funded amount D out of starting wealth W first. Apply return r to the remainder. Track any unpaid amount separately rather than allowing negative assets.",
    ),
    212: (
        r"W_t=\max(0,W_{t-1}(1+r_t)-1)",
        "Apply each return and then attempt the dollar withdrawal. Run the same recursion in reverse return order, keeping the cash-flow schedule unchanged.",
    ),
    213: (
        r"",
        "Compare the fixed dollar request with one percent of opening wealth. Separate the amount actually paid from the shortfall. The fixed request need not be fully funded.",
    ),
    214: (
        r"",
        "Mark the equity position, draw from cash first and sell only enough equity for the remainder. Carry the unused reserve to the next date; do not replenish it silently.",
    ),
    221: (
        r"",
        "Open the article metadata and inspect the related ticker list. Keep an absent list distinct from a supplied list without the requested ticker.",
    ),
    222: (
        r"",
        "Read the headline against the lab’s scoring rules. Check whether a score exists before averaging; the label describes text, not the company’s future earnings.",
    ),
}
