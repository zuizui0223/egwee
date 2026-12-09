# Functional accessibility: empirical decision and prospective experiment — 2026-12-06

## 1. Current decision

**Main objective:** obtain a distinct, identifiable test connecting reproductive configuration to successful reproduction and recruitment. Replacing one species with another published demographic archive is insufficient by itself.

**Completed:** the manuscript is restructured as v0.3, with four finite-model Results and the published Echinacea/Richardson reanalysis in Supplement S1. Main figures use the completed theoretical calculations. There is no new field collection and no independent empirical validation of the dynamic model.

**Disposition:** do not fit an additional survivor-concentration regression simply to create a new Result 1. No eligibility threshold, age horizon, source exclusion or previously unsuccessful predictor has been retuned. The new source search establishes feasibility and prior-art constraints only.

## 2. Source decisions

| Programme | Information available | Material limitation | Current disposition |
| --- | --- | --- | --- |
| Echinacea / Richardson | Previously executed juvenile demography and conditional concentration analyses; 883 shared individuals | Substantial cohort overlap; no adult mating or next-generation recovery observation | Supplementary motivation. All previous results and negative decisions retained |
| Heliconia | Previously executed source and five-year cohort audits | HELI01A fails its frozen support rule; HELI02 has zero informative within-cohort flowering-allocation strata | Preserve both stop and bounded support finding; no horizon search |
| Sabatia angularis | Source reports 3,587 juveniles and survival to flowering in one population; local mapped positions | No documented reproductive-output or parent–offspring outcome; original study already addresses fine-scale density and survival | Not selected as a replacement principal result |
| Brassica rapa | Source reports mapped flowering donors, male-sterile recipients, genotyped offspring and inferred paternity in four arrays | Current raw files not acquired; pedigree provenance, full reproductive denominator, treatment history and distinct estimand unresolved | PENDING_SOURCE_AND_NOVELTY; no effect fit |

Sabatia source: [Walker & Spigler, Dryad 10.5061/dryad.d51c5b0k4](https://datadryad.org/dataset/doi:10.5061/dryad.d51c5b0k4), [article 10.1093/jpe/rtag219](https://doi.org/10.1093/jpe/rtag219). The four census years include three juvenile-to-flowering transitions. Coordinates are within sampled 1 m² plots. Survival to flowering is a developmental endpoint, not a measurement of successful reproduction. The earlier candidate DOI ending mw6m9067c was not this dataset. Raw CSV access returned HTTP 403; published counts have not been independently recomputed.

Brassica source: [Leventhal et al., Dryad 10.5061/dryad.tdz08kqdr](https://datadryad.org/dataset/doi:10.5061/dryad.tdz08kqdr), [article 10.1093/evolut/qpag047](https://doi.org/10.1093/evolut/qpag047). The repository reports 854 donors, 180 maternal traps and 1,970 offspring, but four arrays and two runs are the arrangement-level structure. Those totals are source-reported. The public metadata API succeeds, while the advertised file stream returns 403 and the API download 401. Metadata digests are not verified downloaded-file hashes. See BRASSICA01_SOURCE_AUDIT_20261206.md and .json.

Joint genotype/spatial/phenotype paternity modelling creates a risk of circular external validation if spatially informed father labels are used as independent outcomes for spatial predictors. The exact current pedigree-file lineage has not been established; this is not a finding that the original joint model is invalid. Distance, within/between clumps, temporal selection and unique sires already appear in the source work. Any reanalysis must identify a different estimand and an independent outcome construction.

The earlier [Ison & Weis 2017 study](https://doi.org/10.3732/ajb.1700210) describes the same experimental system and an amplified-heritability treatment. Exact current-file lineage remains unresolved. Two papers about overlapping experiments cannot be counted as independent replications.

## 3. Concrete first-generation experiment

**Status:** design sketch, not preregistration, an executed experiment, or evidence that the sample size is adequate. The estimand concerns the consequence of configuration after a reproductive census has been attained. It does not estimate how mortality generated that configuration.

### 3.1 Assignment before outcomes

Assemble independent arrays from already flowering plants. Fix the realized reproductive count N and a documented baseline budget F of receptive flowers before assignment. Balance plant size, developmental stage, genotype composition and verified compatibility composition. Within independently replicated source-population × site × flowering-window blocks, randomly allocate whole arrays to:

| Configuration | Natural pollen with procedural sham | Standardized known-compatible pollen supplementation |
| --- | --- | --- |
| Concentrated | C,N | C,S |
| Dispersed | D,N | D,S |

Use the same available area and comparable resources; specify layout distances prospectively from biology rather than optimizing them against reproductive outcomes. Compatibility requires controlled crosses or validated functional typing; neutral relatedness alone does not establish it. Control interference across arrays. Plants, flowers and offspring are subsamples; the independent assigned arrays replicate the configuration intervention. Replication must be set by a design-specific precision or power calculation based on independent pilot or historical information.

### 3.2 Primary response and estimand

Tag the preassignment flower set and measure viable-seed production from that set. Let Y(a,p) be array-level viable seeds divided by baseline F. Include zero-output flowers/plants, subsequent mortality and failed fruits under original assignment.

Define Δ_p = E[Y(C,p) − Y(D,p)]. The primary interaction is:

```math
\Psi = \Delta_{\mathrm{natural}} - \Delta_{\mathrm{supplemented}} .
```

Report the four treatment means, both configuration contrasts and their difference, with uncertainty at the array/block level. If compatible-pollen shortage mediates the configuration effect under the chosen conditions, effective supplementation should reduce that contribution. No universal sign in favor of concentration is assumed. Test pollen delivery and compatibility independently so an ineffective manipulation cannot be read as falsification.

Supplementation changes the experimental pollen pathway. It is not equivalent to setting c=1 in the original model: a supplied singleton may reproduce, whereas a model singleton cannot. The experiment tests a mechanistic implication, not the literal finite-chain transition law.

### 3.3 Keep pollen transfer, seed output and establishment distinct

Measure pollen receipt/fertilization, viable seeds and establishment separately. Paternity can verify successful donor contribution, provided its inference does not use the predictor being evaluated as independent validation. A sampled number of genotyped offspring is not total viable-seed production.

For a separate recipient-stage experiment, independently assign documented seed-transfer access and experimentally defined recipient conditions. Track delivered viable seeds and established offspring, including zero arrivals and failed establishment. Use both total established offspring per initial F for the full pathway, and establishment per known delivered viable seed for destination-stage performance. Do not restrict the full-pathway denominator to successful mothers.

A test of complementary environments and first recovery requires additional repeated-generation observations or manipulations of source regime, environmental complementarity and access, with the first-passage event and competing terminal event fixed before collecting outcomes. A one-season pollination study cannot validate long-term persistence.

### 3.4 Analysis and stopping discipline

Keep original randomized assignment and the preassignment denominator. Record subsequent deaths, flower loss and missingness explicitly; do not re-match on post-treatment survivor counts, selectively replace plants, or analyze only mothers producing seed. Those choices change the causal contrast.

Choose an ecologically meaningful effect range before collection. A precise near-zero interaction under a verified effective manipulation constrains the proposed pollen-limitation mechanism; a wide nonsignificant estimate does not. Specify randomization-aware contrasts, block structure, handling of missing outcomes and diagnostic sensitivity before unblinding outcomes. The present sketch supplies no invented effect size or sample-size guarantee.

## 4. Work state and next executable boundary

The current manuscript is a completed theory-led revision, not a field-validated paper. The direct experimental sketch is concrete enough to evaluate against an available species, site and material inventory. Those physical resources and measurements are not supplied by the existing archives. No authors have been contacted and no field experiment is claimed as performed.

Brassica remains a bounded, separate transmission candidate: acquiring its current bytes, reconciling treatment and sampling denominators, establishing a predictor-independent genetic likelihood, and demonstrating a distinct question are prerequisites to a new analysis. None is represented as completed. Repeating access attempts or running the already published spatial contrasts will not resolve the main claim.

## Reproducible records

- FUNCTIONAL_ACCESSIBILITY_MANUSCRIPT_V0_3_20261206.md
- FUNCTIONAL_ACCESSIBILITY_SUPPLEMENT_S1_V0_3_20261206.md
- FIGURE_CAPTIONS_V0_3_20261206.md
- SABATIA01_SOURCE_FEASIBILITY_20261206.md
- BRASSICA01_SOURCE_AUDIT_20261206.md and .json
- FIGURE_RENDER_RECEIPT_V0_3_20261206.json
