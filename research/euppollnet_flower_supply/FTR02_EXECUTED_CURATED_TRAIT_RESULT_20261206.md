# FTR02 executed measured corolla verification (2026-12-06)

Frozen commit 74548d947dc3618863340a534c910ebff9fbedf3; [run 47630883540](https://github.com/zuizui0223/egwee/actions/runs/47630883540), curated-flower job 146022899696 completed successfully; original executed log inspected. The aggregate artifact was not independently downloaded/compared. Protocol FTR02_CURATED_TRAIT_FREEZE_20261206.md. Liu et al. 2024 doi:10.1038/s41598-024-64755-5 original S3 workbook SHA256 815e128a35a0dd3540f23c342e2759da5863fecc62ed8b3ca000512f913b0f64 verified. All 388 rows were unique exact binomial labels with positive finite numeric corolla length in mm, no zero or invalid rows. FTR01 original NHM and corrected EuPPollNet source locks unchanged. No new source outcomes selected or raw data redistributed.

## Trait measurement agreement

| Frame | Matched species | Spearman | Pearson(log length) | Median NHM/Liu | Median absolute mm discrepancy |
|---|---:|---:|---:|---:|---:|
| All exact source matches |131|0.7029419830043807|0.5346434982966678|1.452513966480447|4.45|
| Observed same-day plant support |81|0.7148937530177834|0.5197212834553445|1.4892032762472078|4.13|

Median absolute log ratios 0.3825161751226197 and 0.4297101464562272, respectively. The NHM description-extracted tube midpoint is systematically longer on these paired species; rank agreement is moderate/strong, not interchangeable measurements. This is a source comparison, not a calibrated estimate of error relative to biological truth: anatomical definition, source population, measurement method and plant variation may differ. Do not use the ratio as an unvalidated global correction.

## Same-day observational allocation using original measured flower traits

Exact 569-date, 42-programme original cohort reconstructed; 177 of 806 normalized observed plant labels match Liu, 81 match both sources. Curated-only exclusions: 183 trait support, 294 capture coverage. Fixed eligible estimator: programme-equal probability that a randomly chosen bee capture is on a longer tube plant than a hoverfly capture, tie half.

| Endpoint | Dates | Programmes | Species | AUC | 95% programme bootstrap CI | Programmes >0.5 |
|---|---:|---:|---:|---:|---:|---:|
| Measured-only |92|22|91|0.6497752787129738|[0.6015698260433083,0.7029093531532652]|18|
| Measured-only within family |56|17|28|0.5659855665603692|[0.5344151816858674,0.6040272890683711]|14|
| Common frame NHM |25|13|33|0.622020209730472|[0.5291524585798858,0.7174671551603463]|10|
| Common frame Liu |25|13|33|0.6379911892153788|[0.5618732525693961,0.7195941351271486]|11|

All four directional gates pass. Measured-only family analysis: 60 date-family strata, five families. Common frame exclusions: 282 trait support, 262 capture coverage. Paired common-frame NHM minus Liu difference -0.01597097948490669, CI [-0.050552852471551425,0.006531295489632511]. Common within-family frame: 13 dates/9 programmes/11 species, 13 strata/two families; frozen coverage gate fails, no fit for either source. No threshold changes. This is independent trait-source sensitivity on the SAME underlying observation compilation, not independent replication of interactions. Programme bootstrap conditional on shared traits. Cross-source estimates on different frames not a quantitative source-error effect. Neither the observed morphology association nor its family-stratified persistence demonstrates causal accessibility or effective pollen delivery.

## Insect trait source and interpretation
EuPollTrait Miličić et al. 2026, doi:10.1038/s41597-026-07513-8, data 10.5281/zenodo.18032357: published methods derive bee tongue length from family and ITD allometry, and do not report comparable hoverfly tongue length. Consequently these estimates cannot independently identify effects of tongue length beyond their derivation variables, and no cross-guild mouthpart-length model is admitted. Insect source inventory job 146022900027 had not finished when this receipt was drafted; separate receipt if completed. For a later measured trait bridge, original Zurich individual measurements (different anatomical fields, source codebook required) and Dryad 10.5061/dryad.8cz8w9gm1 with measured extended proboscides across orders are candidates. Preserve distinction between actual measured length and estimated allometric length, and audit trait provenance, sampling/measurement conventions, exact species IDs and overlap. Existing ZGR02 null functional increment and GR01/Z2 temporal coverage stops remain intact. Main and theoretical egwe unchanged.
