# SABATIA01 source feasibility audit — 2026-12-06

## Decision

The publicly documented Walker–Spigler dataset supports juvenile spatial geometry and survival to flowering in one population. It does not contain the reproductive or intergenerational endpoints needed to test whether spatially distributed survivors regain mating/reproductive function. Do not promote a second survivor-pattern reanalysis to the principal empirical result.

## Verified original sources

- Dataset: Walker, M.; Spigler, R. (2026). Data and code from: Fine-scale density dependence in a spatially heterogeneous plant population. Dryad. https://doi.org/10.5061/dryad.d51c5b0k4
- Article: Spigler, R.; Walker, M. (2026). Fine-scale density dependence in a spatially heterogeneous plant population. Journal of Plant Ecology, rtag219. https://doi.org/10.1093/jpe/rtag219
- Accepted manuscript: https://academic.oup.com/jpe/advance-article-pdf/doi/10.1093/jpe/rtag219/71025593/rtag219.pdf (Methods, pp. 7–8; parsed lines 139–178).
- `10.5061/dryad.mw6m9067c` is NOT this dataset. It refers to a different PlantPopNet derivative and should not be reused as the Sabatia source identifier.

## Evidence matrix

| Requirement | Verified information | Interpretation |
|---|---|---|
| Independent population replication | One approximately 0.55 ha Pennsylvania grassland population, UB2 | Repeated plots are within-population sampling, not independent populations |
| Sampling | Fifty 1 m × 1 m plots initially centered on existing adults in 2019; resampled and supplemented in later years | Initial ascertainment is adult-centered; full population spatial coverage is not observed |
| Juvenile transitions | 3,587 juveniles, four size-census years 2019–2022, flowering survival followed for 2019–2021 | Three annual juvenile-to-adult transition cohorts, not four generations |
| Positions | X_c/Y_c in centimeters within each plot; centers of 1.25 cm subcells or 0.625 cm microcells | Quantized local geometry; not exact continuous coordinates or a common site-wide coordinate frame |
| Development | Adult_ID assigned upon survival to flower; binary Survival | Direct maturation endpoint is better than age-survival alone |
| Actual reproductive function | Documented file inventory has no flowering phenology, pollen receipt, seed/fruit output, paternity, compatibility, or offspring-parent linkage | Cannot identify successful mating or recovery from flowering alone |
| Mating biology | Biennial, self-compatible, mixed-mating to fully outcrossing populations | Pair availability cannot be equated to strict obligate-mate limitation |
| Original analysis | Size and survival versus concentric/annular juvenile density, nearest-neighbor characteristics, DBSCAN neighborhoods and size inequality | Density and spatial juvenile performance are already central published results |

## Data availability and limits of this audit

Dryad lists `README.md`, `Walker_Spigler_plant_spatial_data.csv`, `Walker_Spigler2026_DBSCAN_inequality.R`, and `Walker_Spigler2026_size_survival.R`. The published README was read in full via the Dryad landing page. Its listed variables are individual/plot/year/date IDs, x/y, size, adult ID, survival, neighborhood counts, nearest-neighbor metrics, subcell IDs, and annular densities. `NA` denotes missing.

The CSV download link resolves to https://datadryad.org/downloads/file_stream/4939457. The web retrieval tool could not fetch that stream; a local urllib request returned HTTP 403. Thus this audit did not acquire raw CSV bytes, verify hashes, enumerate unique plot-year IDs, count outcomes, or fit a model. No source-level numbers are represented as independently recomputed.

## Narrow analysis that would be possible, but does not solve the main objective

Conditional on the observed flowering-survivor count in each plot-year, assess whether survivor geometry differs from uniform thinning of observed juvenile positions, with quantization and edge effects respected. This would characterize developmental spatial filtering in one population. It would remain secondary analysis, substantially adjacent to the original paper's density-dependent survival question, and would not test reproductive recovery. Accordingly it should not be run merely to obtain a replacement Result 1.

## Next evidence needed

A verified link from Adult_ID to time-resolved flowering, actual seed/pollen outcomes, or offspring data, plus a defensible source of replication and externally justified interaction scale. A shorter generation time alone is insufficient. No author contact was made.
