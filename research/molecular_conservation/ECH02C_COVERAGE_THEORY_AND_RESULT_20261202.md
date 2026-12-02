# ECH02C — same survival budget, different recovery coverage (2026-12-02)

Executed mathematical statement and posthoc scenario analysis. This is one-stage survivor coverage, not population viability, S-locus identification, or a new independent empirical study.

## Result and reproduction

- Frozen protocol 367eda11ac8728d1b6b7c511c4de9f8c4d703cd2. Workflow [46893443141](https://github.com/zuizui0223/egwee/actions/runs/46893443141) success, artifact [15610106499](https://github.com/zuizui0223/egwee/actions/runs/46893443141/artifacts/15610106499), SHA256 f6ce54843eff5c693b268dfe68bd5fe36010fd48f283da823e8c76a6d3912397. Exact aggregate receipt ECH02C_EXECUTED_COVERAGE_20261202.json (628a13d527e604d19a94b28d8cb472a8d9aed006).
- Source hashes and author recoded site partition identical to ECH02A/B. All 1278 mating circles, 91 site-year strata, 306 positive-initial circles, 914 found seedlings, 98 revised age-eight survivors, 56 positive survivor circles, 81 within-circle survivor pairs reproduced. Exact conditional distribution mass checked, small enumeration and hypergeometric expected-pair tests passed. No raw row values or location labels exported.

## Finite-unit mathematical statement

For fixed n_i and E[P_i]=p_i, with S_i|P_i~Binomial(n_i,P_i), E[S_i]=n_i p_i. Convexity gives E[(1-P_i)^n_i]>=(1-p_i)^n_i and hence P(S_i>0)<=1-(1-p_i)^n_i. Strict for n_i>=2 and nondegenerate P_i. The expected number of nonempty units is smaller without assuming independence *between* units. If units are mutually independent, occupied-unit Bernoulli indicators can be coupled by independent uniforms; this yields first-order stochastic dominance of independent-individual coverage over shared-P coverage. It does NOT imply stochastic dominance of the total number of survivors. Nor does it apply to arbitrary within-unit dependence models without further assumptions. The stochastic-order result concerns the unconditional model; conditioning on total survivors can change dependence and is handled separately below.

A hypothetical independent 10-unit x10-seedling example at p=98/914: at rho=0, 0.1, 0.2, 0.4, 0.6, E[total]=10.7221 in each case, E[covered units]=6.7831,5.4220,4.5007,3.2387,2.3516; P(U>=7)=0.59103,0.24980,0.10208,0.01663,0.00240. The grid is scenario-based; not actual experimental deployment.

## Exact source-conditioned distributions

Independent beta-binomial count laws before conditioning, p_s=K_s/N_s, scenario preconditioning ICC rho. For each stratum condition on the observed total K_s, convolve occupancy distributions over site-years, compute pair first moment by the same recursion. No fitted rho.

| rho | E[U] | 2.5/50/97.5 percentile U | P(U<=56) | E[pairs] |
|---:|---:|---|---:|---:|
| 0 | 70.85348 | 65/71/77 | 1.79296e-6 | 37.38999 |
| .05 | 69.38010 | 63/69/76 | 3.66141e-5 | 41.55253 |
| .10 | 67.86441 | 61/68/74 | .00032472 | 45.76877 |
| .20 | 64.93656 | 58/65/72 | .00684989 | 54.22724 |
| .40 | 59.57184 | 53/60/66 | .18682656 | 71.10213 |
| .60 | 54.77693 | 48/55/61 | .70055798 | 87.81854 |

Observed U=56, pairs=81. Inverse-Simpson effective number of circles (98^2/(98+2*81)) =36.93846. This is abundance concentration, NOT geographic area, a count of independent maternal lineages, or genetic effective size. Under rho=0, exact U quantiles reproduce prior Monte Carlo 65/71/77; the exact tail is small but was calculated posthoc on an already identified pattern. It is not a new confirmatory p-value. Scenarios .4 and .6 place observed U in their central intervals; no ICC estimate or confidence interval, no proof of the beta-binomial model. Expected pair counts are not pair quantiles. Site-year survival totals are conditioned on observed outcomes, not predicted. Repeated circle-years are not independent patches in a dynamic population; no independent longitudinal validation or recovery recommendation.

## Scientific interpretation and prior art
Waananen et al. 2024 DOI 10.1086/730112 already established early/late mating-potential dissociation and interpreted it in terms of demographic stochasticity. Eriksson et al. 2014 (https://pmc.ncbi.nlm.nih.gov/articles/PMC4027396/) treats environmental versus demographic stochasticity and local persistence. Jensen's inequality and beta-binomial mixing are standard, not new mathematical discoveries. Our distinct quantitative addition is the source-conditioned, exactly computed coverage cost at identical observed survivor budgets, connected to a general occupancy inequality. The result motivates co-measuring recruitment coverage, local shared survival and census; causes remain unidentified (microsite, common maternal origin, dispersal, selection and observation processes). Further independent validation should measure actual spatial units and their transition to reproductive adults before claiming metapopulation recovery. Do not merge into egwe's closed theory or the separate mutation-direction companion. ECH02A negative and conditional support STOP, ECH02B predictive-reference result, all prior empirical outcomes unchanged.
