# FA02 — temporal ordering of pollen and offspring interruptions

2026-12-09. Original numerical/theoretical calculation, **not empirical validation**. The v0.3 manuscript, earlier A–J results, FA01 and all empirical support stops are unchanged. Design frozen at 5edaef386ab6dad6253d5948585d92b92c93defa; [full exact receipt](https://github.com/zuizui0223/egwee/blob/67c0ad97d7021b0907996ab48b7355f83a2fb488/research/molecular_conservation/FA02_EXECUTED_ROUTE_ORDER_20261209.json) (blob 890ea54f73ad885fa2ccc18f93b3c337c1c08353). Direct deterministic JavaScript execution, not GitHub Actions. Exact 210-state sorted transition matrix; 2401 ordered destination configurations aggregated. All 96 FA01 reference endpoint values reproduced, maximum difference 1.887379141862766e-15; maximum transition row mass error 2.3314683517128287e-15, mean error 2.1316282072803006e-14, forward mass error 5.551115123125783e-15, tested permutation error 2.7755575615628914e-17, census-overlap identity residual 1.1657341758564144e-15. All 24 prescribed comparisons completed. No other parameter/horizon selection. Full state and census distributions retained in JSON.

## 1. Matched-exposure ordering, the main comparison

P = pollen-only (m=.1,d=0); S = offspring-only (m=0,d=.75); Z = neither; O = both. A = SSSPPPZZ, B = PPPSSSZZ; both are followed by O ten times. Equal total exposure to each route (3 steps open, 5 steps closed before restoration), equal initial and final conditions. This is an interruption swap, not monotone permanent fragmentation. Initial H=(2,2,2,2), L=(0,1,1,6), both N=8; T=(0,0,1,1), N=2, structural test. R=4, p=.65, four patches, capacity 6; c=.5 or 1, shared-risk rho=0 or .5. Primary endpoint is probability of attaining B>=3 at any time from t=8 through 18 inclusive, before N<=1 under restored O. B counts patches with at least two adults. Already-at-target states at reopening count as success at time zero; a separate column records the difference in probability of NEW attainment after reopening, weighted by all original trajectories, not conditioned on survival or needing recovery. This geometric endpoint is not measured compatible fertilization or durable recovery.

| Initial | c | rho | A attainment (%) | B attainment (%) | A-B (pp) | A-B new attainment (pp) | Common census (pp) | Unmatched census (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 0.5 | 0 | 46.6913 | 60.7952 | -14.1040 | 3.0203 | 0.8181 | -14.9221 |
| L | 0.5 | 0 | 59.9435 | 33.0585 | 26.8850 | 19.3140 | 0.1704 | 26.7146 |
| T | 0.5 | 0 | 0.0000 | 0.1697 | -0.1697 | -0.1134 | 0.0000 | -0.1697 |
| H | 0.5 | 0.5 | 30.5766 | 46.1956 | -15.6190 | -7.2977 | 0.5637 | -16.1827 |
| L | 0.5 | 0.5 | 35.6895 | 25.7846 | 9.9049 | 12.7748 | 0.2679 | 9.6370 |
| T | 0.5 | 0.5 | 0.0000 | 0.2471 | -0.2471 | -0.2021 | 0.0000 | -0.2471 |
| H | 1 | 0 | 98.5299 | 98.9147 | -0.3848 | 11.4979 | 0.0152 | -0.4000 |
| L | 1 | 0 | 96.8188 | 87.5948 | 9.2240 | 8.1319 | -0.0132 | 9.2372 |
| T | 1 | 0 | 0.0000 | 3.3465 | -3.3465 | -1.1057 | 0.0000 | -3.3465 |
| H | 1 | 0.5 | 62.3139 | 76.5387 | -14.2248 | 0.3151 | 0.2160 | -14.4408 |
| L | 1 | 0.5 | 60.2119 | 55.9855 | 4.2265 | 13.0460 | 0.1506 | 4.0759 |
| T | 1 | 0.5 | 0.0000 | 2.5696 | -2.5696 | -1.9442 | 0.0000 | -2.5696 |

H: all 4 comparisons favor B (A-B from -15.6190 to -0.3848 pp). L: all 4 favor A (+4.2265 to +26.8850 pp). This is a fixed-grid sign contrast, not a universal ordering theorem. H has local mating opportunities already spread across all patches; L is dominated by a locally dense source with two singletons. Seed movement can help redistribute the dense source early, whereas pollen-only access without seed mixing can initially sustain reproduction in occupied patches; these are model-consistent interpretations, not separately identified pathways from the numerical contrast. The first-attainment endpoint includes retained high-coverage states at restoration. In particular H's new-attainment component alone does not give the same uniform direction; some histories already attain the target more frequently at reopening. The terminal t18 target probability is also retained in the receipt, and its sign agrees with the full t8–18 endpoint in all eight main H/L comparisons.

The ordered operator products need not commute: delta_x T_S^3 T_P^3 T_Z^2 differs from delta_x T_P^3 T_S^3 T_Z^2. T illustrates an exact structural obstruction: S first cannot produce offspring from two singletons; at least one positive-probability trajectory with P first generates a local pair and later reaches the target under O. In the four T comparisons, recovery is zero for A and positive but small for B (0.16965–3.34647%). This is conditional on the closed nonoverlapping obligate-outcrossing model and the chosen movement laws. No claim of novelty for noncommutativity or general path dependence.

## 2. Does the difference survive census matching?

At t8, use w_k=min(p_A(k),p_B(k)), with p the census distribution and v the conditional O first-attainment probability given census. The exact identity for the A-B contrast is sum w_k(v_A-v_B) plus sum[(p_A-w_k)v_A-(p_B-w_k)v_B]. The overlap contribution is not a causal mediator; it compares differently selected populations within common census support, and residual includes configuration values on unmatched mass. In all eight primary H/L comparisons, the absolute common-census contribution is <=0.819 pp, whereas the absolute unmatched contribution is 0.4000–26.7146 pp. Normalized common-viable-overlap value contrast ranges from -0.0155 to 1.5373 pp. Thus large total order contrasts are associated mainly with different census distributions rather than a large residual within common census mass in this example. This is a bounded descriptive finding, not proof of purely demographic mediation. T has no shared viable census support; conditional comparison is undefined, not zero.

Counterexample to ordering by mean census: at L,c=1,rho=.5, A has lower expected N at restoration (4.41253 vs 5.17884) but higher first attainment (.602119 vs .559855) and census nonextinction (.684461 vs .604696). An average alone cannot replace the full census distribution. Identical complete state x at reopening implies identical O value function; no intrinsic memory variable or ecological hysteresis is demonstrated. The history effect is carried by the distribution of demographic states.

## 3. Secondary permanent sequential closure

A = SSSZZZZZ, B = PPPZZZZZ, followed by O ten times. Same elapsed time and final closure, but unequal pollen and seed exposure duration; this is NOT a pure order test.

| Initial | c | rho | A attainment (%) | B attainment (%) | A-B (pp) | A-B new attainment (pp) | Common census (pp) | Unmatched census (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 0.5 | 0 | 38.8367 | 46.2469 | -7.4102 | -8.2146 | -0.1282 | -7.2821 |
| L | 0.5 | 0 | 50.4585 | 23.5412 | 26.9173 | 16.6764 | -1.4821 | 28.3994 |
| T | 0.5 | 0 | 0.0000 | 0.1375 | -0.1375 | -0.1375 | 0.0000 | -0.1375 |
| H | 0.5 | 0.5 | 26.4029 | 21.6938 | 4.7091 | 4.1415 | -0.1091 | 4.8183 |
| L | 0.5 | 0.5 | 30.9814 | 10.0858 | 20.8956 | 19.7798 | -0.1400 | 21.0356 |
| T | 0.5 | 0.5 | 0.0000 | 0.0982 | -0.0982 | -0.0982 | 0.0000 | -0.0982 |
| H | 1 | 0 | 97.5435 | 96.0276 | 1.5158 | -10.4660 | -0.0325 | 1.5483 |
| L | 1 | 0 | 95.4577 | 76.5940 | 18.8637 | -30.9878 | -0.1113 | 18.9749 |
| T | 1 | 0 | 0.0000 | 2.6730 | -2.6730 | -2.6730 | 0.0000 | -2.6730 |
| H | 1 | 0.5 | 55.1904 | 41.9443 | 13.2460 | 11.3345 | -0.0715 | 13.3176 |
| L | 1 | 0.5 | 53.1283 | 24.2433 | 28.8850 | 26.2359 | -0.0929 | 28.9778 |
| T | 1 | 0.5 | 0.0000 | 0.8899 | -0.8899 | -0.8899 | 0.0000 | -0.8899 |

For H, A wins in 3/4 settings (one negative contrast); for L, A wins in all four. T remains zero for A and positive for B. The H pattern differs from the matched-exposure design. Consequently, the matched order effect cannot be generalized to cumulative loss without controlling exposure durations and demographics. Do not label the two histories urban versus island fragmentation without independent measurements of actual route changes.

## 4. Decision

Retain this bounded structural extension as a separate result, not a substitute for an empirical main result. It sharpens the proposed field experiment: distinguish pollen access, seed arrival, establishment, and the timing of pathway interruptions, with fixed initial abundance/arrangement and complete denominators. Main limitations: no age structure, immigration, selfing, measured genetics, empirically calibrated movements or independent biological evidence; only finite geometric target attainment, not durable persistence. The route swaps and durations were chosen as transparent hypothetical settings, not fitted to any population. Stop this numerical test; no more duration search or automatic rerun. Main, parent theory, and v0.3 figures stay unchanged.
