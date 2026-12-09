# FA01 executed structural result — 2026-12-09

Design/code lock fefa5ba64a3e3df80122bf1bf05ff5b7df9e3798; exact numerical receipt [FA01_EXECUTED_POLLEN_OFFSPRING_ROUTE_20261209.json](FA01_EXECUTED_POLLEN_OFFSPRING_ROUTE_20261209.json), blob c1c3797e15a53d6466732622caf9c4b41ed30c00, commit bbd045c692bc995c6a474c908a2a468c60e5372a. Deterministic direct JavaScript execution; no field records, no GitHub Actions run claimed. Prior J receipt pinned at blob 715593cd87b74c9e9458ae25d491503cfaa7d6fd. 192 archived recovery/nonextinction values reproduced to maximum absolute error 8.326672684688674e-15; row-mass and mean errors 4.218847493575595e-15 and 4.618527782440651e-14; 50176 state/environment monotonicity comparisons, no negative discrepancy. The m=0 true/old recovery boundaries give exactly identical results. Prior theory A–J and manuscript v0.3 remain intact.

## Structural claim and mechanism

The original B=0 absorbing boundary is a consequence of strictly local mating. With independent effective cross-patch donor opportunity c*m>0, any state with at least two adults has positive expected reproductive supply. Under the same closed, obligately outcrossing and nonoverlapping transition, N<=1 is terminal for future reproduction, whereas B=0 need not be. B>=3 remains a geometrical pair-coverage target, not successful compatible fertilization. The modified supply increases pairwise opportunities without reducing within-patch opportunities, so monotone recovery under this intervention follows from the model assumptions; it is not empirical discovery that more pollen raises fitness. In particular, m is not a conserved movement fraction or measured gene flow.

At the same two-adult start with adults in two patches, d=0 means initially empty patches stay empty. Thus pollen alone cannot attain B>=3; seed dispersal alone cannot generate progeny when m=0. With both routes positive and all W entries positive, the finite binomial transition assigns strictly positive mass to a B>=3 state. This is an exact sufficient structural complementarity statement under the model, not a generic law for plants. At a four-singleton start pollen alone can achieve B>=3, so the requirement of both routes depends on initial occupancy relative to the target. 

| cross-patch access m | offspring mixing d | two-singleton start, first recovery by 20 (%) | four-singleton start, first recovery by 20 (%) |
|---|---|---|---|
| 0 | 0 | 0.000 | 0.000 |
| 0 | 0.75 | 0.000 | 0.000 |
| 0.1 | 0 | 0.000 | 0.088 |
| 0.1 | 0.75 | 0.100 | 3.653 |

The positive two-singleton probability is only 0.100229%; at t=1 it is 1.76749e-8 in probability units. Positive is not practically effective restoration. Four-singleton results demonstrate initial-configuration dependence, not a universal synergy.

## All matched J comparisons

At m=.1 every one of the 32 comparisons (16 biological kernels x two synchrony settings) has higher first recovery under the true terminal rule, for each low/high/stationary start. With the SAME m=.1 transition law, premature stopping at B=0 removes positive successful-path mass in all 32 per start. From the initially low source the mean discarded mass is 0.332 percentage points, range 0.023 to 1.191; stationary mean 0.197 pp. This boundary-only error is small in these particular eight-adult starts relative to some changes in the mating supply itself. The four-singleton starts are different: the old definition rejects them at t=0. The complete receipt separates both effects.

Each group below contains all eight c/d/rho combinations. Entries are positive contrasts/8 and range of anti-phase minus synchronous recovery in percentage points (negative means anti-phase reduces first recovery).

| m | beta | Initially low | Initially high | Stationary |
|---|---|---|---|---|
| 0 | 0.1 | 4/8; -1.078 to 11.176 | 0/8; -25.534 to -9.718 | 0/8; -10.651 to -1.430 |
| 0 | 1 | 8/8; 26.637 to 49.123 | 0/8; -17.143 to -0.359 | 8/8; 4.747 to 24.016 |
| 0.1 | 0.1 | 8/8; 10.723 to 41.998 | 0/8; -36.451 to -0.622 | 6/8; -11.960 to 20.547 |
| 0.1 | 1 | 8/8; 21.461 to 52.362 | 1/8; -9.701 to 0.448 | 8/8; 10.713 to 25.064 |

For the low-source difference-in-differences (unrestricted minus restricted anti-phase effect), m=0 gives 8/8 positive, 25.308 to 49.527 pp. At m=.1 only 6/8 remain positive; range -20.256 to 39.700 pp. The two reversals occur at c=1,d=.75, rho=0 and .5. Thus the original universally positive sign within J's tested grid is not robust to cross-patch pollen access. Increased pollen access can reduce the *incremental advantage of opening offspring pathways* even while absolute recovery increases. This is a comparison of finite first-passage probabilities with a ceiling and a changed supply law, not proof of a field-level substitutability parameter. All signs retained.

## Empirical implication and limits

The next direct experimental contrast is independently manipulating pollen access and seed transfer in arrays with mapped flowering counts and starting occupancy: (i) between-patch effective compatible pollen vs sham; (ii) seed transfer to empty recipient patches vs matched no-transfer control. Record baseline receptive flowers, viable seeds and successful establishment separately, with whole arrays as replicates and original assignment denominators. Pollen access can rescue reproduction without occupation of new sites, whereas seed movement cannot rescue seed production when reproduction has stopped. Follow the recipient seedlings to reproductive maturity to test sustained function. Do not equate current B>=3 with observed fertilization, or N<=1 as terminal in species with selfing, persistent seed banks, adult survival or immigration. No field experiment, estimate of natural pollen parameters, exhaustive priority search, or power guarantee performed. Existing prior work already links mating and dispersal ranges to Allee thresholds (Velazquez-Castro & Eichhorn 2017, https://doi.org/10.1016/j.ecolmodel.2017.05.025). This test's distinct contribution is the failure-boundary dependence and finite-horizon matched route intervention, not the general distinction between pollen and seed dispersal. Preserve v0.3 and all empirical stops; consider explicit separate routes in next theory revision, not an independent empirical result.
