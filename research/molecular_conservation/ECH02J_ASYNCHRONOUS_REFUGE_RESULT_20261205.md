# ECH02J — accessible environmental refuges and functional rescue (2026-12-05)

**Completed frozen theoretical test.** No new field fit, molecular compatibility measurement, independent empirical validation, or warning indicator. Preserve A–I, parent criticality and directional-mutation companion.

## Execution and reproducibility

Protocol lock `16831335f10b78a5f2fd5a23c7480206fbb14003`. [Successful Actions run 47472165181](https://github.com/zuizui0223/egwee/actions/runs/47472165181); [artifact 15912700208](https://github.com/zuizui0223/egwee/actions/runs/47472165181/artifacts/15912700208), SHA256 `e98775256f0dcad100b8d627390f6f77d76f422f93a5ac28800dd85f96055126`. Aggregate receipt `ECH02J_EXECUTED_ASYNCHRONOUS_REFUGE_20261205.json`, commit `1c54b53fafad50a2a56ef83af0d997cb0066155e`. Full traces and 96 synchrony/96 persistence contrasts are in the artifact. Exact finite chain, 784 within-block-lumped demographic states and up to 3,136 augmented environment states. All 144 cells completed. Reproduced 480 archived I values at beta=1 and s=1, verified iid recursion, ordered destination enumeration and source permutation aggregation, probability mass, marginal environmental moments/correlations and competing first passages. All 48 one-step conditional-low monotonicity checks passed.

## Design

Four patches in two blocks, six candidate slots per patch; R=4, c=.5 or 1, d=.25 or .75, within-patch shared risk rho=0 or .5. Dispersal H_beta=(1-beta)*blockdiag(J2/2,J2/2)+beta*J4/4; effective W=(1-d)I+dH_beta. Beta=.1 (restricted cross-block mixing) or 1 (uniform mixture destination). Actual fraction sent across blocks is d*beta/2, not beta itself. Changing beta also redistributes within-block mixing and retention. This is a fixed matrix contrast, not a causal decomposition of field movement.

Each block has marginal mean survival .65, variance .04, low/high .45/.85, temporal autocorrelation r=0,.5,.9. Joint stationary regimes LL,LH,HL,HH with probabilities ((1+s)/4,(1-s)/4,(1-s)/4,(1+s)/4). At s=1 environments synchronous; s=0 independent at a time but not independent entire histories (common refresh); s=-1 opposite regimes, not deterministic year-by-year alternation. Joint refresh with probability 1-r preserves per-block lag-one correlation and run-length law. Landscape-wide environmental variance changes with s by design.

Same eight-adult starting states as I: H=(2,2,2,2) and L=(0,1,1,6). Potential-mating patches B contain at least two adults, not necessarily genetically compatible mates. Recovery from L is first B>=3 before first B=0. Loss from H is first B<=1. The initial functional source is the right block in L. Initial environment independent of demographic state except for explicit initial-source-regime conditioning. No conditioning on eventual survivors, immigration or forced rescue.

## Primary result: connectivity conditions the refuge benefit

At r=.9, compare s=-1 against s=+1. Deltas below are in percentage points; counts describe the frozen eight biological parameter combinations per beta.

| Cross-block mixing | Recovery starting in low source | Recovery starting in high source | Stationary-averaged recovery |
|---|---|---|---|
| Restricted beta=.1 | 4 positive / 4 negative; -1.078 to +11.176 pp | 8 negative; -25.534 to -9.718 pp | 8 negative; -10.651 to -1.430 pp |
| Unrestricted beta=1 | 8 positive; +26.637 to +49.123 pp | 8 negative; -17.143 to -.359 pp | 8 positive; +4.747 to +24.016 pp |

All eight matched difference-in-differences (anti-phase benefit with beta=1 minus benefit with beta=.1, initially low source) are positive, +25.308 to +49.527 pp. Absolute anti-phase recovery also rises under beta=1 in all eight. Hence the mere existence of a favorable block is not sufficient in this grid; functional accessibility matters. It is not generally beneficial to remove synchrony for an initially favorable source because synchronous favorable conditions can support recruitment in both blocks.

Example c=.5,d=.75,rho=0,r=.9, initially low source: restricted synchronous/anti recovery .083508/.125820; unrestricted synchronous/anti .396474/.887705. Anti-phase benefit +4.231 pp with restricted mixing versus +49.123 pp with unrestricted mixing; difference-in-differences +44.892 pp. In unrestricted anti-phase, probability of reaching zero before recovery falls from .603526 to .112286 relative to sync; generation-20 census nonextinction rises .045642 to .681734. These are first-passage and fixed-horizon probabilities, not durable recovery.

Persistence contrast (r=.9 vs r=0) conditional initially low source: synchronized 15/16 negative and one positive, s=0 all 16 negative, anti-phase 8 negative/8 positive. Conditional initially high source all 16 positive for each s. This grid does not establish a universal direction reversal, nor isolate temporal noise from demographic history.

## Interpretation and campaign boundary

The finite hypothetical test supports a specific interaction: spatially complementary environmental opportunity can alleviate functional loss/recovery constraints when dispersal allows access, even with identical marginal environmental quality and temporal autocorrelation. Known stochastic metapopulation/refuge and dispersal-rescue ideas are antecedents; no literature-priority claim. The 16 primary contrasts are not independent natural populations. Perfect anti-phase is an intentionally extreme benchmark; landscape-wide environmental variance changes, and the source history is artificially initialized. The model has no explicit genetics, observed compatible pollen, persistent adult survival, or empirically fitted parameter values. B=0 sterility and eventual extinction are consequences of the closed nonoverlapping-generation model. The result neither validates the original genetic early-warning claim nor establishes ecological hysteresis or practical corridor/restoration thresholds.

Freeze J. Do not keep searching the same model family for favorable outcomes. Next manuscript-level decision: integrate A–C observational evidence separately from D–J theoretical scenarios around **functional accessibility across reproductive, spatial and temporal stages**, preserve negative transfer tests, and decide whether an independently measured field test can distinguish the proposed mechanisms. No main merge.
