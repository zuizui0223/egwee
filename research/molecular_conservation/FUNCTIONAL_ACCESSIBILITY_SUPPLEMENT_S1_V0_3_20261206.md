# Supplement S1 — secondary empirical illustration and validation limits

**For functional-accessibility manuscript v0.3, 2026-12-06.** This supplement preserves the completed reanalyses of published Echinacea data as empirical motivation. It is not independent empirical validation, a new field collection, or a direct observation of the model's adult mating/recovery process. The original empirical methods and numerical results from v0.2 are retained below; no model or conditional allocation was rerun for this editorial revision. Shared identifiers and all unsuccessful predictive/support decisions remain explicit.

## S1.1 Observational methods

### S1.1a Observational data and provenance

We used the deposited data and author code associated with Waananen et al. (2024), DOI [10.13020/b74k-7f48](https://doi.org/10.13020/b74k-7f48). The original source files, README and code were retrieved from the institutional repository and pinned by SHA-256. We followed the author's focal-circle key and three documented site-name substitutions. A focal circle is associated with a mating bout and seedling search cohort; it is not an independently verified maternal lineage or a persistent mapped population patch. The mating year precedes the search year by one.

The mating file contains 1,278 unique circle records from 14 canonical sites and seven mating years (2006–2012). The 11,321 parsed juvenile annual records contain three seedling-only circles not in the mating denominator; those 29 rows are not included. All recorded initial seedling counts for the 1,278 mating circles reconcile with their tracked seedling identifiers. This yields 914 initially found seedlings in 306 positive-count circles, plus 972 circles with zero recorded seedlings. All 914 linked juveniles have a binary revised status (`newLD`) at age eight; 98 are alive. We did not replace missing follow-up with death. The original source status convention and author transformations were inspected without executing third-party code. The distinction between the number initially found and the number recorded alive at the end of the discovery year is retained; this is not a germination denominator.

Let n_i be the initial count and S_i the age-eight alive count of circle-year i. Summarize survival by total K=sum_i S_i, occupied-unit count U=sum_i 1(S_i>0), and pair concentration A=sum_i S_i(S_i-1)/2. The latter is an abundance-concentration measure, not a count of compatible pairs or geographic proximity in metres. All analyses retain circles with recorded zero counts; repeated circle-years are not asserted to be independent physical habitats.

### S1.1b Conditional survival allocation and stage prediction

Our retrospective concentration reference conditions on initial counts and the observed total surviving juveniles K_s in each of 91 site-by-mating-year strata. Under uniform allocation without replacement, the survivor vector within stratum s has a multivariate hypergeometric distribution:

```math
Pr(S_i=k_i\mid K_s)=\frac{\prod_{i\in s}{n_i\choose k_i}}{{\sum_{i\in s}n_i\choose K_s}},\qquad\sum_{i\in s} k_i=K_s .
```

Compute the exact distribution of U by extracting the coefficient of z^{K_s} in the product of per-circle count polynomials with a second variable marking whether k_i>0, normalizing within each stratum and convolving across strata. Compute the expected pair count in the same recursion; for the hypergeometric reference its expectation in a stratum also follows from the probability that a specified pair is selected. The reported conditional tail at the observed U is descriptive and post hoc, because the concentration pattern had already been inspected. It is not a preregistered independent significance test. Conditioning on observed site-year survivor totals removes between-stratum variation from the allocation reference, but does not control individual size, maternal distance, seedling density, genetic identity or microhabitat. Overlapping or repeated circles and within-stratum dependence are additional limitations.

For sensitivity, use independent beta-binomial counts before conditioning, with mean p_s=K_s/sum_i n_i and preconditioning correlation rho in {0,.05,.10,.20,.40,.60}. These are illustrative scenarios, not fitted correlations or an identified survival mechanism.

In a separate fixed leave-one-site-out comparison, predict log(1+initial count) and log(1+age-eight count) on the same 1,278 circles. Baseline predictors were log-transformed normal head count, log radius and mating-year indicators. Add the source mating-potential index (log1p transformed), standardize continuous predictors using training data only and fit ridge regression with unpenalized intercept, penalty 1, and nonnegative predictions. The previously frozen operational criterion required reduced pooled mean squared error (MSE) and positive gain in at least 70% of site folds. Retain both negative decisions. The paired fixed-residual site bootstrap compares relative prediction gains between endpoints; it does not estimate a biological causal attenuation coefficient. The conditional survivor-fraction analysis among positive-count circles did not meet the frozen fold-support requirement and was not fitted. We also generated 1,999 allocations for each of two reference laws (site-year conditioned and total-only conditioned), refitting the same two models per draw. This stage analysis is context and a boundary on prediction, not the main positive result.

### S1.1c Matched individual-distance sensitivity

We retrieved the versioned Richardson et al. (2024) data and code archive, DOI [10.6084/m9.figshare.23808870.v1](https://doi.org/10.6084/m9.figshare.23808870.v1). All seven original files were verified against their advertised byte counts and MD5 checksums; SHA-256 digests are retained in the source receipt. The principal table data.csv contains 10,950 annual records for 886 distinct seedlings. Exact slingCd overlap with the 914 linked legacy individuals yielded 883 shared identifiers, 31 legacy-only and three Richardson-only identifiers. All shared individuals had identical recorded cohort, with a one-to-one mapping between the 14 canonical legacy site labels and 14 Richardson site labels. Of 10,915 overlapping individual-year records, 10,910 revised binary survival statuses agreed. One age-eight status differs. The deposited Richardson table contains 99 age-eight survivors (the article reports 100); we preserve this discrepancy rather than infer an undocumented correction. The paired subset contains 97 legacy survivors and 98 Richardson survivors. These data are substantially overlapping, not independent replication.

The source-stored candidate distance variable distMat1 is positive and constant within every shared individual; the deposited searchable analysis code contains log(distMat1), and the article describes a log-distance predictor for distance to the maternal plant. An explicit standalone field dictionary was not available, so the interpretation remains source-supported but not independently glossary-verified. Following the source-only linkage audit, we froze a single distance-odds sensitivity design before calculating the matched-subset concentration. We used all 883 shared individuals in 294 positive-initial legacy circles and 66 represented site-year strata. For each of the two endpoint definitions separately, condition on its own observed age-eight survivor count within each stratum. A uniformly weighted reference is compared to a fixed odds reference w_j proportional to distMat1_j^b, with b=log(2.1)/log(2), motivated by the original article's reported age-eight odds ratio of 2.1 per doubling of maternal distance. For a specified survivor subset A of size K_s, its conditional weight is the product of its individual odds w_j. This is an independent-Bernoulli-odds sensitivity reference, not a refit, a reproduction of the original aster model, or proof of independent mortality. The site-year intercept cancels upon conditioning. For each circle, the polynomial product of (1+w_j z) enumerates survivor subset weights; the prior occupied-circle recursion with a second marker variable then yields the exact U distribution and pair expectation. We verified the recursion against direct enumeration, common-scale invariance and the earlier uniform hypergeometric calculation. Both endpoint versions are retained. The tails are descriptive and post hoc. No distance coefficient was estimated, and no alternative slopes or exclusions were selected after seeing the result. We did not adjust for the source's lifetime-averaged local weighted density or later leaf counts, because they are not independently established pre-survival covariates.

## S1.2 Observational results

### Survivor concentration after eight years

The 98 surviving juveniles occurred in 56 circle-years, compared with expected U=70.853 under the site-year-conditioned random allocation. Its central 95% range was 65–77. The exact conditional probability of U<=56 was 1.793e-6, calculated after the pattern was known. The observed 81 within-circle survivor pairs exceeded the reference expectation of 37.390 and its simulated central range 27–51. At the same survivor budget, the effective abundance-weighted number of units was 98^2/(98+2*81)=36.94. This is not a geographic range or effective genetic population size.

The conditional beta-binomial sensitivity illustrates how shared risk can accommodate the observation. At rho=.4, expected U=59.572 (central range 53–66) and expected pairs=71.102; at rho=.6, expected U=54.777 (48–61) and expected pairs=87.819. We did not fit rho, and matching U does not identify the data-generating mechanism.

Adding mating potential reduced initial-count held-site-out MSE from .325360 to .321549 (1.17%; 8/14 sites improved) but increased age-eight MSE from .042926 to .042999 (-.17% reduction; 10/14 sites improved). Neither passed the frozen prediction criterion. The descriptive paired difference in relative gains was 1.34 percentage points (fixed-residual bootstrap interval .13–2.66). The observed late gain was within the site-year-conditioned thinning reference (-.231 to +.474% reduction), though below the global-only reference (-.092 to +1.116%). Thus the predictive decline is compatible with simple conditioned thinning; it does not independently establish a causal juvenile-stage effect. The excess concentration is a distinct pattern not reproduced by this exchangeable allocation.

### Matched distance sensitivity preserves residual concentration

Both age-eight status definitions yielded 55 occupied circle-year units on the matched 883-individual subset. Under uniform allocation the expected U was 70.057 for the legacy endpoint and 70.314 for the Richardson endpoint. Imposing the fixed published-distance-odds sensitivity gave expected U=70.014 and 70.249, respectively. All four central 95% conditional ranges were 64–76. The legacy endpoint retained 81 observed within-circle survivor pairs, compared with expected 37.127 under uniform allocation and 37.938 under the distance-odds reference. For the Richardson endpoint the corresponding counts were 86 observed, 38.627 expected and 39.540 expected. The distance-weighted descriptive lower-tail probabilities for U<=55 were 1.120e-6 and 8.254e-7. The specified distance-dependent odds reference therefore did not account for the residual concentration, and the single discordant age-eight status did not change this conclusion. This does not exclude different distance effects, other individual survival determinants, maternal or microsite dependence, or observation processes.

## S1.3 Interpretation

Our empirical result is residual concentration of eight-year survivors among the observation units, conditional on initial counts and site-year survival totals. This describes a component of the transition from emergence to juvenile survival missed by the total survivor count. It extends the description of the original dataset, but not the original demonstration that the benefits of mating opportunity attenuate through juvenile mortality. Spatial patterns of survival and changes between recruitment stages are well established in plants (Queenborough et al. 2007; Gómez-Aparicio 2008). We do not claim that survivor clustering is generally novel.

The observational and theoretical components deliberately do not share fitted parameters. Echinacea is a long-lived perennial: Richardson et al. (2024) report only two individuals reaching reproductive maturity in their related 886-seedling study. This makes it especially inappropriate to equate eight-year survivors in our dataset with reproductive adults. The 883 shared identifiers demonstrate substantial cohort overlap and must not be counted as independent replicates. The fixed published-distance-odds sensitivity on the common subset does not reproduce the observed concentration. This narrows one alternative explanation under the specified odds law, but neither estimates the conditional distance effect nor rules out other forms of distance dependence. Initial individual size, microsite, maternal genetic identity and other survival determinants remain unadjusted. Lifetime-averaged neighborhood density and later leaf counts cannot automatically be treated as pre-survival predictors. Circle-year units are not direct measurements of adult spatial mating networks. The matching of concentration by beta-binomial scenarios is not evidence of a common latent survival probability. A model with adult persistence, a juvenile stage, pollen compatibility and measured dispersal would be required for quantitative species prediction.

Figure S1 reproduces the v0.2 Figure 1 panels under a supplementary label. Its conditional ranges are allocation-reference ranges, not evidence from a randomized field test. Both matched endpoints use the same shared individuals. The theoretical model has not been fitted to these observations, and no numerical correspondence between circle-years and model patches is assumed.

## S1.4 Independent Heliconia programme: a bounded feasibility result

The separate Heliconia programme did not yield a fitted test of the proposed reproduction-to-recruitment coverage relationship. HELI01 stopped before fitting because one plot had 51 distinct subplot labels against a documented 50-subplot design. HELI01A excluded that entire unresolved plot under a source-only amendment; 66 eligible transitions in 12 plots remained, but the frozen requirement of at least three eligible transitions in every represented held-out plot failed. This is a support stop, not evidence against the biological hypothesis.

The distinct HELI02 audit fixed a five-calendar-year follow-up from the first recorded seedling observation. Across 37 plot-by-cohort strata in 12 plots, 829 newly recorded seedlings included 404 measured individuals at the endpoint, 42 recorded dead at that endpoint, 278 absent after an earlier recorded death, and 105 explicitly missing. Seven individuals had a positive inflorescence record at least once in follow-up years 1–5; three had a positive record at year five. No plot-cohort contained two recorded year-five flowerers. There were zero informative strata for the specified within-cohort flowering-allocation comparison.

This describes observation support for that cohort window. It does not establish the biological age or maturation time of every individual, does not equate unrecorded flowering with immaturity, and does not equate missingness with death. Older individuals and other cohorts could supply contemporaneous mates. The within-cohort pair count of zero therefore does not imply that these flowerers lacked potential mates. It also does not show that long-lived species in general are unsuitable for testing reproductive mechanisms.

### Source receipts

- [HELI01 source-grid stop](HELI01_SOURCE_GRID_STOP_20261206.json), run 47642372700.
- [HELI01A executed support stop](HELI01A_EXECUTED_SUPPORT_STOP_20261206.json), run 47642549860.
- [HELI02 executed five-year cohort audit](HELI02_EXECUTED_SEEDLING_FLOWERING_20261206.json), run 47642905511.
- Original Heliconia data publication: Bruna et al. (2023), DOI https://doi.org/10.1002/ecy.4174; Dryad https://doi.org/10.5061/dryad.stqjq2c8d. The executed source was the pinned author repository archive with later tag corrections, not asserted byte-identical to Dryad.

## References (working verified core bibliography)

- Beck, J., Waananen, A. & Wagenius, S. (2023). Habitat fragmentation decouples fire-stimulated flowering from plant reproductive fitness. PNAS 120:e2306967120. https://doi.org/10.1073/pnas.2306967120
- Blanquart, F. (2014). The demography of a metapopulation in an environment changing in time and space. Theoretical Population Biology 94:1–9. https://doi.org/10.1016/j.tpb.2014.03.001
- Crespo-Miguel, R., Jarillo, J. & Cao-García, F. J. (2022). Dispersal-induced resilience to stochastic environmental fluctuations in populations with Allee effect. Physical Review E 105:014413. https://doi.org/10.1103/PhysRevE.105.014413
- Eriksson, A., Elías-Wolff, F., Mehlig, B. & Manica, A. (2014). The emergence of the rescue effect from explicit within- and between-patch dynamics in a metapopulation. Proceedings of the Royal Society B 281:20133127. https://doi.org/10.1098/rspb.2013.3127
- Gómez-Aparicio, L. (2008). Spatial patterns of recruitment in Mediterranean plant species: linking the fate of seeds, seedlings and saplings in heterogeneous landscapes at different scales. Journal of Ecology. https://doi.org/10.1111/j.1365-2745.2008.01431.x
- Queenborough, S. A., Burslem, D. F. R. P., Garwood, N. C. & Valencia, R. (2007). Neighborhood and community interactions determine the spatial pattern of tropical tree seedling survival. Ecology 88:2248–2258. https://doi.org/10.1890/06-0737.1
- Richardson, L. K. et al. (2024). Juvenile survival increases with dispersal distance and varies across years: 15 years of evidence in a prairie perennial. Ecology 105:e4331. https://doi.org/10.1002/ecy.4331
- Richardson, L. K. et al. (2024). Data and analyses for the juvenile-survival study. Figshare, version 1. https://doi.org/10.6084/m9.figshare.23808870.v1
- Velazquez-Castro, J. & Eichhorn, M. P. (2017). Relative ranges of mating and dispersal modulate Allee thresholds in sessile species. Ecological Modelling 359:269–275. https://doi.org/10.1016/j.ecolmodel.2017.05.025
- Waananen, A. et al. (2024). High juvenile mortality overwhelms benefits of mating potential for reproductive fitness. American Naturalist 203:E188–E199. https://doi.org/10.1086/730112
- Waananen, A. et al. (2022). R code and data for “Offspring emergence, but not survival, increases with maternal mating opportunity.” Data Repository for the University of Minnesota. https://doi.org/10.13020/b74k-7f48
- Wilson, K. L. et al. (2023). The role of spatial structure in at-risk metapopulation recoveries. Ecological Applications 33:e2898. https://doi.org/10.1002/eap.2898
- Yang, Q. et al. (2022). Dispersal increases spatial synchrony of populations but has weak effects on population variability: a meta-analysis. American Naturalist 200:544–555. https://doi.org/10.1086/720715

Core DOI/title and substantive abstracts were checked against public publisher or bibliographic records on 2026-12-05. This is not a systematic or exhaustive priority review.

**Reproducibility map:** all filenames below are relative to `research/molecular_conservation/`.
- ECH02A_EXECUTED_STAGE_TRANSFER_20261202.json — verified run 46843013760.
- ECH02B_EXECUTED_THINNING_REFERENCE_20261202.json — run 46857451220.
- ECH02C_EXECUTED_COVERAGE_20261202.json — run 46893443141.
- ECH02D_EXECUTED_MATING_FEEDBACK_20261202.json — run 46894684872.
- ECH02E_EXECUTED_MATCHED_BUDGET_CARRYOVER_20261202.json — run 46896220635.
- ECH02F_EXECUTED_CONCENTRATION_CERTIFICATE_20261204.json — run 47309374673.
- ECH02G_EXECUTED_ORDERED_LANDSCAPE_TRANSFER_20261205.json — run 47469598470.
- ECH02H_EXECUTED_SPATIAL_VALUE_DIAGNOSTICS_20261205.json — run 47470279765.
- ECH02I_EXECUTED_TEMPORAL_ENVIRONMENT_20261205.json — run 47471334316.
- ECH02J_EXECUTED_ASYNCHRONOUS_REFUGE_20261205.json — run 47472165181.
- RICH01_EXECUTED_SOURCE_AUDIT_20261206.json — run 47630722152; published version and file digests, 883 literal matches.
- RICH01A_EXECUTED_LINKAGE_AUDIT_20261206.json — run 47631140276; 883 cohort matches, 10,915 common annual records, five status differences, one age-eight difference.
- RICH02_EXECUTED_FIXED_DISTANCE_REFERENCE_20261206.json — run 47631483002; fixed distance-odds analysis locked at 5ffb6762adb67bfbeb601473c059941aba443b13. Both status versions retained, exact checks passed. Source data.csv SHA256 cf5da5fe88e5319742484b80e2c1b9f1f8e4652765e0038cb9012ad4b464c20a.
All full grids and exact aggregates remain in the original result artifacts; raw third-party records, sensitive locations and IDs are not redistributed. No new distance effect was fitted; the original empirical and theoretical results remain unchanged.


