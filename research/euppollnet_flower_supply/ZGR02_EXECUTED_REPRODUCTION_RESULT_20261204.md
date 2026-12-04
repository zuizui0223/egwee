# ZGR02 executed garden-heldout reproductive prediction (2026-12-04)
Frozen executable commit ba83b56391cffb3a787db95927e97b6fba0da71f; [original-source run 47304208694](https://github.com/zuizui0223/egwee/actions/runs/47304208694), job 144942979024 completed success, synthetic tests pass. Receipt transcribed from job log; output ZIP not independently downloaded. Original EnviDat ZIP hash checked by executable; author explanatory tables fetched at fixed BetterBlooms commit d6361f6874398e797322afe07a8fea85a3c7e927. Source selection/exclusions in frozen ZGR02_REPRODUCTION_FREEZE_20261204.md. Author paper 10.1111/1365-2664.70384 already reports group associations with reproduction; this is a new fixed predictive comparison of guild composition beyond quantity and habitat, not an original discovery of a guild association.

## Original data and complete case coverage
5794 individual captures, 27 no raw roster, six no positive flower, 286 not admitted by adult==1 & nectar_robber==0; 5475 captures admitted. No unclassified nonfocal exclusions after this filter. 670 original observed windows. Source capture quantity is an effort-standardized record index, not complete visitation or actual pollen delivery. Observer minutes shared among blooming taxa per source procedure, not exclusive species-specific effort.
| Endpoint | Raw rows | Source garden exclusions | Explicit exclusion | No assessed inflorescence | Eligible rows | Complete gardens |
|---|---:|---:|---:|---:|---:|---:|
| carrot log1p equal-plant mean sampled-umbel seed count |284|13|7|0|264|23|
| radish fruit set |786|35|0|0|751|23|
| sainfoin fruit set |72|9|0|1|62|20|
| comfrey seed-bearing flower fraction |163|6|4|0|153|23|
All four >=15 gardens and 23 union >=20; no outcome or eligibility retuning.

## Fixed model result
M0 (effort, flower abundance, all-admitted-capture rate, zero-capture indicator, local insect-pollinated floral richness, Urban_500) vs M1 (M0 plus wild-bee and hoverfly shares); separate species-specific ridge models, alpha=4, training-only predictor/response standardization, leave-one-garden-out. Garden-equal loss after averaging available plant outcomes; fixed-forecast garden bootstrap 2000 replicates, not independent study or full-refit interval.
| Endpoint | Gardens | M0 MSE | M1 MSE | Strict positive folds |
|---|---:|---:|---:|---:|
| carrot |23|1.3846604423611375|1.535067459086255|10|
| radish |23|0.9310013737709554|1.00022710035218|12|
| sainfoin |20|1.3661217821211444|1.2104166835875807|11|
| comfrey |23|0.991367355435174|0.991367355435174|7|
Overall M0=1.2316437033338306, M1=1.2575965529517859, delta M0-M1=-0.025952849617955298 (relative improvement -2.10717186697%), 12/23 gardens strictly positive; 95% fixed forecast interval [-0.13843814820602243,0.06965114445828724]. **NO_SUPPORTED_COMPOSITION_INCREMENT**. The comfrey means agree to displayed precision; strict fold wins may reflect floating-point ties and are not biological evidence. Species results are descriptive only and not independently tested; do not select sainfoin after observing the output. No demonstrated equivalence of guilds, no causal lack of functional compensation, no refutation of published association results. ZGR01 positive partition and Z2/GR01 coverage stops remain unchanged.

Limits: four selected phytometers, 23 gardens, one programme, observation weeks shorter than whole reproductive exposure, coarse guilds, capture/detection selection, unknown pollen quality, and residual contextual confounding. Complete case sample and author exclusion flags are explicit; source codebook flag meanings not independently confirmed in this run. The use of author baseline and strict binary flag interpretation was specified before fit. Raw values not redistributed. No main or theoretical egwe changes.
