# ECH02E — matched survivor budget, distribution carryover and repeated shared risk

Date: 2026-12-02. Theoretical scenario extension of ECH02D; no new empirical fit, no alteration to the parent or mutation-direction theory.

## Execution and provenance
Frozen protocol `86984936725e199c35ed11df6773e5198d87e1a7`; [verified Actions run 46896220635](https://github.com/zuizui0223/egwee/actions/runs/46896220635), [artifact 15612420751](https://github.com/zuizui0223/egwee/actions/runs/46896220635/artifacts/15612420751), digest `sha256:b034f73f0bdee8cd02d25f8d6fd73078eaa5c1145c167bc6ce4c8b0a1d620b16`. Aggregate receipt `ECH02E_EXECUTED_MATCHED_BUDGET_CARRYOVER_20261202.json` at `6248308f506662d6ade5e268e9935f58e7d8fac3`. All 216 cells, 144 initial-distribution contrasts and 96 factorial contrasts completed; 504 original ECH02D endpoint values reproduced within 1e-10, and normalization, exact ordered enumeration, hypergeometric initial reference, full-mixing boundary and additive decomposition checked. Complete trajectories and secondary contrasts are in the artifact. No Monte Carlo or parameter optimization.

## Mechanism and conditional estimand
Start from four equally stocked six-candidate patches. Independent beta-binomial survival counts across patches with common mean p0=K/24 and scenario preconditioning ICC rho_i; condition exactly on K=8 or 16 realized survivors. Sorted initial-state law is the product of count probabilities times state multiplicity, normalized over states with total K. This is an equal-budget conditional comparison, not the unconditional effect of survival dependence on recruitment number. K=8 and 16 are hypothetical, and the initial mean differs between budgets; it is fixed across exposure within a budget. Same subsequent ECH02D kernel at c=.15,.5,1, d=0,.25,.75,1, rho_f=0,.2,.5, mean survival .65. Shared risk is redrawn every generation; no persistent environmental quality or measured genetic compatibility.

| K | rho_i | Expected occupied patches | Expected local pairs | E[mating-enabled supply] at c=.5 |
|---:|---:|---:|---:|---:|
| 8 | 0 | 3.762014 | 6.086957 | 4.614781 |
| 8 | .2 | 3.261883 | 8.522436 | 5.319522 |
| 8 | .5 | 2.578115 | 12.363979 | 6.194936 |
| 16 | 0 | 3.999168 | 26.086957 | 13.898377 |
| 16 | .2 | 3.946652 | 28.522436 | 13.933379 |
| 16 | .5 | 3.623867 | 32.363979 | 14.335794 |

At K=8, rho_i=.5 decreases expected occupancy by 31.47% and doubles local pairs, increasing f at c=.5 by 34.24%. At K=16, the same exposure increases local pairs but increases f by only 3.15% at c=.5; at c=1 it decreases f from 15.973372 to 15.695549. Pair counts alone do not determine the nonlinear mating supply. No empirical ICC is estimated.

## Fixed factorial decomposition
For endpoint Y=Pr(N20>0), A=Y(ri,0)-Y(0,0), B=Y(0,rf)-Y(0,0), I=Y(ri,rf)-Y(ri,0)-Y(0,rf)+Y(0,0); total=A+B+I. At ri=rf=.5:

| K | c | d | Baseline Y | Initial only Y | Renewed only Y | Both Y | A (pp) | B (pp) | I (pp) | Total (pp) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | .5 | 1 | .389449 | .482292 | .420006 | .474931 | +9.2843 | +3.0557 | -3.7918 | +8.5482 |
| 16 | .5 | 1 | .597204 | .598436 | .535740 | .536433 | +.1233 | -6.1464 | -.0539 | -6.0771 |
| 8 | .5 | .25 | .166715 | .175641 | .096674 | .097893 | +.8925 | -7.0042 | -.7706 | -6.8822 |
| 16 | .5 | .25 | .321754 | .307526 | .148272 | .143547 | -1.4228 | -17.3482 | +.9503 | -17.8208 |
| 8 | 1 | 0 | .607964 | .509604 | .018200 | .013585 | -9.8361 | -58.9764 | +9.3745 | -59.4379 |

Of 144 initial-distribution contrasts at fixed future rho, 30 showed reduced expected occupied patches but increased mating-enabled supply at generation one. At generation 20, 62 contrasts in Pr(N>0) were positive, 60 negative, and 22 numerical zero (tolerance 1e-10). With a descriptive 1 percentage-point scale, 12 gains >1pp, 17 losses >1pp, and 115 within +/-1pp. Of 96 combined-exposure contrasts, 8 gains >1pp, 56 losses >1pp, 32 within +/-1pp. Split: K=8 gains/losses/small 8/24/16; K=16 0/32/16. These counts describe the fixed parameter grid, not probabilities of effects in nature; 1pp is not a significance criterion. Renewed risk can overwhelm, preserve, or reverse initial carryover, and the effects need not add without interaction.

## Theory bridge and claim limits
At fixed K, the distribution-mediated change is exactly (pi_ri - pi_0) T^t g. A general sign needs an ordering of the downstream value function; the grid supplies counterexamples to universal benefit/harm of concentration. Equal total N does not imply equal mating-enabled supply at full offspring mixing, even at c=1 if singleton patches occur. The result concerns an absorbing finite closed chain, not asymptotic persistence, natural demographic thresholds, a measured S-locus, or a causal decomposition of Echinacea. ECH02B/C motivated the hypothetical exposure but did not validate this dynamic kernel. Relevant prior art on clustering and Allee effects is retained in ECH02D. No claim of mathematical novelty for conditional probability, beta-binomial mixing, or the factorial identity.

Next discriminating theoretical step: derive a concentration-sensitive value-function criterion at fixed K, testing whether occupancy, pair counts, and the actual nonlinear f predict the sign of carryover across the existing parameter grid. Freeze any new criteria before evaluating additional grids, and distinguish analytical ordering from empirical evidence.
