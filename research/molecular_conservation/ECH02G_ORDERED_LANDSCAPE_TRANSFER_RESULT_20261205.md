# ECH02G — ordered landscapes: prospective stress test of the one-generation diagnostic

Date: 2026-12-05. Independent theoretical kernel extension, not an independent field dataset or a fitted ecological model.

## Verified calculation

Frozen protocol: `93eac287f76a6071083b77a410d834c1d90db5bd`. [Actions run 47469598470](https://github.com/zuizui0223/egwee/actions/runs/47469598470) completed successfully; [artifact 15911007144](https://github.com/zuizui0223/egwee/actions/runs/47469598470/artifacts/15911007144), SHA256 `ae89d834fa874b24918b5d175051173c1f2cc708736ea696a8814f5a0b61c4d6`. Aggregate receipt `ECH02G_EXECUTED_ORDERED_LANDSCAPE_TRANSFER_20261205.json`, commit `5d2c9bf9feb5fc43a9c4a39d13f4acd731904bab`. The complete per-kernel counts are in the artifact, together with the aggregate summaries and counterexamples.

Preserved ECH02D/E/F biology. Two new dispersal graphs (path and central bottleneck), three fixed mean-survival profiles (homogeneous, blocked, alternating), c=.15,.5,1; d=.25,.75; within-patch shared-risk rho=0,.5. Four patches x six candidate slots; mean patch survival .65 for every profile. Persistent fixed patch differences, with survival probabilities independently redrawn across patches and generations. No temporally autocorrelated random environment tested. Exact ordered 2401-state chain; no inappropriate exchangeability/lumping. Reproduced 168 D outputs under old uniform homogeneous kernels; representative full ordered-to-sorted transition aggregations checked. All 72 new kernels, 79,488 transfer comparisons and 288 matched-budget initial-distribution comparisons completed.

## Spatial certificate

For effective fixed dispersal matrix W, transfer a->b changes offspring pressure in patch i by R(G W_ib-L W_ia). Coordinatewise nondecreasing/nonincreasing pressure permits the same-slot monotone coupling after the first generation when future risk law is shared and state-independent. There were 26,784 nondecrease certificates and 52,704 undecided comparisons; no nonincrease/equality certificates in this particular sparse graph and transfer grid. All 241,056 certified endpoint/horizon checks passed with zero violation. The guarantee is sufficient, not necessary. The noncertified cases include all 636 appreciable wrong-direction next-adult predictions.

## Fixed diagnostic comparison

The target is the sign of the difference in finite-horizon Pr(N20>0). Numerical zero tolerance 1e-10; the appreciable subset |difference|>.01 is inherited from F and is descriptive, not an inferential threshold.

| Rule | All 77,079 nonzero edges: correct/wrong/abstain | 18,754 appreciable edges: correct/wrong/abstain |
|---|---|---|
| Expected next adults with true patch-specific p | 67,673/9,406/0 | 18,118/636/0 |
| One-generation nonextinction | 63,539/7,747/5,793 | 18,314/438/2 |
| Total mating-enabled supply | 50,040/14,655/12,384 | 13,944/3,381/1,429 |
| Local pairs | 43,881/33,198/0 | 8,968/9,786/0 |
| Occupied patches | 0/25,990/51,089 | 0/7,620/11,134 |
| Next adults incorrectly assuming p=.65 everywhere | 62,987/14,092/0 | 17,595/1,159/0 |

For the appreciable transfer subset, the expected-next-adults rule retains 96.61% agreement. The 6,230 homogeneous landscape comparisons (both dispersal graphs) all agree, but heterogeneous profiles yield 636 failures: path/blocked 210/2,974, path/alternating 109/3,436, bottleneck/blocked 237/2,641, bottleneck/alternating 80/3,473. In the fixed tested grid, adding persistent quality heterogeneity breaks the earlier perfect appreciable-subset agreement; introducing barriers alone does not. This is not a general causal ranking of habitat quality and fragmentation.

The distribution-level transfer test also breaks the perfect earlier agreement: of 282 nonzero carryovers, 242 correct, 40 wrong; of 99 appreciable carryovers, 94 correct, 5 wrong. One-generation nonextinction agrees in 98/99 appreciable carryovers. Local pairs agree in only 5/99, total mating supply in 13/99. Occupancy happens to agree in 94/99 for this carryover distribution, but fails as an individual-transfer direction indicator and is not a universal rule. These are deterministic model comparisons, not independent samples or statistical prediction accuracy in nature.

## Strongest counterexamples

1. Bottleneck, alternating quality [.45,.85,.45,.85], c=.5,d=.25,rho=0,K=8. Transfer (2,1,3,2)->(1,1,3,3) (one individual from first low-quality patch to last high-quality patch). Expected next adults falls 6.182395->6.101499 (-0.080896), but generation-20 nonextinction rises .585362->.749332 (+16.397 percentage points). Pressure changes [-3.75,-.25,.3125,4.6875], neither coordinatewise up nor down. Nonextinction at one generation rises .0003773. A scalar expectation cannot determine the future spatial state distribution.
2. Bottleneck, blocked quality [.45,.45,.85,.85], c=.5,d=.75,rho_f=0,K=8, initial shared-risk .5 versus 0. Expected next adults increases .169691, while generation-20 nonextinction decreases .781790->.711938 (-6.985 percentage points). This is a matched-total distribution contrast rather than a selected state transfer. As in E, initial quality was homogeneous by construction even when the subsequent landscape had heterogeneous quality.

## Interpretation / next stop gate

The exact next-generation expectation C*sum_i p_i(1-exp(-lambda_i/C)) remains a strong simple model diagnostic, but a persistent quality landscape makes it insufficient. The spatial pressure certificate survives. Do not replace F's frozen diagnostic after seeing G and call the replacement prospectively validated. A natural next structural question is whether an independently specified future-value weighting of the full next-state distribution, or a short horizon, explains the failure; any such follow-up must clearly separate retrospective construction from new validation. No temporal environmental autocorrelation, explicit genetic compatibility, empirical intervention effect, or natural genetic warning validated. Closed chain eventual extinction; finite horizon only. Original A–F outcomes and the closed parent/directional mutation programme remain unchanged.
