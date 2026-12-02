# Guild replacement and plant-side allocation: retrospective analytic bound (2026-12-02)

## Scope

Empirical EGWEE only. This is an analytical transformation of previously verified EuPPollNet original-observation aggregate results, not a new original-row fit or a preregistered result. No new access to source data was available in this session (raw host DNS failed); do not claim raw-data replication. The four frames are overlapping, differently filtered subsets of one compilation, not independent confirmations. No main branch or EGWE theory changes.

## Estimand

Within an eligible native unit, let b and h be the observed normalized wild-bee and hoverfly visit allocations over the same plant categories, and define TV(b,h) = 0.5 sum_i |b_i-h_i|. This is the minimum fraction of visits that must be reassigned among plant labels to turn one normalized observed allocation into the other (not lost visits, plant fitness or causal counterfactual).

At a fixed total focal visitation count and fixed within-guild allocations, define mixture r(w) = w*b + (1-w)*h, where w is the bee fraction. For any two hypothetical mixture weights w0,w1,

TV(r(w0),r(w1)) = |w1-w0| TV(b,h).

JSD(b,h) <= ln(2) TV(b,h), in nats. Proof: set m_i=(b_i+h_i)/2 and t_i=|b_i-h_i|/(b_i+h_i) on the positive pooled support. JSD=sum_i m_i f(t_i), where f(t)=((1+t)ln(1+t)+(1-t)ln(1-t))/2, with continuous endpoint convention. Convexity f''(t)=1/(1-t^2)>0 and endpoints f(0)=0, f(1)=ln(2) imply f(t)<=t ln(2). Since sum_i m_i*t_i=TV, the inequality follows.

The previously reported excess JSD per unit E=JSD_observed - mean(JSD_null) is <= JSD_observed, even for negative E, because null JSD is nonnegative. Thus within each frame, the equal-programme mean observed TV is >= the published equal-programme mean E / ln(2). The same weighting gives a lower bound for the mean mixture TV when an identical absolute guild-share shift is imposed in every unit. This is a deterministic conservative bound on the empirical allocation, not an unbiased null-corrected TV estimator or evidence of a population-level biological replacement effect.

## Executed calculation (published aggregates)

| Frame | Units | Programmes | Mean E | Mean observed TV floor | TV floor under 0.50 absolute shift |
|---|---:|---:|---:|---:|---:|
| Native network | 311 | 39 | 0.23232269 | 0.33517079 | 0.16758540 |
| Same calendar day | 569 | 42 | 0.19918200 | 0.28735888 | 0.14367944 |
| Shared host taxa | 217 | 33 | 0.11835500 | 0.17075017 | 0.08537509 |
| Bloom-confirmed network-day | 213 | 18 | 0.18872731 | 0.27227595 | 0.13613798 |

For the bloom-confirmed frame, a hypothetical 50 percentage point shift in bee fraction with unchanged total visit count and unchanged within-guild plant-use distributions yields at least 13.61% reassignment of the focal visit allocation on average. This applies only where the specified fixed mixture change is feasible, e.g. 0.75 to 0.25, not an assumption that every observed network actually underwent such a shift. The corresponding full hypothetical replacement floor is 27.23%. Shared-host restriction has a different sample and renormalized plant support. Never interpret differences between these four floors as causal decomposition.

For reproducibility: each floor is computed by dividing the reported E by math.log(2); the half-shift floor is that value times 0.5. Additional pointwise checks using reported equal-unit raw JSD yield mean observed TV >=0.46170807 in the 311-network equal-network frame (raw JSD 0.32003165), and >=0.41387271 in the 213-day equal-day frame (raw JSD 0.28687470). These use different weighting than the programme-level quantities and should not be pooled. No new confidence intervals on TV were estimated.

Sources:
- PRIMARY_RESULT_20261118.md at guild partition branch 9ae4fd1aec458cc0d20046d3ba7b9a909ba9f081
- POSTPRIMARY_ROBUSTNESS_RESULT_20261118.md at same branch
- SUPPLY_CONDITIONAL_RESULT_20261118.md at supply branch 10b63105e81f7ffe64c94a6225277427b553e65a
- Original corrected interaction SHA256 6e4e5399338d530462d8683b53a5e564d48e287e423be420c07d8046815ef38a; 623,476 records.

## Next distinct macro test: realized compensation, not another partition p-value

Use the full corrected EuPPollNet source, with independently count-matched floral taxa and comparable effort. Lock design before fitting. Identify repeated samples at the same site, within season and with verified independent observation periods and comparable survey method, overlapping floral taxa, and measured flower supply. Define an observed visit share shift and total visitation rate change; do not interpret visit event totals as rates without effort. Compare plant allocation across paired periods using observed TV and the fixed-mixture counterfactual from period 0, with a symmetric period-1 reference sensitivity. A composition change from guild-share shift is only a descriptive decomposition; changes in within-guild allocation can attenuate or amplify it. Use programme-level holdouts/bootstraps; report eligibility and missing effort. If repeated comparable panels are absent, stop rather than treating pooled network/year samples as longitudinal. Outcome-blind rules for panel choice, effort, coverage and temporal separation remain to be frozen after source-only key audit.

No mechanism of adaptation, pollinator competition, effective pollen transport, reproductive compensation or fragmentation effect follows from the analytic bound. The important new empirical question is whether realized within-guild redistribution offsets the allocation disturbance implied by guild turnover at fixed total visitation. This would go beyond documenting guild partition itself. Source-only and exploratory stages must remain separated.
