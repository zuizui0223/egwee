# BRASSICA01 source and eligibility audit — 2026-12-06

## Decision

**PENDING_SOURCE_AND_NOVELTY; no primary empirical result.** Brassica rapa is the strongest screened candidate for observing realized pollen-donor contributions. Its advertised records connect flowering, plant position, and genotyped progeny. This is nevertheless another secondary analysis. No association model, paternity reconstruction, new biological effect, or functional-recovery test was executed. Metadata was retrieved; the actual deposited ZIP was not downloaded, so raw row counts, joins, denominators, and current pedigree-generation code remain unverified.

## 1. Verified identity and available-record claims

Leventhal et al. (2026), *Evolution*, DOI [10.1093/evolut/qpag047](https://doi.org/10.1093/evolut/qpag047); Dryad [10.5061/dryad.tdz08kqdr](https://datadryad.org/dataset/doi:10.5061/dryad.tdz08kqdr). The repository's inline README advertises four populations: B30 and Comp in run 1, Track and FarWest in run 2, each run having one uniform and one clumped population. It reports 854 donors, 180 gene-trap maternal plants, and 1,970 genotyped offspring. Flower counts are recorded repeatedly. These numbers are **source-reported, not recomputed**.

The README lists donor count tables, coordinate files (`clump_coord.csv`, `even_coord.csv`), ten-locus genotypes (`BrapaG_[Pop].csv`), phenotypes (`BrapaP_[Pop].csv` with `id`, `offspring`, `terr`, `timevar`, `X`, `Y`, flowering traits and `sex`), and pedigree outputs (`P.1`, `P.2`, `P.3`, `prob`). It also documents within/between-hexagon analysis and unique sires per trap; neither is an unoccupied novelty claim. Most genotype files are labelled processed, not original electropherograms. [Source: Dryad inline README.]

## 2. Access and provenance

The public Dryad API returned HTTP 200 for the dataset and version-file listing. Dataset ID: 181457; version: 463639; version number: 8; publication date: 2026-09-15; advertised licence: CC0.

| File | File ID | Advertised bytes | Repository-reported SHA-256 |
|---|---:|---:|---|
| Leventhal_et_al_2026.zip | 4959416 | 1670300 | ab6403ba81dab6411686641f4f209431be02ad289ce07187ddd16faecaa025fa |
| README.md | 4959427 | 61733 | caf0f7d61320292eae454c46cfc6463b20467a3be2e3ff48652f9c95ee5e50ce |

**These digests were read from repository metadata, not verified against downloaded bytes.** Both API download endpoints returned 401; both publicly advertised file-stream links returned 403. No ZIP CRC, schema, row count, or join validation was possible. The cause of the file-stream 403 was not established; metadata availability does not imply successful file acquisition.

Author GitHub [lleventhal/Slices-in-time](https://github.com/lleventhal/Slices-in-time) contains an older `all_brass_Dec16.R` (Git blob `3e5416d13899c3159a582ca3cdad55104851badc`) but no corresponding data files. It names the same populations and references distance, phenology, and genotypes in MasterBayes. It is **not verified byte-equivalent to the deposited 2026 scripts**.

## 3. Design and limitations established in the primary preprint

The [2025 preprint, DOI 10.1101/2025.04.30.651553](https://doi.org/10.1101/2025.04.30.651553), available as author text on [ResearchGate](https://www.researchgate.net/publication/391525155_Longitudinal_and_cross-sectional_selection_on_flowering_traits_in_a_self-incompatible_annual), describes 211 donors in uniform versus 216 in clumped arrays. Thus total count is close but not exactly fixed. Six recipient positions per population were repeatedly supplied with male-sterile plants; batches and offspring are nested observations, not additional independently assigned spatial arrangements.

The study targeted roughly twelve offspring per trap. Sampled, germinated progeny cannot be substituted for total seed production or a complete failure denominator. Donor female function was unmeasured. The preprint describes randomized donor placement but does not establish random assignment of layout to field sites. The preprint reports 264 maternal plants, whereas the current README reports 180; these may include different batch sets, so denominator definitions require reconciliation against final data.

The methods jointly infer paternity and non-genetic effects, including distance and flowering traits. Consequently, using deposited sire labels as an independent validation target risks reusing the spatial assumptions. Exact lineage of the current pedigree CSV remains unverified. The joint model itself is not thereby invalid. [Source: primary preprint Methods and Discussion.]

## 4. Shared experiment and prior art

[Ison & Weis (2017), DOI 10.3732/ajb.1700210](https://onlinelibrary.wiley.com/doi/full/10.3732/ajb.1700210), describes the same summer-2011 Koffler system: six regular plots plus two additional amplified-heritability plots. The latter used assortative parental crosses, selection of offspring matching maternal flowering time, and greenhouse rearing before field placement. Matching site, year, timing, layout and methods indicate overlap; exact row-level identity has not been verified. The late pair must not be interpreted as a clean seasonal replication without resolving this genetic/developmental treatment. The 2017 archive is [Dryad 10.5061/dryad.cn1c3](https://datadryad.org/dataset/doi:10.5061/dryad.cn1c3).

## 5. Conditions before any new test

1. Obtain and hash-check the current files; establish donor–recipient–offspring keys and all deployed trap denominators.
2. Audit the current pedigree pipeline. Any external predictive test must preserve genotypic uncertainty and avoid scoring against outcomes inferred using the predictor being evaluated; genotype-only reconstruction has not been run.
3. Specify a genuinely distinct estimand before fitting. Density, distance decay, within-clump mating and unique sires are already analysed. A newly named coverage statistic alone does not establish a new biological contribution.
4. Treat layout replication as four populations, with only one of each layout per run. Model-based within-experiment evidence cannot establish a broadly replicated causal configuration effect, survivor mortality mechanism, natural recruitment, or persistent recovery.
