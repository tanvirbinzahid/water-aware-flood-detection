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
<a href="#installation">Installation</a> &middot;
<a href="#data">Data</a> &middot;
<a href="#running-the-experiments">Experiments</a> &middot;
<a href="#reproducing-the-statistics-without-data">Statistics</a> &middot;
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

Every design is trained with 212 labelled chips and tested on three benchmarks with three classes (no water, permanent
water, flood):

- **Kuro Siwo**: official split with 7 seeds, and 5-fold event-grouped cross-validation over all 43 events
- **ImpactMesh-Flood**
- **GEOID-Flood**: test split, the test events never seen in training, and a held-out set of 9 newer floods

## Results

1. **Best on average is not the same as most reliable.** Suppression gives the smallest average gain but almost never
   makes an event worse: on the GEOID-Flood test split no event drops by more than 0.01 IoU with suppression, against 2
   with conditioning, 6 with the raw and 6 with the matched pre-event image (Kuro Siwo cross-validation: 2, 4, 6 and 0
   of 43). On the 9 held-out floods, pre-event stacking gives the larger average gain.
2. **A brightness mismatch explains the pre-event failures on Kuro Siwo.** The raw pre-event image loses on events where
   dry land is more than 3 dB brighter or darker than in the event image. Shifting each event's pre-event image by the
   difference of 75th percentiles (no labels needed) leaves no event worse than the event-only model. The shift also
   repairs the same two failing test events for TerraMind-base. It does not fix the GEOID-Flood failures.
3. **Map and pre-event image complement each other on GEOID-Flood, not on Kuro Siwo.**
4. **The gain comes from the map's location.** A map from the wrong place helps on no dataset, and the suppression gain
   shrinks as the map is shifted from 40 m to 640 m.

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

**Which design to use**

| Situation | Recommended design |
|---|---|
| The model cannot be retrained | suppression |
| Retraining is possible, no pre-event image | conditioning |
| Pre-event image with a dry-land offset of at most 3 dB | matched stacking, plus suppression where the two are complementary |
| Only chip-level statistics and a large offset | do not stack; use conditioning or suppression |

## Repository structure

```
*.py, queue_*.sh   data preparation, training, evaluation and figure scripts (see MANIFEST.md)
results/           one JSON per training run (pooled and per-event confusion counts) and summary files
splits/            Kuro Siwo cross-validation folds, per-event matching shifts and the pre-event mask rule
docs/              README images and preregistration.md (hypotheses recorded before each experiment)
```

The scripts sit in the root because they import each other and read paths relative to the working directory
(`dataset/`, `cache_*/`, `results_*/`). Datasets, caches and model checkpoints are not included.

## Installation

Python 3.12 and one CUDA GPU; every experiment ran on an 8 GB RTX 3050. Install PyTorch for your CUDA version, then

```bash
git clone https://github.com/tanvirbinzahid/PriorWater.git
cd PriorWater
pip install -r requirements.txt
```

The versions in `requirements.txt` are the ones used. The ImpactMesh U-Net trains deterministically. The ResNet-50 runs
use non-deterministic cuDNN kernels: re-training the seven Kuro Siwo event-only models changed flood IoU by 0.024 per
seed on average (at most 0.052). The SSL4EO-S12 MoCo ResNet-50 weights download through `torchgeo` and TerraMind through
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
from `gpu_duty.txt` (default 0.65; write 1.0 for full speed).

| Experiment | Training | Analysis |
|---|---|---|
| Kuro Siwo, official split | `queue_ks.sh`; matched pre-event and oracle: `flood_ks.py --inp evprem\|evoracle --init moco --seed S` | `stats_tgrs.py` |
| Kuro Siwo, 43-event cross-validation | `queue_cv.sh` | `summ_cv.py` |
| GEOID-Flood | `queue_geoid.sh` (seeds 0-2) and `queue_geoid_s34.sh` (seeds 3-4) (`flood_geoid.py`) | `summ_geoid.py`, `iso_geoid_unseen.py` |
| ImpactMesh-Flood | `flood_im3.py`, `flood_wcin.py` | `eval_sup_means.py` |
| ImpactMesh-Flood, MoCo ResNet-50 (suppression, matched pre-event) | `queue_im_r50sup.sh` (`flood_r50.py --sup [--prem]`; shift: `im_preshift.py`) | `v9_im_r50.py`, `im_r50sup_summary.py` |
| Classical change-detection baseline (no learning, CPU) | -- | `cd_baseline.py`, `cd_summary.py` |
| Location controls, map error, label budget | `queue_tgrs.sh` | `eval_maperr.py`, `summ_tgrs.py` |
| Brightness matching | `match_select.py`, `ks_preshift.py` | `iso_match_ks.py` |
| Events 1111009 and EMSR273 | -- | `anomaly_diag.py A\|B` |
| Reliability with a 0.01 tolerance | -- | `tol_check.py` |
| TerraMind-base on Kuro Siwo | `flood_tm.py --inp ev\|evpre --seed S`; matched pre-event (pre-registered): `queue_tm_evprem.sh` (`flood_tm.py --inp evprem`) | `summ_tm.py`, `summ_tm_evprem.py`, `check_tm_evprem_seeds.py` |

Figures are written to `paper/figures_jstars/`:

| Figure | Script |
|---|---|
| Designs diagram | `fig25_placements2_jstars.py` |
| Location control and the two difficult events | `fig7_examples.py` |
| 43-event cross-validation | `fig28_cv_jstars.py` |
| Five designs on five chips | `queue_viz.sh` (saves seed-0 checkpoints), `viz_predict.py`, `fig6_qual.py` |
| Map error | `fig27_maperr_jstars.py` |
| GEOID-Flood IoU and per-event changes | `fig29_geoid_jstars.py`, `fig30_geoid_events_jstars.py` |

## Reproducing the statistics without data

The shipped metrics are enough to recompute the statistics. Copy them into the working directory (they are git-ignored
there) and run the summary scripts:

```bash
cp -r results/* splits/* .
python stats_tgrs.py    # Kuro Siwo official split: paired contrasts and event-level intervals
python summ_geoid.py    # GEOID-Flood
python summ_tgrs.py     # location controls, map error, label budget
python summ_tm.py       # TerraMind
python summ_tm_evprem.py # TerraMind with the matched pre-event image (pre-registered)
python tol_check.py     # events improved / worsened beyond a tolerance
```

`summ_cv.py` (which also measures brightness offsets from the images), `eval_sup_means.py` and the chip shares printed by
`check_tm_evprem_seeds.py` need the prepared datasets.

The hypotheses for each round of experiments were written down before the runs (`docs/preregistration.md`).
Comparisons beyond the planned primary ones are reported with uncorrected p-values.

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
