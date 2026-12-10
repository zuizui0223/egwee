# CP02 — exact finite reproductive participation–selfing compensation (executed 2026-12-10)

Prospective protocol 7ce10ce136f959966dd269eaa2c94a8fe3b14e83; executable 09590c2d255d77ee96b646c578def5220dc2cdc8; complete direct deterministic receipt b6421e6aed4b4ef64b2e7ecb9b44cadd1c675fb5 (blob 3d8bf7defd1a47b66f8964c9bd71eda63c041b99). Independent readback using trace/determinant rather than the original discriminant expression reproduced all 4,256 comparisons, 128 group thresholds and 20 historical boundary calculations, max absolute discrepancy 3.36e-12 across eigenvalues or Ne differences. No Actions run claimed. Tested 896 unique joint parent-law matrices, 90 small exact exhaustive pair-law checks, random-union/complete-self limiting cases and direct expected kinship recurrence. No tuning, all signs retained.

## Exact statement and prior art
Under the fixed-N, independent offspring, neutral diploid model with repeated parent laws independent of ancestry, let u and v be the maternal and paternal contributions, w=(u+v)/2, S=sum(w^2), D=1/S, s the selfed offspring fraction. Let c and d be expected off-diagonal and diagonal kinship. Then c'=c+(d-c)S, d'=(1+c+(d-c)s)/2. The nonidentity recursion for (B,A)=(1-c,1-d) has matrix [[1-S,S],[(1-s)/2,s/2]], dominant eigenvalue lambda and Ne_eig=1/[2(1-lambda)].
For a baseline with lambda0>1/2, regime 1 improves long-run retention iff S1 < (1-lambda0)(lambda0-s1/2)/(lambda0-1/2), on the declared S<=1/2 domain. Equality is exact; strict monotonicity in S follows by implicit differentiation of (lambda-1+S)(lambda-s/2)-S(1-s)/2=0, with derivative numerator lambda-1/2 and positive derivative with respect to dominant root (except repeated boundary case). Approximation for large D is D1/D0 > (2-s0)/(2-s1). Pollak 1987 (10.1093/genetics/117.2.353) already derives partial-selfing effective size with reciprocal gamete-parent sharing and F_IS; Wang et al. 2016 (10.1038/hdy.2016.43) reviews joint effects of selfing/inbreeding and family size variance. This is a finite model application, not a new general law or verified priority claim.

## Completed scenario grid
2,457/4,256 grid comparisons strictly improve, 1,799 worsen, none exactly equal at tolerance 1e-12. 74/128 baseline/donor/s groups have at least one improving m, 54 have none. These are design-dependent counts, not probabilities of natural compensation or independent replicate units.

For N=100, baseline 10 equally contributing mothers, all other adults accessible as sires, s=0, D0=31.20344, Ne_eig=31.71145:

| Selfing s1 | D1 strict threshold | minimum participating mothers with broad donor access |
|---:|---:|---:|
| .25 | 35.74287 | 18 |
| .50 | 41.82794 | 29 |
| .80 | 52.56714 | 48 |
| 1 | 63.42290 | 64 |

At s=.8, increasing m to 20 reduces Ne_eig to 14.35218; increasing to 50 raises it to 33.35342. Both start with exactly 100 adult census and exactly 100 recruited offspring each generation; no seed supply or demographic rescue model. With m=25,s=.8, broad donor access gives Ne_eig=17.69546 and local-only donors 15.17635. This illustrates why maternal participation alone does not identify combined parental D.

The beneficial m=50 case has B20=.74675 vs baseline .72752, but within-individual heterozygosity relative to unrelated founders =.25530 vs .73918. First-generation inbreeding coefficient .4 vs 0. Thus slower long-term loss of between-individual nonidentity does not imply less homozygosity or restored fitness, nor is it evidence for purging or absence of inbreeding depression.

## Historical Campanula arithmetic (not a fitted model)
CP01 t estimates (fixation-index derived historical regional means, not parentage, not verified recruited-cohort selfing). Hypothetical N=100 and D0=25, Oshima t0=.691, same fixed N and parental law closure but t1 values inspired by the five SC regions:
- Toshima t .535: Dcrit 27.61989, ratio 1.10480.
- Niijima .512: 28.05333, ratio 1.12213.
- Kozushima .366: 31.15711, ratio 1.24628.
- Miyake .157: 37.02039, ratio 1.48082.
- Hachijo .21866667: 35.07297, ratio 1.40292.
D0=100 produces Dcrit>100 in all five scenarios, so strict compensation by redistributing contribution alone at fixed N impossible under that hypothetical baseline. Never substitute historical seed/capsule maternal concentration CP01 for combined parental D, multiply with partial-selfing approximation to estimate island Ne, or treat nonmatched regional data as causal mediation. No natural Ne, field molecular evidence or genomic heterozygosity inferred.

## Empirical next gate
Identify D from complete/inclusion-weighted reproductive cohort, maternal and paternal roles jointly, and s from recruited offspring parentage; same-stage t, random offspring, multiple cohorts and independently sampled adult genotypes needed for temporal drift or Ne. Under documented experimental pollen availability/compatibility treatments, estimate whether D gain crosses the prospective conditional boundary; quantify survival/inbreeding depression separately. For the focal Campanula field study prioritize natural variation within Oshima plus SC northern and southern comparison; existing morphology and historical bagging provide motivation not matched cohorts. PC02 Brassica one-generation founder-copy result is not a repeated parent-law estimate and must not be used as empirical eig-Ne. All existing parent theory, izu-core, #87, CP01 and meta-analysis unchanged. Keep draft; stop frozen numerical grid. 
