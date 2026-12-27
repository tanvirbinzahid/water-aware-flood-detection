# File manifest

Every script and results folder with one line on what it does. Shared modules are imported by the scripts above them.

## Data preparation: Kuro Siwo
- `ks_download.py`: Downloads the labelled GRD shards of Kuro Siwo from Hugging Face.
- `ks_cache2.py`: Converts the shards to memory-mapped arrays in `cache_ks/` (event image, two pre-event images, labels).
- `ks_worldcover.py`: Cuts ESA WorldCover 2021 to every chip and checks its alignment with the permanent-water label.
- `ks_cv_folds.py`: Splits the 43 events into the five cross-validation folds.
- `ks_preshift.py`: Brightness shift of each event for matched stacking (difference of 75th percentiles, no labels).
- `ks_wc_match.py`: For every chip, the map of a chip from another event with the closest water fraction (matched wrong map).
- `ks_premask_rule.py`: Chooses the rule for the pre-event water mask on the training events.

## Data preparation: GEOID-Flood
- `geoid_build_cache.py`: Cuts the GEOID-Flood tiles into 224 px chips in `cache_geoid/`.
- `geoid_wc_download.py`: Downloads the WorldCover tiles that GEOID-Flood needs.
- `geoid_wc_align.py`: Aligns WorldCover to every GEOID-Flood chip.
- `geoid_preshift.py`: Brightness shift of each GEOID-Flood event.

## Data preparation: ImpactMesh-Flood
- `im_meta.py`: Reads the ImpactMesh-Flood metadata into `im_meta.csv`.
- `build_im_cache.py`: Converts ImpactMesh-Flood to arrays in `cache_im/`.
- `im_worldcover.py`: WorldCover water for the ImpactMesh-Flood test chips.
- `im_wc_trainval.py`: WorldCover water for the ImpactMesh-Flood training pool and validation chips.
- `im_preshift.py`: Brightness shift of each ImpactMesh-Flood event.

## Training
- `flood_ks.py`: Trains and tests one design on Kuro Siwo. `--inp` selects the design or control, `--n` the number of labels, `--fold` a cross-validation fold.
- `flood_geoid.py`: Trains and tests one design on GEOID-Flood (test split and held-out floods).
- `flood_im3.py`: ImpactMesh-Flood with a U-Net trained from scratch: event image only and pre-event stacking.
- `flood_r50.py`: ImpactMesh-Flood with the ResNet-50 U-Net. `--sup` adds suppression, `--prem` uses the matched pre-event image.
- `flood_wcin.py`: ImpactMesh-Flood with the U-Net from scratch: WorldCover and wrong-chip conditioning.
- `flood_tm.py`: TerraMind-base on Kuro Siwo.

## Classical baseline (no learning)
- `cd_baseline.py`: Classical baseline without learning: Otsu thresholding and change detection, with and without suppression.
- `cd_summary.py`: Summary of the classical baseline.

## Brightness matching and brightness test
- `match_select.py`: Chooses the brightness statistic for matching on the 27 training events.
- `iso_match_ks.py`: Tests the matched models with the shift of the event, the shift of a single chip, or no shift.
- `summ_iso_match.py`: Summary of `iso_match_ks.py`.
- `brightness_v10.py`: Brightness test: adds a constant offset to the pre-event image of trained models at test time, or removes the existing one.
- `v10_bright_summary.py`: Summary of the brightness test.

## Evaluation and statistics
- `eval_sup_means.py`: ImpactMesh-Flood: suppression on the trained models, mean over seeds.
- `eval_maperr.py`: Suppression with damaged maps (shifted, eroded, dilated, water bodies removed) on trained event-only models.
- `stats_tgrs.py`: Kuro Siwo official split: paired comparisons over seeds and bootstrap intervals over events.
- `summ_cv.py`: Kuro Siwo cross-validation over all 43 events.
- `summ_geoid.py`: GEOID-Flood test split and held-out floods.
- `iso_geoid_unseen.py`: GEOID-Flood test events that are absent from training, and the ones shared with it.
- `summ_tgrs.py`: Summary of map errors, location controls and label budget.
- `summ_tm.py`: TerraMind-base against the ResNet-50 U-Net.
- `summ_tm_evprem.py`: TerraMind-base with the matched pre-event image.
- `check_tm_evprem_seeds.py`: The same comparison per seed for events 562, 1111002 and 205.
- `anomaly_diag.py`: Pixel statistics of the two unusual events, 1111009 and EMSR273.
- `tol_check.py`: Counts the events that improve or get worse by more than 0.01 and writes the per-event changes.
- `v9_im_r50.py`: ImpactMesh-Flood with the ResNet-50 U-Net: event-only, conditioning, wrong-chip and pre-event models.
- `im_r50sup_summary.py`: The same network with suppression and with the matched pre-event image.
- `summ_conv.py`: Models trained on all Kuro Siwo labels for about 15 epochs.
- `v10_retrain.py`: Retraining control: per-event losses caused by training the event-only model a second time, next to the losses of each design.
- `v10_audit_prec.py`: Precision, recall, and the change in false alarms and correctly mapped flood for each design.
- `v9_checks.py`: Suppression against conditioning per event (exact McNemar test), and the label-free brightness shift against the offset on dry ground.
- `summ_evdiff.py`: Stacking the difference image against raw and matched stacking.
- `v8_geoid_offsets.py`: Brightness shift and pre-event gain of each GEOID-Flood event.
- `v8_wc_overlap.py`: Agreement of WorldCover with the permanent-water label of GEOID-Flood.
- `geoid_orbit_check.py`: Relative orbits of the GEOID-Flood image pairs, from the acquisition times in the file names.

## Figures
- `figstyle_jstars.py`: Style shared by the figure scripts.
- `armcolors.py`: Colors of the designs.
- `fig25_placements2_jstars.py`: The designs on one Kuro Siwo chip (figure in the README).
- `fig7_examples.py`: Location control and the two unusual events (supplement Fig. S18).
- `fig28_cv_jstars.py`: Per-event changes in the cross-validation (main Fig. 3).
- `viz_predict.py`: Predictions of five models on the test chips, and the rules that pick the chips shown.
- `fig6_qual.py`: Five designs on five chips (figure in the README).
- `fig27_maperr_jstars.py`: Sensitivity of suppression to map errors (main Fig. 4).
- `fig29_geoid_jstars.py`: GEOID-Flood: IoU of each design (supplement Fig. S19).
- `fig30_geoid_events_jstars.py`: GEOID-Flood: per-event changes (supplement Fig. S20).
- `fig31_event_deltas_jstars.py`: Per-event changes on Kuro Siwo and GEOID-Flood (figure in the README).
- `fig32_offset_cv_jstars.py`: Brightness offset and pre-event gain for all 43 events (supplement Fig. S3).

## Job queues
- `run_low.py`: Starts a command at low CPU priority (Windows).
- `run_watch.py`: Runs a job and restarts it if its log stops changing.
- `queue_ks.sh`: Kuro Siwo official split: 4 inputs, 7 seeds.
- `queue_cv.sh`: Kuro Siwo cross-validation: 4 inputs, 3 seeds, 5 folds.
- `queue_geoid.sh`: GEOID-Flood, seeds 0 to 2.
- `queue_geoid_s34.sh`: GEOID-Flood, seeds 3 and 4.
- `queue_im_r50sup.sh`: ImpactMesh-Flood with the ResNet-50 U-Net: suppression and matched pre-event image, 7 seeds.
- `queue_tgrs.sh`: Map errors, location controls and label budget on Kuro Siwo.
- `queue_tm_evprem.sh`: TerraMind-base with the matched pre-event image, 7 seeds.
- `queue_viz.sh`: Seed-0 models with saved weights for the qualitative figure.
- `queue_conv.sh`: All 48,617 Kuro Siwo labels, 45,600 steps: 4 inputs, 3 seeds.

## Shared modules
- `flood.py`: First version of the training code; its U-Net and its flips and quarter turns are imported by the scripts above.
- `flood_im.py`: Input scaling and data loading for ImpactMesh-Flood, imported by the scripts above.

## Metrics (`results/`)
- `results/results_ks/`: Kuro Siwo official split, 212 labels, seeds 0 to 6: event image only (`ev`), conditioning (`evwc`), wrong-chip map (`evrand`), raw pre-event image (`evpre`), pre-event image plus map (`evprewc`), and summaries.
- `results/results_ks_cv/`: Cross-validation over 43 events: `ev`, `evwc`, `evpre`, `evprem`, 3 seeds, 5 folds.
- `results/results_ks_g8/`: Official split, seeds 0 to 6: matched pre-event image (`evprem`), oracle map (`evoracle`), and a second set of event-only runs (the retraining control).
- `results/results_ks_tgrs/`: Official split: translated map (`evwcshift`), matched wrong map (`evrandm`), pre-event water mask (`evpm`), oracle map plus matched image (`evpremor`), difference image (`evdiff`).
- `results/results_ks_budget/`: Label budget with a fixed number of steps: 212 and 1,000 labels, 4,000 steps, batch 16.
- `results/results_ks_full/`: All 48,617 labels, 4,000 steps (about 1.3 epochs).
- `results/results_ks_n1000/`: 1,000 labels, 4,000 steps, batch 8.
- `results/results_ks_viz/`: Seed-0 models of the qualitative figure.
- `results/results_geoid/`: GEOID-Flood, 212 labels, seeds 0 to 4; each file has the test split and the held-out floods.
- `results/results_jstars/`: Summaries across datasets: per-event changes, unseen events, tolerance check, classical baseline, isolated matching, the two unusual events, orbits.
- `results/results_tm/`: TerraMind-base on Kuro Siwo, seeds 0 to 6: `ev`, `evpre`, `evprem`.
- `results/results_im3/`: ImpactMesh-Flood, U-Net from scratch: event image only (`c3_S2`), pre-event stacking (`c3_S21`), label budgets, and runs of the supplement.
- `results/results_im3b/`: ImpactMesh-Flood, U-Net from scratch: conditioning (`c3wc`), wrong-chip map (`c3rand`), pre-event image plus map (`c3wcpre`), and variants of the pre-event model.
- `results/results_r50/`: ImpactMesh-Flood, ResNet-50 U-Net, seeds 0 to 6: event image only, pre-event image, conditioning, wrong-chip map.
- `results/results_r50sup/`: The same network with suppression and with the matched pre-event image (`S21m`).
- `results/results_ks_conv/`: All 48,617 labels, 45,600 steps (about 15 epochs), 3 seeds.
- `results/results_v10/`: Retraining control on GEOID-Flood (`geoid_rt/`), brightness test (`bright_*.json`), the raw pre-event models trained again for it (`ks_raw/`), and the summaries of the retraining control, the false alarms and the brightness test.

## Split files (`splits/`)
- `splits/cache_ks/test_GRD/cv_folds.json`: the five cross-validation folds of the 43 Kuro Siwo events.
- `splits/cache_ks/test_GRD/pre_shift_q75.json`, `splits/cache_geoid/pre_shift_q75.json`, `splits/cache_im/pre_shift_q75.json`: brightness shift (VV, VH) of each event.
- `splits/cache_ks/test_GRD/pre_mask_rule.json`: rule of the pre-event water mask.
