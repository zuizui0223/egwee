# ECH02I — temporal environmental memory and functional recovery (2026-12-05)

**Completed, fixed theoretical mechanism test.** No empirical fit, measured compatibility, genetic warning validation or new independent biological replication. Preserve ECH02A–H and parent/directional-mutation work.

## Reproducibility

Frozen design `c0d032a99f567f4ea4395302e8cbfcf65a25bce2`; [verified Actions 47471334316](https://github.com/zuizui0223/egwee/actions/runs/47471334316), [artifact 15911896514](https://github.com/zuizui0223/egwee/actions/runs/47471334316/artifacts/15911896514), digest `sha256:e8766030b563284a058bfcc40a44046374d187fd660269e6964240dede9b42aa`. Aggregate receipt `ECH02I_EXECUTED_TEMPORAL_ENVIRONMENT_20261205.json` at commit `ae13a0992d5d309d26fa925ec19c5320459110eb`; full 1/5/10/20-generation traces and all contrasts in artifact. Exact 210 sorted demographic states ×2 environmental regimes = 420 augmented states; 24 cells, 16 temporal-memory contrasts. All 32 iid-limit checks, 96 constant-environment horizon checks, 56 archived D outputs, explicit augmented-kernel verification, probability mass and competing-event checks passed.

## Estimand

Two symmetric global regimes, survival means .45/.85, stationary regime probabilities .5/.5, arithmetic marginal mean .65. Probability of remaining in the current regime (1+r)/2, r=0,.5,.9. Expected regime run length 2,4,20 generations. The probability of an uninterrupted 20-generation run of either specified regime is .000000953674, .0021141413, .1886768013, respectively, identical for low and high. This is temporal autocorrelation of a synchronous environmental driver, not a persistent patch-quality gradient or measured annual weather. Conditional within-patch beta-binomial variation is independently redrawn given environment.

Same ECH02D model, c=.5 or 1, global mixing d=.25 or .75, within-patch shared-risk rho=0 or .5. Two configurations of eight adults: H=(2,2,2,2), L=(0,1,1,6). B counts patches containing >=2 adults (potential mates, NOT verified compatible mates). First functional loss from H: hit B<=1 by t. First recovery from L: hit B>=3 by t before B=0. Competing terminal event: hit B=0 before B>=3; under the model zero mating patches cannot produce future recruits and are not rescued by immigration. Recovery is a first-passage event, not persistence in the recovered state. Initial environment independent of chosen demographic configuration; conditional on low or high at time zero and average over the stationary environmental distribution. No conditioning on survival.

## Primary results at generation 20

Changes below compare r=.9 against r=0, in percentage points. Positive loss delta means worse, positive recovery delta means better.

| c | d | rho | Loss: stationary | Recovery: stationary | Recovery: start low | Recovery: start high |
|---:|---:|---:|---:|---:|---:|---:|
| .5 | .25 | 0 | -19.998 | +11.553 | -10.561 | +33.667 |
| .5 | .25 | .5 | -15.975 | +7.203 | -12.561 | +26.968 |
| .5 | .75 | 0 | -18.722 | -7.109 | -15.992 | +1.775 |
| .5 | .75 | .5 | -18.516 | -7.800 | -18.376 | +2.775 |
| 1 | .25 | 0 | -9.893 | -5.311 | -27.915 | +17.293 |
| 1 | .25 | .5 | -19.968 | +.256 | -20.261 | +20.772 |
| 1 | .75 | 0 | +2.090 | -10.153 | -20.780 | +.475 |
| 1 | .75 | .5 | -18.875 | -8.691 | -18.581 | +1.199 |

All eight conditional recovery changes are negative when started in the low regime and positive when started in the high regime, at both r=.5 and r=.9 versus iid. At r=.9, stationary-averaged loss declines in 7/8; recovery declines in 5/8. Joint beneficial 3, joint adverse 1, both probabilities decline 4. At r=.5: joint beneficial 3, joint adverse 2, same direction 3. These are fixed grid counts, not independent replicates. The average therefore masks the direction reversal in conditional recovery. The low- and high-start differences average exactly to the stationary result. Because environmental run-length laws are symmetric, the conditional recovery differences are compatible with differential biological transition opportunities and competing functional extinction. They are not proof of a universal ecological loss/recovery asymmetry or hysteresis.

Illustration c=.5,d=.75,rho=0: r=0 to .9 lowers the probability of losing function from H from .960057 to .772834, but also lowers first recovery from L from .766534 to .695446. Conditional recovery differences are -.159923 starting low, +.017747 starting high. Zero-before-recovery rises .233465 to .304554. Meanwhile L generation-20 census nonextinction increases .117933 to .285261. Thus even increased census persistence can coexist with reduced first recovery of function. The start states differ in arrangement, not census; this is not a reversible equilibrium or direct comparison of transition rates from the same initial state.

## Scope and stop

Known literature already establishes nonuniversal effects of temporally correlated environments on extinction risk and Allee dynamics (10.1006/tpbi.1997.1322; 10.1103/PhysRevE.87.032127; 10.1086/431286). Gong et al. 2025 (10.1086/735833) addresses demographic stochasticity and colonization/extinction. Our narrow addition is the exact comparison of equal-census functional initial configurations with competing first passages under fixed marginal environmental conditions. Do not claim novelty for colored noise or stochastic Allee effects. All model parameters and thresholds are illustrative. Strongly synchronized environmental variation; no age structure, immigration, empirical calibration, independent field programme, real S-locus or genetically compatible mates. Every closed finite chain eventually goes extinct. No universal prediction rule, genetic warning, or management threshold. Freeze this one fixed campaign. The next independent question, if pursued, is whether spatially asynchronous environmental histories or externally supplied recruitment alter this conditional direction pattern, with a new locked design rather than retuning I.