<h1 align="center">PriorWater</h1>

<p align="center">
<b>Does Prior Knowledge of Water Improve Sentinel-1 Flood Mapping?<br>
Accuracy Versus Per-Event Reliability Across Benchmarks</b>
</p>

<p align="center">
Tanvir Bin Zahid <a href="https://orcid.org/0009-0007-2595-3720"><img src="https://img.shields.io/badge/ORCID-0009--0007--2595--3720-A6CE39?logo=orcid&logoColor=white" alt="ORCID 0009-0007-2595-3720" height="18"></a><br>
North South University, Dhaka, Bangladesh
</p>

<p align="center">
<img src="https://img.shields.io/badge/Paper-submitted%20to%20IEEE%20TGRS-00629B" alt="Paper: submitted to IEEE TGRS">
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
<img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
<img src="https://img.shields.io/badge/PyTorch-CUDA-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch">
</p>

<p align="center">
<a href="#overview">Overview</a> &middot;
<a href="#results">Results</a> &middot;
<a href="#repository-structure">Structure</a> &middot;
<a href="#installation">Installation</a> &middot;
<a href="#data">Data</a> &middot;
<a href="#running-the-experiments">Experiments</a> &middot;
<a href="#reproducing-the-statistics-without-data">Statistics</a> &middot;
<a href="#known-issues">Known issues</a> &middot;
<a href="#citation">Citation</a>
</p>

This is the official code release for the paper *Does Prior Knowledge of Water Improve Sentinel-1 Flood Mapping?
Accuracy Versus Per-Event Reliability Across Benchmarks*, submitted to the IEEE Transactions on Geoscience and Remote
Sensing (TGRS). It contains the training, evaluation, statistics and figure scripts, the split files, the per-run and
per-event metrics, and the pre-registration record of the experiments.

## Overview

In a single SAR image, a flooded field and a lake look the same: both are smooth water surfaces that return little
signal. A flood model therefore needs outside knowledge of where water normally is. That knowledge can come from a
pre-event Sentinel-1 image or from a static water map such as ESA WorldCover, and it can enter as a learned input or as
a rule applied after prediction. This repository compares these options under one protocol.

<p align="center"><img src="docs/designs.png" width="760" alt="The designs compared"></p>

| Design | Information source | How it enters | Retraining needed |
|---|---|---|---|
| Pre-event stacking, raw or brightness-matched | pre-event Sentinel-1 image | extra input channels | yes |
| Input conditioning | ESA WorldCover water | extra input channel | yes |
| Prediction-time suppression | ESA WorldCover water | flood logit set to -inf where the map shows water | no |
| Controls | wrong-chip, translated, water-matched and oracle maps | extra input channel | yes |

Every design is trained with 212 labelled chips (and, as a check, with all 48,617 Kuro Siwo chips) and tested on three
benchmarks with three classes (no water, permanent water, flood):

- **Kuro Siwo**: official split with 7 seeds, and 5-fold event-grouped cross-validation over all 43 events
- **ImpactMesh-Flood**
- **GEOID-Flood**: test split, the test events never seen in training, and a held-out set of 9 newer floods

## Results

1. **Performing best on average does not mean small losses on single events.** Suppression gains the least, but it hardly
   makes any event worse: on the GEOID-Flood test split no event drops by more than 0.01 IoU, against 2 with
   conditioning, 6 with the raw and 6 with the matched pre-event image (Kuro Siwo cross-validation: 2, 4, 6 and 0 of
   43). On the 9 held-out floods, pre-event stacking gives the larger average gain.
2. **Some of these losses are only training noise.** Training the event-only model a second time with the same seeds and
   chips lowers 40 of 70 seed-event pairs by more than 0.01 on the official Kuro Siwo split and 113 of 370 on
   GEOID-Flood. Conditioning lowers 11 and 39, suppression none. The raw pre-event image does fail beyond this noise on
   Kuro Siwo: two events (562 and 1111002) get worse in all seven seeds.
3. **A brightness difference between the two images is enough to cause such failures.** Adding 3 or 6 dB to, or taking it
   from, the pre-event image of trained models lowers flood IoU by 0.07 to 0.30 on ImpactMesh-Flood and by 0.02 to 0.27
   on Kuro Siwo (mean over the events whose own shift is at most 1 dB). Shifting each event's pre-event image by the
   difference of 75th percentiles (no labels needed) leaves no Kuro Siwo event worse than the event-only model in
   cross-validation, and repairs the same two events for TerraMind-base. It does not fix the GEOID-Flood failures.
4. **Map and pre-event image add up on GEOID-Flood, not on Kuro Siwo.**
5. **The gain comes from the map's location.** A map from the wrong place helps on no dataset, and the suppression gain is
   gone when the map is shifted by 320 m.
6. **With all Kuro Siwo labels** the designs keep their order in pooled IoU, and both suppression and conditioning improve
   all 10 test events.

Kuro Siwo, 43-event cross-validation (flood-water IoU averaged over events; change against the event-only model with a
95% interval over events):

| Design | Mean event IoU | Change [95% interval] | Events improved | Worst event |
|---|---|---|---|---|
| Event image only | 0.401 | -- | -- | -- |
| + WorldCover suppression | 0.467 | +0.066 [+0.049, +0.085] | 40/43 | -0.025 |
| + WorldCover conditioning | 0.516 | +0.116 [+0.084, +0.151] | 37/43 | -0.067 |
| + Pre-event image, raw | 0.535 | +0.134 [+0.088, +0.177] | 37/43 | -0.299 |
| + Pre-event image, matched | 0.581 | +0.180 [+0.153, +0.208] | 43/43 | +0.005 |

<p align="center"><img src="docs/per_event.png" width="900" alt="Per-event change in flood IoU for each design"></p>

*Per-event change in flood-water IoU against the event-only model (one dot per event, mean over seeds; grey band
+-0.01). Right: events better / worse by more than 0.01.*

<p align="center"><img src="docs/qualitative.png" width="900" alt="Five designs on five Kuro Siwo test chips"></p>

*The five designs on five Kuro Siwo test chips, picked by fixed rules (largest gain from suppression, largest gain from
conditioning, a brightness-mismatch event, largest loss from suppression, a typical chip). Numbers are flood-water IoU
for that chip.*

<details>
<summary><b>GEOID-Flood test split, 74 events</b> (mean of 5 seeds)</summary>

| Design | Pooled IoU | Mean event IoU | Events improved | Worst event |
|---|---|---|---|---|
| Event image only | 0.307 | 0.206 | -- | -- |
| + WorldCover suppression | 0.374 | 0.252 | 70/74 | -0.003 |
| + WorldCover conditioning | 0.417 | 0.292 | 67/74 | -0.016 |
| + Pre-event image, raw | 0.414 | 0.289 | 63/74 | -0.066 |
| + Pre-event image, matched | 0.420 | 0.291 | 63/74 | -0.063 |

</details>

<details>
<summary><b>Kuro Siwo with all 48,617 labels, 10 official test events</b> (about 15 epochs, mean of 3 seeds)</summary>

| Design | Pooled IoU | Mean event IoU | Events improved | Worst event |
|---|---|---|---|---|
| Event image only | 0.491 | 0.494 | -- | -- |
| + WorldCover suppression | 0.523 | 0.526 | 10/10 | +0.001 |
| + WorldCover conditioning | 0.597 | 0.651 | 10/10 | +0.030 |
| + Pre-event image, raw | 0.617 | 0.579 | 8/10 | -0.223 |
| + Pre-event image, matched | 0.635 | 0.638 | 9/10 | -0.115 |

</details>

**Which design to use**

| Situation | Best average IoU | Smallest losses on single events |
|---|---|---|
| The model cannot be retrained | suppression (the only option) | suppression |
| Retraining is possible, no pre-event image | conditioning | suppression, if a trained model has to be kept; conditioning causes fewer losses than retraining alone |
| Pre-event image, brightness shift up to 3 dB | matched stacking; add suppression where the two add up (GEOID-Flood, not Kuro Siwo) | Kuro Siwo: matched stacking; GEOID-Flood and unknown regions: suppression |
| Pre-event image of the whole event, shift above 3 dB | matched stacking | matched stacking; raw stacking can fail badly |
| Pre-event image for single chips only | do not stack; use conditioning or suppression | suppression |

The brightness shift is the difference of the 75th percentiles of VV between the two images of an event. It is computed
without labels (`ks_preshift.py`). The 3 dB threshold was set after looking at the offsets and is not validated on new
events.

## Repository structure

```
*.py, queue_*.sh   data preparation, training, evaluation and figure scripts
results/           one JSON per training run and one or more summary files per experiment
splits/            cross-validation folds, brightness shift of every event, rule of the pre-event water mask
docs/              README images and preregistration.md (hypotheses recorded before each experiment)
MANIFEST.md        one line on every script, results folder and split file
```

The scripts sit in the root because they import each other and read paths relative to the working directory
(`dataset/`, `cache_*/`, `results_*/`). Datasets, caches and model checkpoints are not included.

**Reading the metric files.** A run is called `<benchmark>_<encoder>_<input>_n<labels>_s<seed>.json`, for example
`ks_moco_evpre_n212_s3.json`. The inputs are `ev` (event image only), `evwc` (conditioning), `evrand` (wrong-chip map),
`evpre` (raw pre-event image), `evprem` (matched pre-event image) and `evoracle` (true permanent water). Kuro Siwo,
GEOID-Flood and TerraMind files hold pixel counts per event:

```
per_event[event][arm][class] = [true positives, false positives, false negatives]
arm:   base (the model as trained) or sup (the same model with WorldCover suppression)
class: flood, perm (permanent water) or water (either)
```

ImpactMesh-Flood files hold the same counts per chip (`per_chip`, in the order of `test_ids`). There `S2` is the event
image, `S21` the event and pre-event images and `S21m` the matched pair.

## Installation

Python 3.12 and one CUDA GPU; every experiment ran on an 8 GB RTX 3050. Install PyTorch for your CUDA version, then

```bash
git clone https://github.com/tanvirbinzahid/PriorWater.git
cd PriorWater
pip install -r requirements.txt
```

The versions in `requirements.txt` are the ones used. The ImpactMesh runs repeat exactly, with the U-Net trained from
scratch and with the ResNet-50 (14 of 14 repeated runs each). The ResNet-50 runs on Kuro Siwo and GEOID-Flood do not,
most likely because of non-deterministic cuDNN kernels: training the seven Kuro Siwo event-only models again changed
flood IoU by 0.024 per seed on average (at most 0.052). The SSL4EO-S12 MoCo ResNet-50 weights download through `torchgeo` and TerraMind through
`terratorch` on first use; set `HF_HUB_OFFLINE=1` once they are cached.

## Data

The datasets are not redistributed here. Each keeps its own licence; see its source.

| Dataset | Source | Preparation |
|---|---|---|
| Kuro Siwo (labelled GRD) | Hugging Face `orion-ai-lab/Kuro-Siwo-Webdataset` | `ks_download.py test_GRD`, `ks_cache2.py test_GRD`, `ks_worldcover.py test_GRD` |
| GEOID-Flood v1.0 | Hugging Face `links-ads/geoid-flood` (layers `s1grd` and `label`) into `dataset/geoid_flood/v1.0` | `geoid_build_cache.py`, `geoid_wc_download.py`, `geoid_wc_align.py` |
| ImpactMesh-Flood | Hugging Face `ibm-esa-geospatial/ImpactMesh-Flood` into `dataset/ImpactMesh-Flood/` | `im_meta.py`, `build_im_cache.py`, `im_worldcover.py`, `im_wc_trainval.py` |
| ESA WorldCover 2021 | public S3 bucket, fetched per tile by the scripts above | -- |

Notes on splits:

- Kuro Siwo's `test_GRD` folder holds all 43 events. `flood_ks.py` takes every split from it using the official event
  lists (27 training, 7 validation, 10 test) and ignores label value 3, as the official code does.
- GEOID-Flood's permanent-water layer is produced by a learned model, so it is used only as a label, never as an input.
- `ks_cv_folds.py` (seed 0), `ks_preshift.py`, `geoid_preshift.py` and `ks_premask_rule.py` regenerate the files in
  `splits/`; the copies used for the results are included.

## Running the experiments

Each training script trains one seed of one design and writes a JSON with pooled and per-event confusion counts,
including the suppressed variant. Finished runs are skipped, so a queue can be restarted after an interruption.
`run_low.py` starts a queue at low CPU priority, `run_watch.py` restarts a stalled job, and the GPU duty cycle is read
from `gpu_duty.txt` (default 0.65; write 1.0 for full speed). Table and figure numbers are those of the submitted
manuscript and its supplement (S).

| Experiment | In the paper | Training | Analysis |
|---|---|---|---|
| Kuro Siwo, official split | Tables II, III | `queue_ks.sh`; matched pre-event and oracle: `flood_ks.py --inp evprem\|evoracle --init moco --seed S --save_ckpt --out results_ks_g8` | `stats_tgrs.py` |
| Kuro Siwo, 43-event cross-validation | Table III, Fig. 3 | `queue_cv.sh` | `summ_cv.py` |
| GEOID-Flood | Tables IV, S9 | `queue_geoid.sh` (seeds 0-2), `queue_geoid_s34.sh` (seeds 3-4) | `summ_geoid.py`, `iso_geoid_unseen.py` |
| ImpactMesh-Flood | Table II | `flood_im3.py`, `flood_wcin.py` | `eval_sup_means.py` |
| ImpactMesh-Flood, ResNet-50 | Table S12 | `queue_im_r50sup.sh` (`flood_r50.py --sup [--prem]`; shift: `im_preshift.py`) | `v9_im_r50.py`, `im_r50sup_summary.py` |
| All Kuro Siwo labels | Table S37 | `queue_conv.sh` | `summ_conv.py` |
| Retraining control | Section V-D, Table S39 | event-only models a second time: `flood_ks.py --inp ev --init moco --seed S --extra_sup --save_ckpt --out results_ks_g8` and `flood_geoid.py --inp ev --init moco --seed S --out results_v10/geoid_rt` | `v10_retrain.py` |
| False alarms and missed flood | Section VI-A, Table S38 | -- | `v10_audit_prec.py` |
| Brightness test | Section V-E, Table S40 | raw pre-event models with saved weights: `flood_ks.py --inp evpre --init moco --seed S --save_ckpt --out results_v10/ks_raw` (seed 0: `queue_viz.sh`); then `brightness_v10.py --set im\|ks` | `v10_bright_summary.py` |
| Suppression against conditioning per event; label-free shift | Sections V-D, V-E | -- | `v9_checks.py` |
| Location controls, map error, label budget | Fig. 4, Tables S3, S6, S14 | `queue_tgrs.sh` | `eval_maperr.py`, `summ_tgrs.py` |
| Brightness matching | Section V-E, Table S10 | `match_select.py`, `ks_preshift.py` | `iso_match_ks.py`, `summ_iso_match.py` |
| Difference image | Table S13 | `flood_ks.py --inp evdiff --init moco --seed S --out results_ks_tgrs` | `summ_evdiff.py` |
| Events improved or worse by more than 0.01 | Fig. 3(a), Fig. S20(a) | -- | `tol_check.py` |
| Events 1111009 and EMSR273 | Table S11, Section V-H | -- | `anomaly_diag.py A\|B`, `geoid_orbit_check.py` |
| GEOID-Flood: map agreement, brightness shift | Table S8, Section S2-E | -- | `v8_wc_overlap.py`, `v8_geoid_offsets.py` |
| Classical baseline (no learning, CPU) | Table S31 | -- | `cd_baseline.py`, `cd_summary.py` |
| TerraMind-base on Kuro Siwo | Tables S17, S32 | `flood_tm.py --inp ev\|evpre --seed S`; matched pre-event: `queue_tm_evprem.sh` | `summ_tm.py`, `summ_tm_evprem.py`, `check_tm_evprem_seeds.py` |

Figures are written to `paper/figures_jstars/`:

| Figure | Script |
|---|---|
| Fig. 3, per-event changes in the cross-validation | `fig28_cv_jstars.py` |
| Fig. 4, map errors | `fig27_maperr_jstars.py` |
| Fig. S3, brightness offset of all 43 events | `fig32_offset_cv_jstars.py` |
| Fig. S18, location control and the two unusual events | `fig7_examples.py` |
| Figs. S19 and S20, GEOID-Flood | `fig29_geoid_jstars.py`, `fig30_geoid_events_jstars.py` |
| Figures of this README | `fig25_placements2_jstars.py`, `fig31_event_deltas_jstars.py`, `queue_viz.sh` with `viz_predict.py` and `fig6_qual.py` |

## Reproducing the statistics without data

The shipped metrics are enough to recompute the statistics. Copy them into the working directory (they are git-ignored
there) and run the summary scripts:

```bash
cp -r results/* splits/* .
python stats_tgrs.py          # Kuro Siwo official split: paired contrasts and event-level intervals
python summ_geoid.py          # GEOID-Flood
python summ_conv.py           # all Kuro Siwo labels
python v10_retrain.py         # retraining control
python v10_audit_prec.py      # precision, recall, false alarms
python v10_bright_summary.py  # brightness test
python v9_checks.py           # suppression against conditioning per event, label-free shift
python tol_check.py           # events improved or worse beyond a tolerance
python summ_tgrs.py           # location controls, map error, label budget
python summ_iso_match.py      # matching with other shifts
python summ_evdiff.py         # difference image
python v8_geoid_offsets.py    # brightness shift and gain per GEOID-Flood event
python summ_tm.py             # TerraMind
python summ_tm_evprem.py      # TerraMind with the matched pre-event image
python fig28_cv_jstars.py     # Fig. 3
python fig27_maperr_jstars.py # Fig. 4
```

`summ_cv.py` (which also measures brightness offsets from the images), `iso_geoid_unseen.py`, `eval_sup_means.py`,
`geoid_orbit_check.py`, `v8_wc_overlap.py` and the chip shares printed by `check_tm_evprem_seeds.py` need the prepared datasets.

The hypotheses for each round of experiments were written down before the runs (`docs/preregistration.md`).
Comparisons beyond the planned primary ones are reported with uncorrected p-values.

## Known issues

- **JRC Global Surface Water scores are wrong.** `results_im3/v3_refs.json`, `results_im3/v4_refs.json` and
  `results_ks/review_checks.json` contain scores for JRC masks (`jrc50`, `jrc25`, `jrc10`). The masks were read from the
  wrong map tiles in the Northern Hemisphere, so these entries are not valid. The paper does not use them.
- **ResNet-50 runs on Kuro Siwo and GEOID-Flood do not repeat exactly** (see Installation). Expect differences of a few
  hundredths in flood IoU per seed, and more for small events.

## Citation

If you use this code or the metrics, please cite the paper:

```bibtex
@article{zahid2026priorwater,
  title   = {Does Prior Knowledge of Water Improve {Sentinel-1} Flood Mapping? {Accuracy} Versus Per-Event
             Reliability Across Benchmarks},
  author  = {Zahid, Tanvir Bin and Uddin, Mohammad Monir},
  journal = {IEEE Transactions on Geoscience and Remote Sensing},
  year    = {2026},
  note    = {Manuscript submitted for publication}
}
```

## License

The code is released under the MIT License (see [`LICENSE`](LICENSE)). Datasets, pretrained weights and ESA WorldCover
keep their own licences and are not included.

## Contact

Tanvir Bin Zahid, tanvir.zahid@northsouth.edu. Questions and bug reports are welcome as GitHub issues.
