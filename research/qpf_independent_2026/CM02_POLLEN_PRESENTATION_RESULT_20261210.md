# CM02 — pollen presentation dynamics and the limits of static floral morphology (2026-12-10)

## Scientific correction to CM01

Longer morphological staminate phase is not necessarily compensation through realized pollen export. Richardson & Stephenson 1989 (10.2307/2444347) demonstrated a causal response of male phase duration to experimentally altered pollen removal in C. rapunculoides. Evanhoe & Galloway 2002 (10.3732/ajb.89.4.587) distinguished morphological and functional phases in C. americana, where function saturates within hours. Vranken et al. 2014 (10.1111/plb.12097) showed manipulation of pollen-collecting hairs accelerates transition and reduces sexual overlap in C. trachelium; C. medium 2019 (10.1007/s10265-019-01090-1) showed both a response of phase duration to removal and decreasing pollen viability with floral age. These are existing results, not new discoveries. Izu observations cannot distinguish inherited timing or feedback from realized pollen removal. Do not infer functional compensation from multiplying organ mass and phase duration.

## Original independent data source and execution

Makowski et al. 2025, Trait specialization facilitates autonomous selfing ability in a mixed-mating plant, American Journal of Botany (10.1002/ajb2.70095); original public dataset 10.5281/zenodo.15803003. The authors already reported longer initial pollen-collecting hairs and faster retraction in high-autonomy populations, convergence after six hours. CM02B is a different, explicitly bounded predictive question about the *later-only* structural state (6–21 h), not new evidence of convergence or male fitness. Source-only CM02A 48492445333 recovered the 22,769-byte original workbook, SHA256 a64247e7146c2801418c9868215a5e24000fa62958877dd081650c4ebbba0e8c; three sheets. CM02B frozen protocol ba91d46e9dae557a233ccb49032cc9647864c68a. Initial run 48492673271 STOP because time cells are strings rather than numeric; source-only diagnosis 48492771294 confirmed exactly 0,6,9,21 as strings, 36 complete rows, 9 populations, unique four timepoints per population, autonomy constant within population. Amendment 9349bbd1da5a84406b2bb6aaaa068dd2b421c006 before outcome values; type-only repair 40996bd51d400480f96b10069ecf84fac5ef862a. [Successful run 48492856716](https://github.com/zuizui0223/egwee/actions/runs/48492856716), synthetic tests pass, source checks pass. Artifact 16374838032 SHA256 009c98cfa9b89083c28bd8bf1aec1bcb374fabfb042b27a62cc36dd9a20dc574; receipt 771f6546a673d89894e28d667fdd12256f7d08a8. No raw rows or population IDs committed.

## Results: descriptive reanalysis

Source population-level weighted hair length (40x, 15.26 pix per .05 mm). The nine populations have 36 population-time cells; not 36 independent populations or individual trajectories. Same original populations, timepoint-specific flowers not necessarily identical individuals.

| Time after anthesis | mean mm | across-population SD mm | CV |
|---|---:|---:|---:|
| 0 h | .303671 | .049524 | .163085 |
| 6 h | .163674 | .022333 | .136445 |
| 9 h | .142429 | .029466 | .206884 |
| 21 h | .127047 | .045542 | .358464 |
| 6–21 h time-weighted mean | .138401 | .028087 | .202940 |

Across-population Pearson r: autonomy versus opening hair length .842137; autonomy versus future-only time average .227012; opening versus future-only mean .403386. Descriptive, no formal difference test. At six hours absolute SD declines relative to opening (about 55% lower), then increases; no permanent homogenization. Mean length at six hours is 53.90% of opening. Source values are morphological proxies normalized using initial population mean hair number, a common denominator that may couple timepoint estimates; no direct viability or pollen export.

## New analysis: hold out entire populations

Outcome y = trapezoidal average of source lengths 6,9,21 h, excludes opening. Nine population-equal leave-one-population-out folds. Baseline training mean; ridge lambda=1, train-only standardization. All folds retained.

| Predictor | held-out MSE mm² | relative gain in MSE vs baseline | positive folds |
|---|---:|---:|---:|
| training mean only | .0008874931 | reference | — |
| opening length (primary) | .0009462785 | -6.6238% | 5/9 |
| autonomy (secondary) | .0009793706 | -10.3525% | 5/9 |
| both (secondary) | .0010361870 | -16.7544% | 4/9 |

Primary absolute mean gain -0.0000587854 mm², fixed paired fold bootstrap 95% [-0.0003715775, +0.0002301629]; this is descriptive uncertainty across fixed fold scores, not a CI from independent training populations. Frozen positive gate fails (requires positive mean gain, >=7/9 positive, lower percentile >0). Secondary tests not selected as alternatives. Thus there is no supported out-of-population predictive improvement for the specified later-only proxy, not evidence for exact absence of association. No model retuning, no new variants. n=9 and within-study common garden restrict inference; neither future male RS nor genetic consequences measured. Do not treat the C. americana study's previously measured autonomy values as independent new experiments or as natural selfing rates.

## Next field study: discriminating the competing mechanisms, not more models

Within focal C. microdonta (Oshima/Toshima/Niijima) and mainland C. punctata if feasible: randomize flowers within mapped genets in common garden to standardized 0%, 50%, 100% pollen removal, a mechanical-contact sham (as comparable as possible without pollen removal), and live-visitor observation on intact flowers. Measure stylar hair length/retraction, viable pollen remaining, pollen actually attached to visitor, loss to petal/ground, stigma opening, compatible recipient deposition; distinguish actual pollen depletion from touching response and aging. Include both no-contact and sham treatments, record actual removed quantity, avoid assuming perfect independent manipulation of touch vs depletion. Repeated pollen measurements must account for destructive sampling using matched flowers, not invented longitudinal individual pairing. Test region/individually assayed SI status × treatment effects on timing and functional pollen trajectory at replicated plant/site levels. Common-garden persistence alone does not establish heritability; crossing/family design needed. A separate matched donor-recipient/paternity and seed recruitment assay is necessary to test whether duration or presentation compensates male fitness and changes parental contribution distribution D or actual Ne. CM01, PC01–04, SC01, CP01–02 unchanged; keep PR draft. No new Campanula punctata/microdonta molecular data or causal compensation inferred.
