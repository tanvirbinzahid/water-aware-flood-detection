<h1 align="center">Official Implementation of &ldquo;Does Prior Knowledge of Water Improve Sentinel-1 Flood Mapping?&rdquo;</h1>

<p align="center">
<b>Accuracy Versus Per-Event Reliability Across Benchmarks</b>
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

This is the official implementation of the paper *Does Prior Knowledge of Water Improve Sentinel-1 Flood Mapping?
Accuracy Versus Per-Event Reliability Across Benchmarks*, submitted to the IEEE Transactions on Geoscience and Remote
Sensing (TGRS). It contains the scripts for training, evaluation, statistics and figures, the split files, the per-run and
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

*Fig. 4 of the paper in a larger version: the five designs on five Kuro Siwo test chips, picked by fixed rules (largest gain from suppression, largest gain from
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
without labels (`data_prep/ks_preshift.py`). The 3 dB threshold was set after looking at the offsets and is not validated on new
events.

## Repository structure

```
run_experiments.sh   runs the training and evaluation jobs of one experiment
data_prep/           turns the downloaded datasets and WorldCover into arrays, brightness shifts and folds
training/            one training script per dataset or network, and two shared modules
analysis/            evaluation, statistics and the classical baseline
figures/             Figs. 3 and 4 and supplement Fig. S9
results/             one JSON per training run and one or more summary files per experiment
splits/              cross-validation folds, brightness shift of every event, rule of the pre-event water mask
docs/                README images and preregistration.md (hypotheses recorded before each experiment)
MANIFEST.md          one line on every script, results folder and split file
```

Run every script from the repository root, for example `python analysis/summ_geoid.py`. Datasets, caches and model
checkpoints are not included.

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
git clone https://github.com/tanvirbinzahid/water-aware-flood-detection.git
cd water-aware-flood-detection
pip install -r requirements.txt
```

The versions in `requirements.txt` are the ones used. The ImpactMesh runs repeat exactly, with the U-Net trained from
scratch and with the ResNet-50 (14 of 14 repeated runs each). The ResNet-50 runs on Kuro Siwo and GEOID-Flood do not,
most likely because of non-deterministic cuDNN kernels: training the seven Kuro Siwo event-only models again changed
flood IoU by 0.024 per seed on average (at most 0.052). The SSL4EO-S12 MoCo ResNet-50 weights download through `torchgeo` and TerraMind through
`terratorch` on first use; set `HF_HUB_OFFLINE=1` once they are cached.

## Data

The datasets are not redistributed here. Each keeps its own licence; see its source. The preparation scripts are in
`data_prep/`.

| Dataset | Source | Preparation |
|---|---|---|
| Kuro Siwo (labelled GRD) | Hugging Face `orion-ai-lab/Kuro-Siwo-Webdataset` | `ks_download.py test_GRD`, `ks_cache2.py test_GRD`, `ks_worldcover.py test_GRD`, `ks_wc_match.py` |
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

```bash
bash run_experiments.sh cross_validation         # run all jobs of one experiment
DRY=1 bash run_experiments.sh cross_validation   # only print the commands
```

Each training script trains one seed of one design and writes a JSON with pooled and per-event confusion counts,
including the suppressed variant. Finished runs are skipped, so an experiment can be restarted after an interruption. The
GPU duty cycle is read from `gpu_duty.txt` (default 0.65; write 1.0 for full speed). The analysis scripts are in
`analysis/`. Table and figure numbers are those of the submitted manuscript and its supplement (S).

| Experiment | In the paper | `run_experiments.sh` | Analysis |
|---|---|---|---|
| Kuro Siwo, official split | Tables II, III | `kuro_siwo` | `stats_kuro_siwo.py` |
| Kuro Siwo, 43-event cross-validation | Table III, Fig. 3 | `cross_validation` | `summ_cv.py` |
| GEOID-Flood | Tables IV, S9 | `geoid_flood` | `summ_geoid.py`, `iso_geoid_unseen.py` |
| ImpactMesh-Flood | Tables II, S12 | `impactmesh` | `eval_sup_means.py`, `v9_im_r50.py`, `im_r50sup_summary.py` |
| The fifteen main comparisons | Section III-E, Table S26 | -- | `holm_main_comparisons.py` |
| Location controls, map error, label budget | Sections V-B, V-F, Tables S3, S6, S14 | `controls`, `label_budget` | `summ_controls.py` |
| All Kuro Siwo labels | Table S28 | `all_labels` | `summ_conv.py` |
| Retraining control | Section V-D, Table S30 | `kuro_siwo`, `retraining` | `v10_retrain.py` |
| Events improved or worse by more than 0.01; suppression against conditioning | Section V-D, Fig. 3(a) | -- | `tol_check.py`, `v9_checks.py` |
| Brightness matching | Section V-E, Table S10 | -- | `match_select.py`, `iso_match_ks.py`, `summ_iso_match.py` |
| Difference image | Section V-E, Table S13 | `controls` | `summ_evdiff.py` |
| Brightness test | Section V-E, Table S31 | `brightness` | `v10_bright_summary.py` |
| TerraMind-base on Kuro Siwo | Section V-G, Tables S17, S23 | `terramind` | `summ_tm.py`, `summ_tm_evprem.py` |
| Classical baseline (no learning, CPU) | Section V-G, Table S22 | -- | `cd_baseline.py`, `cd_summary.py` |
| GEOID-Flood: map agreement, brightness shift | Sections V-H, VI-A, Table S8 | -- | `v8_wc_overlap.py`, `v8_geoid_offsets.py` |
| Events 1111009 and EMSR273 | Section V-H, Table S11 | -- | `anomaly_diag.py A\|B`, `geoid_orbit_check.py` |
| False alarms and missed flood | Section VI-A, Table S29 | -- | `v10_audit_prec.py` |
| Predictions on five chips | Fig. 4 | `figure4` | -- |

The figure scripts write to `paper/figures/`.

## Reproducing the statistics without data

The shipped metrics are enough to recompute the statistics. Copy them into the working directory (they are git-ignored
there) and run the summary scripts:

```bash
cp -r results/* splits/* .
python analysis/stats_kuro_siwo.py         # Kuro Siwo official split: paired contrasts and event-level intervals
python analysis/holm_main_comparisons.py   # the fifteen main comparisons with Holm correction
python analysis/summ_geoid.py              # GEOID-Flood
python analysis/summ_conv.py               # all Kuro Siwo labels
python analysis/v10_retrain.py             # retraining control
python analysis/v10_audit_prec.py          # precision, recall, false alarms
python analysis/v10_bright_summary.py      # brightness test
python analysis/v9_checks.py               # suppression against conditioning per event, label-free shift
python analysis/tol_check.py               # events improved or worse beyond a tolerance
python analysis/summ_controls.py           # location controls, map error, label budget
python analysis/summ_iso_match.py          # matching with other shifts
python analysis/summ_evdiff.py             # difference image
python analysis/v8_geoid_offsets.py        # brightness shift and gain per GEOID-Flood event
python analysis/summ_tm.py                 # TerraMind
python analysis/summ_tm_evprem.py          # TerraMind with the matched pre-event image
python figures/fig3_per_event_cv.py        # Fig. 3
python figures/figS9_map_errors.py         # supplement Fig. S9
```

`summ_cv.py` (which also measures brightness offsets from the images), `iso_geoid_unseen.py`, `eval_sup_means.py`,
`geoid_orbit_check.py` and `v8_wc_overlap.py` need the prepared datasets.

The hypotheses for each round of experiments were written down before the runs (`docs/preregistration.md`).
That record is unedited, so it also names job scripts that `run_experiments.sh` now replaces.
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
