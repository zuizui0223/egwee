# ECH02H — short-horizon spatial value: fixed diagnostic transfer (2026-12-05)

**Theoretical stress test, not field validation.** ECH02G motivated construction; the directed-chain/hub domain was frozen before evaluation. No parameter fitting, horizon tuning, or replacement of the parent early-warning theory.

## Provenance and method

Protocol `17038b57868ed2bb25db1880fa9fc0d2af246fdb`; [successful Actions run 47470279765](https://github.com/zuizui0223/egwee/actions/runs/47470279765), [artifact 15911820966](https://github.com/zuizui0223/egwee/actions/runs/47470279765/artifacts/15911820966), SHA256 `e6e96d53a71cbfba33602ada346d5c5a33627808791b1d1c656310e32a9e94bf`. Aggregate receipt `ECH02H_EXECUTED_SPATIAL_VALUE_DIAGNOSTICS_20261205.json`, commit `87126e0e0973cfb3a75d89f03e0a5b5c4879404d`. Reproduced ECH02G baseline counts, denominators and two archived failure cases. All 144 kernels completed (72 seen G, 72 new directed-chain/hub), each with 1104 transfers and four matched-budget carryovers: 158,976 transfers, 576 carryovers. All 321,624 pressure-certificate endpoint/diagnostic checks passed with zero violation. Full per-kernel and stratified results in the artifact.

Let V_t=T^t 1(N>0). For each patch i, u_i(n)=V_5(n e_i). Weight w_i=u_i(2)/mean_j u_j(2). Fixed comparators are E[N1], V1, weighted E[N1] and V6. The primary new nonlinear proxy is J(x)=E[1-product_i(1-u_i(X1_i)) | x]. This is the expected union of isolated local-state values, **not** an exact survival probability, because descendants of different patches interact. Verified conditional marginal product calculation and monotonicity, u_i(0)=u_i(1)=0, nonnegative normalized weights, and equality of weighted expectation formulas. No V20 fitted or used to tune weights.

## Main results

The fixed appreciable subset is abs(delta V20)>.01 (descriptive, not statistical or management threshold). Counts below are correct/eligible; wrong and abstaining counts separately retained in receipt. All comparisons are repeated deterministic model scenarios.

| Diagnostic | Seen G transfers (18,754) | New directed transfers (17,395) | Seen G carryovers (99) | New directed carryovers (106) |
|---|---:|---:|---:|---:|
| E[N1] | 18,118 | 16,411 | 94 | 104 |
| V1 | 18,314 | 16,708 | 98 | 105 |
| Weighted E[N1] | 18,666 | 17,036 | 94 | 104 |
| J (fixed primary) | 18,625 | 17,130 | 98 | 105 |
| V6 | 18,675 | 17,193 | 99 | 106 |

**Fixed primary transfer gate passed**: J reduced new appreciable transfer errors from 984 to 265 (73.07% reduction; 834 corrected baseline errors and 115 introduced new errors) and matched-budget carryover errors from two to one. The latter improvement is only one comparison. In all nonzero new comparisons J agreed in 73,169/78,480 transfers and 278/286 carryovers, versus 66,900/78,480 and 250/286 for E[N1]. V6 is a computational comparator using the full state kernel, not an easily measured field index. J does not universally outperform the linear weighted indicator (seen-G appreciable edges: 18,625 vs 18,666). No selection of a winning alternative or claim of universal ordering.

## Mechanism checks and counterexamples

- Largest archived G transfer failure: bottleneck, alternating p=(.45,.85,.45,.85), c=.5,d=.25,rho=0,K=8; (2,1,3,2)->(1,1,3,3). N1 6.182395->6.101499; V20 .585362->.749332. Isolated pair values u_i(2)=(.061651,.612630,.061103,.618186); weighted next-adults score 5.836087->7.701856; J .712467->.908611. Thus the new scores both correct this old failure, retrospectively. Expected recruitment shifts toward the last, high-value patch.
- Largest archived G matched-budget failure: blocked p=(.45,.45,.85,.85), bottleneck,c=.5,d=.75,rho_f=0,K=8,rho_i=.5. N1 7.373298->7.542989; weighted N1 9.396077->9.611393 (both wrong direction), J .802189->.742556, V20 .781790->.711938. Nonlinear local-state values correct the failure that weighting the mean alone does not. The model includes a local mate requirement and nonlinear settlement, but this comparison does not identify their separate causal contributions in field data.
- **Retained new counterexample to J:** directed chain, p=(.35,.75,.75,.75), c=.5,d=.25,rho=0,K=8, (3,2,1,2)->(3,1,1,3). J .738681->.755120 and exact V6 .745390->.756354 both increase, yet V20 .493385->.380112 decreases (11.3273 percentage points). N1 decreases 6.458759->5.804550 and correctly indicates direction here. No one fixed short-horizon score dominates in every state. For initial-distribution contrasts, the largest new J failure is -2.7968 pp in V20 despite a positive J difference; V6 gives the correct direction there.

## Interpretation and stop

Spatially weighted local survival values capture information lost in census and total recruitment expectation, and a nonlinear local value improves the fixed primary comparisons in the new kernel families. The result is conditional on the known hypothetical transition kernel, fixed five-generation lookahead, and predeclared finite horizons. J is a model-dependent approximation, not an empirically validated early warning indicator. Heterogeneous fixed quality and asymmetric dispersal tested; temporally persistent stochastic environments, genetics, and field-scale estimation remain untested. No new evidence for genetic warning, no adult-recruitment inference from Echinacea, no indefinite persistence. Preserve all original A–G results and stops, the parent theory, and directional-mutation companion. End this fixed H diagnostic campaign rather than searching for perfect agreement.
