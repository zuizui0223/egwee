# ECH02F — local concentration criterion and finite-horizon value audit (2026-12-04)

**Theory-only structural audit of the previously examined ECH02D/E chain.** No new empirical support, natural early-warning validation, molecular compatibility estimate, or new general mathematical novelty claimed. No edits to parent EGWE/criticality or mutation-direction companion.

## Mathematical certificate

For one individual transferred from a nonempty patch of size a to a patch of size b>=a, b<C, let L=f(a)-f(a-1), G=f(b+1)-f(b), D=G-L, with f(n)=n[1-(1-c)^(n-1)] for n>=1 and f(0)=0. Both L,G>=0. With global offspring mixing d and M patches, the change in pressure divided by R is -(1-d)L+dD/M in the donor, (1-d)G+dD/M in the receiver, and dD/M elsewhere. Thus:

- D>0 and d>=ML/(ML+D) guarantee all offspring pressures are nondecreasing.
- D<0 and d>=MG/(MG-D) guarantee all offspring pressures are nonincreasing.
- D=0 and d=1 give identical offspring-pressure vectors and hence identical future law from generation 1 onward.

Use the same random survival probability in each corresponding ordered patch and the same slot-level uniforms for settlement and survival in two coupled chains. Ordered coordinatewise dominance after one step persists because f is nondecreasing and all mixing weights are nonnegative. This proves weak finite-horizon ordering for increasing endpoints, including nonextinction and counts of mate-capable patches. The result assumes the fixed exchangeable stage kernel, no relocation-induced mortality, and a common future risk law. Thresholds are sufficient, not necessary. No general ordering across different future survival laws is implied.

For 0<c<1, r=1-c, n>=1, f(n+1)-f(n)=1+r^(n-1)[(n+1)c-1], and its first difference is c*r^(n-1)[2-(n+2)c]. The nonlinear gain from adding a mate changes with local size. Moreover settlement q=1-exp(-pressure/C) saturates. The next-generation expected abundance is C*p*sum_i[1-exp(-lambda_i/C)], combining mating supply and settlement saturation; it is independent of rho at a fixed initial state, though later dynamics are not. This is an interpretable predictive diagnostic, not itself a sign theorem.

## Verified exhaustive audit

Protocol 70722987696810daffb72e65353cd424389364af, [Actions 47309374673](https://github.com/zuizui0223/egwee/actions/runs/47309374673), artifact 15828296884, sha256:1987a7b60b2bbff47c254a2ff5ba9c6f01997769acdf3cc47d5a37c395c6a7b4; job success. Aggregate receipt f60511c0b6227d90db7c2bf820b8cac9fd5e1db8; complete edge and carryover records in artifact. Reproduced 504 archived D endpoint values and 96 E primary factorial contrasts. 27 unique concentration-directed transfers at each K=8,16; 54 x 36=1944 edge-kernel comparisons.

Certificates: 828 nondecrease, 96 nonincrease, 78 equal, 942 undecided. Thus 1002/1944 (51.54%) covered, 9018 comparisons of 3 increasing endpoints at 1,5,20 generations, no contradiction (max violation 0). All full-mixing edges covered. With partial mixing many remain undecided; no universal sign theorem asserted.

## Fixed diagnostic rules, not fitted

Primary truth is change in finite generation-20 Pr(N>0); numerical zero threshold 1e-10. The descriptive appreciable subset uses |change|>0.01, frozen before executing this audit, not a significance or management threshold.

| Diagnostic | Correct/wrong/abstain among 1542 nonzero edges | Correct/wrong/abstain among 345 appreciable edges | Correct/wrong/abstain among 122 nonzero distribution carryovers | Correct/wrong/abstain among 29 appreciable carryovers |
|---|---|---|---|---|
| Local pairs | 779/763/0 | 224/121/0 | 62/60/0 | 12/17/0 |
| Occupied patches | 0/540/1002 | 0/199/146 | 60/62/0 | 17/12/0 |
| Total f | 1163/145/234 | 307/28/10 | 86/36/0 | 16/13/0 |
| Next expected adult abundance | 1473/69/0 | 345/0/0 | 111/11/0 | 29/0/0 |
| Next Pr(N>0) | 1395/82/65 | 345/0/0 | 100/15/7 | 29/0/0 |

Counts are deterministic repeated parameter/state comparisons of the same model, not independent empirical test samples. In particular the perfect agreement in the appreciable subset does not imply a universal threshold or independent validation. The 1-step expected abundance rule has 69 edge and 11 distribution-level sign disagreements among numerical nonzero contrasts. Strongest contrary edge (among this fixed grid): (2,4,5,5)->(1,5,5,5), K16,c=.5,d=.75,rho=.5, expected abundance +.00114657 but generation-20 survival -0.0000264261 (probability units). Strongest contrary distribution example K8,c=1,d=.75,rho_i=.2,rho_f=.5: +.00371916 expected next adults but -0.000389649 survival. Do not discard these failures.

Stronger counterexample to mating supply alone: K8, (0,1,2,5)->(0,1,1,6), c=.5,d=.25,rho=0: total f +.125, local pairs +4, next expected adults -1.034883 and t20 survival -0.0345634 (-3.45634 pp). The migration sufficient threshold is .969697, so at d=.25 no guarantee. The example shows why partner availability and realized settlement capacity must be evaluated jointly.

Note: the earlier ECH02E 144 distribution contrasts are **not** 144 initial-transfer edges; matching total survivors does not give a stochastic-order coupling between the different initial distributions. Their separate diagnostic outcomes are recorded above.

## Next bounded task

Test prospective robustness of the single next-generation abundance diagnostic under genuinely new kernel families (nonexchangeable dispersal and spatially correlated or persistent survival), or stop at the proved sufficient criterion and current counterexamples. Do not select new parameters to preserve perfect appreciable-subset accuracy. Existing D/E and empirical A/B/C outcomes remain frozen. ECH02F contains no fitted population parameters, no realized S-compatibility or pollinator data, and only finite-horizon persistence in an absorbing closed chain.
