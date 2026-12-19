# File manifest

Every script, grouped by role. Shared modules are imported by the scripts above them.

## Data preparation: Kuro Siwo
- `ks_download.py`
- `ks_cache2.py`
- `ks_worldcover.py`
- `ks_cv_folds.py`
- `ks_preshift.py`
- `ks_wc_match.py`
- `ks_premask_rule.py`

## Data preparation: GEOID-Flood
- `geoid_build_cache.py`
- `geoid_wc_download.py`
- `geoid_wc_align.py`
- `geoid_preshift.py`

## Data preparation: ImpactMesh-Flood
- `im_meta.py`
- `build_im_cache.py`
- `im_worldcover.py`
- `im_wc_trainval.py`
- `im_preshift.py`

## Training
- `flood_ks.py`
- `flood_geoid.py`
- `flood_im3.py`
- `flood_r50.py`
- `flood_wcin.py`
- `flood_tm.py`

## Classical baseline (no learning)
- `cd_baseline.py`
- `cd_summary.py`

## Brightness matching
- `match_select.py`
- `iso_match_ks.py`

## Evaluation and statistics
- `eval_sup_means.py`
- `eval_maperr.py`
- `stats_tgrs.py`
- `summ_cv.py`
- `summ_geoid.py`
- `iso_geoid_unseen.py`
- `summ_tgrs.py`
- `summ_tm.py`
- `summ_tm_evprem.py`
- `check_tm_evprem_seeds.py`
- `anomaly_diag.py`
- `tol_check.py`
- `v9_im_r50.py`
- `im_r50sup_summary.py`

## Figures
- `figstyle_jstars.py`
- `armcolors.py`
- `fig25_placements2_jstars.py`
- `fig7_examples.py`
- `fig28_cv_jstars.py`
- `viz_predict.py`
- `fig6_qual.py`
- `fig27_maperr_jstars.py`
- `fig29_geoid_jstars.py`
- `fig30_geoid_events_jstars.py`
- `fig31_event_deltas_jstars.py`
- `fig32_offset_cv_jstars.py`

## Job queues
- `run_low.py`
- `run_watch.py`
- `queue_ks.sh`
- `queue_cv.sh`
- `queue_geoid.sh`
- `queue_geoid_s34.sh`
- `queue_im_r50sup.sh`
- `queue_tgrs.sh`
- `queue_tm_evprem.sh`
- `queue_viz.sh`

## Shared modules
- `flood.py`
- `flood_im.py`

## Metrics (`results/`)
- `results/results_ks/`
- `results/results_ks_cv/`
- `results/results_ks_g8/`
- `results/results_ks_tgrs/`
- `results/results_ks_budget/`
- `results/results_ks_full/`
- `results/results_ks_n1000/`
- `results/results_ks_viz/`
- `results/results_geoid/`
- `results/results_jstars/`
- `results/results_tm/`
- `results/results_im3/`
- `results/results_im3b/`
- `results/results_r50/`
- `results/results_r50sup/`
