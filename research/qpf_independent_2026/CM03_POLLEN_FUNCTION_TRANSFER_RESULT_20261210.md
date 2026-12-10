# CM03 — direct pollen-function assays and transfer limits (2026-12-10)

## Source and execution

Koski, Ison, Padilla, Pham & Galloway (2018), Proc. R. Soc. B 285:20180635, DOI 10.1098/rspb.2018.0635. Public CC0 original dataset DOI 10.5061/dryad.5nj81nf, Zenodo Dryad mirror 4969330. Original paper already establishes visitor-group differences, pollen depletion and 63% in-sample explained variation of pollen limitation (PL) by visitor-group rates. No claim of rediscovery or contradiction: our distinct fixed-ridge population-heldout comparison uses raw rates and source-defined derived function indices. Original article text and archive codebook inspected; PDF screenshot unavailable. CM03A source gate 48493413085 verified original 150338 bytes, MD5 2d26307743e8a22384781854b8f2f33b, SHA256 b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27. CM03B protocol frozen d542022be9c19d510c431aa58bfdf5369e1da7de. Synthetic tests, checksum and source population closure all PASS, [run 48493745079](https://github.com/zuizui0223/egwee/actions/runs/48493745079), job 148970770229, exact head 81a869ae7997bba4e652f27ff7c77063d89593e0. Aggregate artifact 16375329634 SHA256 456e416cdbf07a7918138fd194eaa9338143b61e70a5ee016da1c0d558574764; permanent aggregate receipt 685cf2f22765387397aa985adc1078b4cc51b01e. No population/flower identifiers or raw rows exported. Separate study from 2025 hair data; possible shared underlying natural populations with other C. americana research, not counted as multiple independent tests of a single mechanism.

## Direct assays, not linked pollen trajectories

| Group | Removal, n / mean grains | Deposition, n / mean corrected pollen | Seeds per single visit, n / mean |
|---|---:|---:|---:|
| Bumblebee (B) | 33 / 5247.47 | 32 / 37.33875 | 31 / 11.51613 |
| Megachile campanulae (M) | 59 / 8797.74 | 30 / 36.12 | 54 / 7.24074 |
| Small bees (H) | 37 / 4048.65 | 31 / 30.95871 | 33 / 3.03030 |

All three assay arithmetic/schema checks pass; 129, 93, 118 observations from separate flowers, no event pairing. Means are unadjusted descriptive summaries and may differ from original site/date-adjusted model means and the archived population calibration coefficients. No independent inference of visitor differences. Ratio of independent means is not a measured pollen-transfer probability or male paternity. The small-bee group includes multiple taxa; it is not equivalent to all halictid species or Izu pollinators. C. americana is autotetraploid; do not apply the diploid CP02 genealogy model directly.

## Population functional proxy geometry

23 populations. The archived sex-phase shares and group single-visit deposition/removal coefficients are constant across populations; all archived hourly values and removal-minus-deposition arithmetic reproduce with maximum absolute error zero. R = sum(group hourly pollen-removal index), P = sum(group hourly pollen-deposition index), V = total visitation. The original source population calibration weights are B female proportion .5294, deposition 41.78, removal 5261.05; M .3658,25.5253,10460.09; H .2735,22.0423,5734.76; male shares 1 minus female. R and P are source-derived pooled-calibration projections, not local realized counts, actual donor-to-recipient transfers or compatible pollen.

| Pair | Pearson r | Kendall tau-b | discordant population pairs / 253 |
|---|---:|---:|---:|
| R vs P | .994478 | .826087 | 22 |
| V vs P | .995406 | .826087 | 22 |
| V vs R | .999401 | .968379 | 4 |

The indices are distinct by definition and can change pairwise rankings, but empirically near-collinear in this population frame. Since R,P are fixed linear combinations of B/M/H rates, they cannot contain additional independent information; a lower-dimensional projection can only alter regularization/constraints and predictive performance. Do not interpret high correlation as evidence that removal measures realized deposition, or rank discordance as proof of genetic consequences.

## Frozen held-out test

Population-equal leave-one-population-out, sqrt(recorded PL), fixed ridge lambda 1 with train-only standardization. Original recorded PL retained (no invented denominator change). MSEs:

| Predictor set | held-out MSE |
|---|---:|
| mean only | .0489626729 |
| total visits | .0535666588 |
| three visitor-group rates (primary comparator) | .0492135796 |
| R,P (primary candidate) | .0471699336 |
| removal R only | .0520917465 |
| deposition P only | .0481294961 |
| depletion R-P only | .0521061754 |

Primary point gain .002043646 (4.1526% relative), 9/23 positive folds, descriptive fixed-fold paired bootstrap percentile 95% [-.0166904342,+.0274092631]. Frozen positive criterion fails (requires at least 16/23 positive, positive mean and lower bound >0). vs mean-only R,P point gain 3.6614%, 15/23, interval [-.0002872062,+.0043424717]; no secondary promotion. One large positive paired difference (.2303243) exceeds total primary gain (.0470039), so mean gain is concentrated; do not exclude any fold or retune. These are held-out scores within one study, not new-site intervention evidence or independent training-set CI. Do not infer that the authors' original in-sample association is absent. All frozen models retained, no further variants.

## Biological interpretation and next measurement gate

Male-phase length, floral size, pollen removal, compatible deposition, and realized paternal contribution are separate endpoints. Fixed group averages applied to visits do not recover local variation in pollen export or compatibility. Directly measure recipient-specific compatible pollen and donor contribution rather than extend models based solely on visit counts. The related 2019 paper Koski et al. DOI 10.1002/ajb2.1342 already reports a joint pollen limitation x autonomy association with outcrossing in 23 C. americana populations. Any future data reconciliation must audit exact population/year keys and previously analysed effects before opening outcome or fitting, and must not count overlapping populations as independent replication or claim discovery of the published interaction. The focal Campanula punctata/microdonta common-garden removal/touch/age experiment and maternal-output weighted paternity remain the critical direct test of compensation. No actual N_e, SI-locus mechanism, Izu pollen-removal intervention, or male fitness compensation established here. Preserve all prior PC/CP/SC/CM results, parent theories and main. Keep draft.