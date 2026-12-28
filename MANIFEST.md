# File manifest

One line on every script, results folder and split file.

- `run_experiments.sh`: Runs the jobs of one experiment, for example `bash run_experiments.sh cross_validation`.

## Data preparation (`data_prep/`)
- `ks_download.py`: Downloads the labelled GRD shards of Kuro Siwo from Hugging Face.
- `ks_cache2.py`: Converts the shards to memory-mapped arrays in `cache_ks/` (event image, two pre-event images, labels).
- `ks_worldcover.py`: Cuts ESA WorldCover 2021 to every chip and checks its alignment with the permanent-water label.
- `ks_cv_folds.py`: Splits the 43 events into the five cross-validation folds.
- `ks_preshift.py`: Brightness shift of each event for matched stacking (difference of 75th percentiles, no labels).
- `ks_wc_match.py`: For every chip, the map of a chip from another event with the closest water fraction (matched wrong map).
- `ks_premask_rule.py`: Chooses the rule for the pre-event water mask on the training events.
- `geoid_build_cache.py`: Cuts the GEOID-Flood tiles into 224 px chips in `cache_geoid/`.
- `geoid_wc_download.py`: Downloads the WorldCover tiles that GEOID-Flood needs.
- `geoid_wc_align.py`: Aligns WorldCover to every GEOID-Flood chip.
- `geoid_preshift.py`: Brightness shift of each GEOID-Flood event.
- `im_meta.py`: Reads the ImpactMesh-Flood metadata into `im_meta.csv`.
- `build_im_cache.py`: Converts ImpactMesh-Flood to arrays in `cache_im/`.
- `im_worldcover.py`: WorldCover water for the ImpactMesh-Flood test chips.
- `im_wc_trainval.py`: WorldCover water for the ImpactMesh-Flood training pool and validation chips.
- `im_preshift.py`: Brightness shift of each ImpactMesh-Flood event.

## Training (`training/`)
- `flood_ks.py`: Trains and tests one design on Kuro Siwo. `--inp` selects the design or control, `--n` the number of labels, `--fold` a cross-validation fold.
- `flood_geoid.py`: Trains and tests one design on GEOID-Flood (test split and held-out floods).
- `flood_im3.py`: ImpactMesh-Flood with a U-Net trained from scratch: event image only and pre-event stacking.
- `flood_wcin.py`: ImpactMesh-Flood with the U-Net from scratch: WorldCover and wrong-chip conditioning.
- `flood_r50.py`: ImpactMesh-Flood with the ResNet-50 U-Net. `--sup` adds suppression, `--prem` uses the matched pre-event image.
- `flood_tm.py`: TerraMind-base on Kuro Siwo.
- `flood.py`: Shared module: the U-Net trained from scratch, flips and quarter turns.
- `flood_im.py`: Shared module: input scaling and data loading for ImpactMesh-Flood.

## Evaluation and statistics (`analysis/`)
- `stats_kuro_siwo.py`: Kuro Siwo official split: paired comparisons over seeds and bootstrap intervals over events.
- `holm_main_comparisons.py`: The fifteen main comparisons: paired t-tests over seeds with Holm correction (supplement Table S26).
- `summ_cv.py`: Kuro Siwo cross-validation over all 43 events.
- `summ_geoid.py`: GEOID-Flood test split and held-out floods.
- `iso_geoid_unseen.py`: GEOID-Flood test events that are absent from training, and the ones shared with it.
- `eval_sup_means.py`: ImpactMesh-Flood: suppression on the trained models, mean over seeds.
- `v9_im_r50.py`: ImpactMesh-Flood with the ResNet-50 U-Net: event-only, conditioning, wrong-chip and pre-event models.
- `im_r50sup_summary.py`: The same network with suppression and with the matched pre-event image.
- `summ_conv.py`: Models trained on all Kuro Siwo labels for about 15 epochs.
- `summ_tm.py`: TerraMind-base against the ResNet-50 U-Net.
- `summ_tm_evprem.py`: TerraMind-base with the matched pre-event image.
- `eval_maperr.py`: Suppression with damaged maps (shifted, eroded, dilated, water bodies removed) on trained event-only models.
- `summ_controls.py`: Summary of map errors, location controls and label budget.
- `summ_evdiff.py`: Stacking the difference image against raw and matched stacking.
- `tol_check.py`: Counts the events that improve or get worse by more than 0.01 and writes the per-event changes.
- `v9_checks.py`: Suppression against conditioning per event (exact McNemar test), and the label-free brightness shift against the offset on dry ground.
- `v10_retrain.py`: Retraining control: per-event losses caused by training the event-only model a second time, next to the losses of each design.
- `v10_audit_prec.py`: Precision, recall, and the change in false alarms and correctly mapped flood for each design.
- `match_select.py`: Chooses the brightness statistic for matching on the 27 training events.
- `iso_match_ks.py`: Tests the matched models with the shift of the event, the shift of a single chip, or no shift.
- `summ_iso_match.py`: Summary of `iso_match_ks.py`.
- `brightness_v10.py`: Brightness test: adds a constant offset to the pre-event image of trained models at test time, or removes the existing one.
- `v10_bright_summary.py`: Summary of the brightness test.
- `anomaly_diag.py`: Pixel statistics of the two unusual events, 1111009 and EMSR273.
- `geoid_orbit_check.py`: Relative orbits of the GEOID-Flood image pairs, from the acquisition times in the file names.
- `v8_geoid_offsets.py`: Brightness shift and pre-event gain of each GEOID-Flood event.
- `v8_wc_overlap.py`: Agreement of WorldCover with the permanent-water label of GEOID-Flood.
- `cd_baseline.py`: Classical baseline without learning: Otsu thresholding and change detection, with and without suppression.
- `cd_summary.py`: Summary of the classical baseline.

## Figures (`figures/`)
- `fig3_per_event_cv.py`: Per-event changes in the cross-validation (Fig. 3).
- `viz_predict.py`: Predictions of five models on the test chips, and the rules that pick the chips shown.
- `fig4_predictions.py`: Predictions of the designs on five Kuro Siwo chips (Fig. 4).
- `figS9_map_errors.py`: Sensitivity of suppression to map errors (supplement Fig. S9).
- `figstyle.py`: Style shared by the figure scripts.
- `armcolors.py`: Colors of the designs.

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
- `results/results_summary/`: Summaries across datasets: per-event changes, unseen events, tolerance check, classical baseline, isolated matching, the two unusual events, orbits.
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
