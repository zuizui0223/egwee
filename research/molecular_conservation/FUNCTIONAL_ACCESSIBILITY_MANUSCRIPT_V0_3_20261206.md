# Survivor configuration and access to favorable environments in a finite mate-limited recruitment model

**Working research manuscript v0.3 — 2026-12-06.** Theory-led revision following the distinction between an original model result and reanalysis of another team's field data. The primary results are the completed finite-model contrasts and ordering/counterexample analyses; they are hypothetical, uncalibrated, and not independently validated in nature. The Echinacea reanalysis is now Supplement S1 and empirical motivation only. v0.2 and its evidence receipts remain the provenance record. Author list, target journal and acknowledgements remain open.

## Abstract

A population can contain the same number of individuals in configurations with different prospects for reproduction. We examine this distinction in a finite stochastic recruitment model with local mate limitation, saturating settlement and shared survival risk. Our primary comparison fixes the realized initial adult census while separating the legacy of survivor configuration from renewed shared risk in later transitions. Initial concentration can increase potential local mate supply while reducing spatial coverage, but its consequences for finite-horizon nonextinction change with abundance, mate limitation and dispersal. At one fixed biological setting, combined initial and renewed shared risk increases generation-20 nonextinction by 8.55 percentage points at eight initial adults and decreases it by 6.08 points at sixteen. A sufficient componentwise recruitment-pressure criterion orders future outcomes under a common transition law; a heterogeneous-landscape counterexample shows why total expected abundance cannot provide a universal ordering. Temporal environmental persistence likewise has opposite effects on first recovery of potential mating patches depending on the initial regime. Complementary environments improve recovery from an initially unfavorable source most strongly when propagules can reach the favorable block. These finite-model results identify conditional mechanisms rather than universal benefits of aggregation or connectivity. A supplementary reanalysis of published Echinacea juvenile records illustrates the distinction between survivor count and concentration, but does not test the model's reproductive transitions. The empirical test remains to measure successful mating and recruitment at controlled abundance and configuration.

**Keywords:** mate limitation; survivor configuration; recruitment; demographic stochasticity; environmental synchrony; dispersal; first passage.

## Introduction

The individuals counted in a population need not contribute equally to the next generation. Local mate availability, settlement capacity and juvenile survival can limit the conversion of reproductive effort into recruitment. For sessile organisms, the distances over which mating and dispersal occur are particularly important: spatial aggregation may alleviate mate shortage even while concentrating risk in fewer locations (Velazquez-Castro & Eichhorn 2017). A population's numerical recovery therefore need not describe its opportunities for subsequent reproduction.

Dispersal, local demographic variation and environmental covariance already have an extensive theoretical basis in metapopulation persistence (Eriksson et al. 2014; Blanquart 2014; Crespo-Miguel et al. 2022; Yang et al. 2022; Wilson et al. 2023). Neither a general benefit of dispersal nor an effect of aggregation constitutes the new question here. We ask how much of a specified finite-model outcome comes from the initial configuration at fixed realized census, how much comes from renewed survival risk, and whether the initial reproductive location changes access to complementary environmental opportunity.

Published Echinacea studies motivate distinguishing flowering, recruitment and later survival. Beck et al. (2023), Waananen et al. (2024) and Richardson et al. (2024) provide the biological findings. Our supplementary conditional allocation analysis describes juvenile survivor concentration in substantially overlapping published cohorts. It neither supplies an independent field replication nor measures adult mating or next-generation recovery. The observation units are circle-years, and are not identified with the hypothetical model's persistent patches (Supplement S1; Figure S1).

We therefore lead with a separate finite mechanistic model. Standard occupancy and pair-count identities explain one possible trade-off. The substantive comparisons then separate initial configuration from repeated risk, establish a sufficient ordering with an explicit counterexample to scalar abundance ordering, and compare first recovery across starting regimes and dispersal conditions. Here, “functional recovery” is shorthand for the model's potential-mating-patch threshold; it is not measured pollination, compatible mating or durable population recovery.

## Methods

### 1. A survivor-coverage and potential-pair trade-off

Consider hypothetical recruitment units with n_i candidates. Within a unit, let the shared survival probability P_i have mean p_i, and let S_i conditional on P_i be binomial. Then

```math
E[S_i]=n_i p_i,\quad E[\mathbf{1}(S_i>0)]=1-E[(1-P_i)^{n_i}]
\leq 1-(1-p_i)^{n_i}.
```

The inequality follows from convexity; it is strict for n_i>=2 and nondegenerate P_i. Meanwhile,

```math
E\left[{S_i\choose2}\right]={n_i\choose2}\left[p_i^2+\operatorname{Var}(P_i)\right].
```

Thus shared survival reduces expected occupancy but increases expected within-unit survivor pairs at fixed expected abundance. This standard probability argument gives a precise ecological trade-off, not a general theorem for arbitrary dependence or proof that conditioning on realized total survival preserves the same ordering. Potential pairs need not be compatible; pair counts do not themselves determine realized reproduction.

### 2. Finite recruitment and mating model

The model is deliberately separate from the supplementary Echinacea observation units. Four hypothetical patches each have C=6 settlement slots. Generations do not overlap; juveniles in this model recruit to reproductive adults in one transition. For local adult count n, mating-enabled supply is f(0)=0 and f(n)=n[1-(1-c)^(n-1)] for n>=1, where c is a scenario probability that a particular local prospective mate is usable. This is an expected nonlinear supply proxy, not explicit genetics or a stochastic network of realized pollination. Singleton patches do not reproduce. For source-to-destination dispersal matrix W (columns sum to one), recruitment pressure is lambda_i=R sum_j W_ij f(x_j), R=4. Each candidate slot settles with probability q_i=1-exp(-lambda_i/C). Conditional on a shared local survival probability P_i, each settled candidate survives independently. P_i has specified mean p_i and beta-binomial mixing parameter rho; at rho=0 survival probability is fixed. The resulting transition is a mixture of binomial settlement counts and beta-binomial survivor counts. Future shared probabilities are redrawn independently across patches and generations given environmental state. There is no external recruitment or immigration.

We evaluated exact finite-state Markov recursions. For uniform mixing W=(1-d)I+d J_4/4, sorted states are exchangeable (210 demographic states). At fixed survivor budgets K=8 or 16, generate initial configurations by independent per-patch beta-binomial survival of six candidates, mean K/24, conditioning on exactly K surviving adults. Initial shared-risk rho_i and future rho_f independently take values 0,.2,.5. Compare all 216 combinations of K, c in {.15,.5,1}, d in {0,.25,.75,1}, rho_i and rho_f. This identifies conditional distribution carryover in the model, not the unconditional effect of correlated mortality. For a finite-horizon endpoint g, the exact carryover is (pi_rho_i - pi_0) T^t g. At t=20 factorial contrasts separate initial distribution, renewed risk and their interaction. We retain all signs and near-zero differences.

A sufficient ordering criterion clarifies why placement matters. A transfer from source patch a to destination b changes local supply by -L and +G. The pressure change is R(G W_ib-L W_ia). If this quantity is nonnegative for every i, two trajectories coupled with identical environmental draws and slot uniforms are coordinatewise ordered after one transition; monotonicity of f, settlement and survival preserves the order. The reverse holds when all pressure changes are nonpositive. The criterion is sufficient, not necessary, and compares states under a common future risk law. We tested it against the fixed exchangeable and ordered-landscape grids. It does not imply that greater total supply or next-generation abundance is sufficient.

### 3. Environmental complementarity and competing functional transitions

Define B(x) as the number of patches containing at least two adults, a proxy for potential local mate availability. Two initial configurations contain eight adults: H=(2,2,2,2), L=(0,1,1,6). Functional loss is first B<=1 from H. Functional recovery is first B>=3 from L before B=0. The latter is a competing terminal event, because this closed model cannot reproduce from a state with no patches having potential mates. The probability of first recovery is not the probability of remaining recovered. We separately report census nonextinction at the horizon.

In the synchronous environment model, the survival mean is .45 or .85 with equal stationary probabilities; the two-state environment stays in its current regime with probability (1+r)/2, r in {0,.5,.9}. Thus marginal mean .65 and variance .04 are fixed while run lengths change. This gives 24 cells over c in {.5,1}, d in {.25,.75}, rho in {0,.5} and r.

To test accessible environmental refuges, split the four patches into two blocks. Write H_beta=(1-beta)blockdiag(J_2/2,J_2/2)+beta J_4/4 and W=(1-d)I+d H_beta. Beta=.1 and 1 define restricted and unrestricted cross-block mixing; actual cross-block fraction is d beta/2. The two-block environment has four regimes, LL,LH,HL,HH, with stationary probabilities ((1+s)/4,(1-s)/4,(1-s)/4,(1+s)/4), s in {-1,0,1}, and transition matrix Q=rI+(1-r)1 pi_s. Each block keeps the same marginal mean, variance and lag-one correlation r; spatial correlation and landscape-average variance differ by design. At s=-1 regimes are opposite at every time, not necessarily alternating each year. At s=0 contemporaneous regimes are independent, but temporal histories share a refresh process. Starting environments are assigned independently of the chosen demographic configuration, or explicitly conditioned on initial right-block regime. This is a controlled scenario, not observed environmental history.

Exact recursion uses 784 demographic states sorted within blocks, at most 3,136 augmented states and 144 fixed cells. The primary comparison at r=.9 is anti-phase versus synchronous recovery for L initially in a low right/source block; eight matched difference-in-differences compare beta=1 and .1. No parameter tuning or selected sign criterion. First-passage boundary values are fixed at 1 for the target and 0 for the competing terminal state; all other values follow the transition recursion. We report stationary and initial-source-conditional results separately. All finite chains eventually go extinct; no claim of asymptotic persistence.

## Results

### 1. Initial configuration and renewed survival risk have separable, sign-changing consequences

In the theoretical matched-budget experiment (Figure 1), increasing initial shared risk from rho_i=0 to .5 at K=8 reduced expected occupied patches from 3.762 to 2.578, while local pairs increased from 6.087 to 12.364. At c=.5 the expected mating-enabled supply increased from 4.615 to 6.195. At K=16 the corresponding mating-supply increase was only 3.15%. Even within this model, increased pair abundance need not increase mating supply at every c or starting density.

At c=.5,d=1,rho_i=rho_f=.5, the K=8 generation-20 census nonextinction probabilities for baseline, initial-only, renewed-only and both exposures were .389449, .482292, .420006 and .474931. At K=16 they were .597204, .598436, .535740 and .536433. Thus the combined change was +8.55 versus -6.08 percentage points. Across the frozen 96 combined-exposure contrasts, 8 exceeded +1 percentage point, 56 were below -1 point and 32 were within +/-1 point; all 8 appreciable improvements occurred at K=8. These are descriptive model-grid counts, not natural effect frequencies. With c=1,d=0,K=8, the initial-only and combined effects were -9.84 and -59.44 points, showing why local concentration is not generally beneficial.

### 2. Componentwise recruitment pressure supplies a sufficient ordering, while total abundance does not

The pressure-ordering certificate held in the fixed audited exchangeable and ordered kernels: 9,018 and 241,056 endpoint/horizon checks, respectively, without numerical contradiction. It covers only a subset of state transfers. In a heterogeneous landscape, one transfer lowered expected next adults from 6.182 to 6.101 but raised generation-20 nonextinction from .585 to .749. Thus a single abundance summary is not a universal ordering of future value. The fixed short-horizon value diagnostics improved many model comparisons but retained large failures (ECH02H; reproducibility map); we do not propose a universal warning score.

### 3. Environmental persistence has opposite effects in initially favorable and unfavorable regimes

Under synchronous environmental variation (Figure 2), raising temporal autocorrelation from 0 to .9 reduced first recovery within 20 generations for all eight biological kernels started in an unfavorable regime (-27.92 to -10.56 percentage points). Starting in a favorable regime reversed this sign in all eight (+.47 to +33.67 points). Averaging over stationary initial environments did not preserve one universal direction. In a representative case (c=.5,d=.75,rho=0), census nonextinction from L rose from .117933 to .285261, while functional first recovery fell from .766534 to .695446 and reaching B=0 before recovery rose from .233465 to .304554.

### 4. Complementary environments improve potential-mating recovery only under particular access and starting conditions

The two-block model (Figure 3) tests whether complementary habitat opportunity can overcome this constraint. For r=.9 and an initially unfavorable source block, anti-phase environments improved recovery in 8/8 unrestricted-mixing conditions (+26.64 to +49.12 percentage points), but only 4/8 restricted conditions (-1.08 to +11.18 points). All eight matched differences-in-differences were positive (+25.31 to +49.53 points). For c=.5,d=.75,rho=0, synchronous and anti-phase recovery were .08351 and .12582 under restricted mixing, and .39647 and .88771 under unrestricted mixing. Crucially, recovery from an initially favorable source declined under anti-phase conditions in all 16 comparisons. Stationary-averaged recovery increased in every unrestricted condition and decreased in every restricted condition. Thus the benefits depend jointly on initial reproductive location, environmental complementarity and movement, not environmental variability alone.

## Discussion

The main result is the separation of configuration carryover from renewed shared survival risk at a fixed realized starting census. Their combined effect changes sign across the specified biological conditions and abundance budgets. The occupancy and pair-count identities explain a mechanism; the finite transition comparisons show why neither of those summaries alone establishes a favorable demographic outcome. These are original analyses within the stated model, without a claim that the elementary probability identities or aggregation effects are new.

The model identifies why survivor concentration has no unconditionally favorable or unfavorable interpretation. Aggregation can reduce the number of locations retaining juveniles and increase potential local encounter pairs. If reproductive supply is strongly limited by local mates, a clustered set of reproductive adults may produce more offspring than the same number distributed among sterile or weakly reproductive patches. Conversely, when reproductive supply is already high, saturated recruitment and shared local risk can reduce the value of further concentration. Mating and dispersal scales have already been linked to Allee thresholds (Velazquez-Castro & Eichhorn 2017); our contribution is to connect that established mechanism explicitly to the conditional distribution of survivors and to separate the legacy of initial concentration from recurring survival risk.

Environmental complementarity supplies a further conditional mechanism. A favorable region is useful to a population in a poor region only if propagules can access it and establish enough potential mates. The effects of dispersal and synchrony on persistence are well known (Crespo-Miguel et al. 2022; Yang et al. 2022; Wilson et al. 2023). Our finite model additionally separates first recovery of potential mating patches from census nonextinction at a fixed horizon, retains the competing zero-function state, and compares initial unfavorable and favorable source conditions. The results are hypotheses about functional accessibility, not a claim that anti-phase environments or stronger corridors always improve conservation outcomes.

The componentwise pressure condition makes the scope of an ordering explicit. It compares configurations under a common future transition law and requires every destination's recruitment pressure to move in the same direction. When those destination-level changes conflict, more total supply or higher expected next-generation abundance need not imply higher finite-horizon nonextinction. The audited heterogeneous counterexample establishes that limitation; the tested grid does not establish a necessary condition or a universal scalar warning metric.

The model has nonoverlapping generations, fixed settlement capacity, local prospective-mate limitation and no external immigration. Its parameter c is a usable-mate scenario probability, not observed S-locus compatibility; B counts patches with at least two adults, not successful crosses. Offspring movement W describes recruitment dispersal and must not be interpreted as a measured pollen-flight kernel. First recovery is a threshold-hitting event and can be followed by loss. These distinctions are central to the interpretation, as all finite chains eventually become extinct.

The empirical illustration has a different purpose. Supplement S1 retains the post hoc Echinacea concentration references, both matched distance-odds endpoints, negative predictive comparisons and support stops. The Richardson records share 883 individuals with the legacy cohort and do not provide independent replication. Juvenile survival cannot stand in for adult reproductive function. No result in the present manuscript estimates the causal effect of survivor configuration on natural mating or recruitment.

A discriminating experiment should first fix the number of flowering adults before randomizing their configuration. A compatible-pollen supplementation treatment can then distinguish a mating-limitation contribution from effects that remain after pollen shortage is removed. Genotypes, initial size, available space and background conditions must be balanced by design; successful seed production and offspring establishment should be measured for the complete experimental denominator, including zeros. Whole experimental populations, not individual offspring or flowers, replicate the configuration treatment. This first-generation test addresses the mating link. Testing the environmental-accessibility result additionally requires independently controlled recipient environments, measured seed transfer and repeated generations with the first-passage endpoint specified in advance. A single-season paternal-success dataset cannot establish that recovery process.

The completed theory supports conditional predictions about how equal counts can have different transition prospects. Independent empirical validation remains open. The separate prospective design and source audit identify measurements needed to discriminate those predictions; they are not empirical results of this manuscript.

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

---

## Editorial disposition — internal, not submission text

**Current evidence status.** Primary contribution: finite mechanistic theory, with numerical values copied from frozen A–J receipts. Independent empirical validation: absent. Echinacea/Richardson: secondary empirical motivation in Supplement S1. Heliconia: source/support stops and a five-year recorded-flowering support audit, not a negative test of the theory. No unpublished field collection is claimed.

**Figure assignment in v0.3.** Figure 1 is v0.2 Figure 2 (configuration and renewed risk); Figure 2 is v0.2 Figure 3 (temporal regime); Figure 3 is v0.2 Figure 4 (accessible complementary environments). v0.2 Figure 1 becomes Figure S1. Captions and export names are updated to match. Data, scales, scenario selection and scientific values are unchanged.

**Evidence disposition.** ECH02E provides main Result 1; F/G main Result 2; I main Result 3; J main Result 4. D supplies the core recruitment model and H remains bounded diagnostic sensitivity. ECH02A/B/C and RICH01/01A/02 support Supplement S1. The separate molecular-conservation source campaign is not pooled as replication. Prior negative decisions, support stops, and all model-grid signs remain in their original receipts.

**Remaining scientific requirement.** A direct field test must join controlled or prospectively measured reproductive configurations to independently measured successful reproduction and recruitment. The source assessment and prospective design are recorded in FUNCTIONAL_ACCESSIBILITY_EMPIRICAL_DECISION_20261206.md. It is not an outcome preregistration, a demonstration of adequate power, or evidence that the experiment has been conducted. No additional outcome-tuned distance, horizon or parameter search has been performed.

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


