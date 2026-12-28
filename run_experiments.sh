#!/bin/bash
# Runs the training and evaluation jobs of one experiment, one after the other. Finished runs are skipped, so it can be started again
# after an interruption. Start it from the repository root:
#
#   bash run_experiments.sh NAME          run the experiment
#   DRY=1 bash run_experiments.sh NAME    only print the commands
#
# NAME: kuro_siwo | cross_validation | geoid_flood | impactmesh | controls | label_budget | all_labels | terramind | retraining |
#       brightness | figure4
# All hyperparameters that are not given here are the defaults of the training scripts. PYTHON sets the interpreter (default: python).
cd "$(dirname "$0")" || exit 1
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} MKL_NUM_THREADS=${MKL_NUM_THREADS:-2}
run() { echo "+ $*"; [ -n "$DRY" ] || ${PYTHON:-python} -u "$@" || { echo "failed: $*"; exit 1; }; }
ks() { run training/flood_ks.py --init moco "$@"; }
geoid() { run training/flood_geoid.py --init moco "$@"; }
r50() { run training/flood_r50.py "$@"; }

case "$1" in
kuro_siwo)          # official split, 212 labels, seven seeds
  for s in 0 1 2 3 4 5 6; do for i in ev evwc evpre evrand evprewc; do ks --inp $i --seed $s; done; done
  for s in 0 1 2 3 4 5 6; do
    ks --inp evprem --seed $s --save_ckpt --out results_ks_g8
    ks --inp evoracle --seed $s --save_ckpt --out results_ks_g8
    ks --inp ev --seed $s --extra_sup --save_ckpt --out results_ks_g8      # second set of event-only models (retraining control, map errors)
  done ;;
cross_validation)   # five folds by event over all 43 events, three seeds
  for s in 0 1 2; do for f in 0 1 2 3 4; do for i in ev evwc evpre evprem; do ks --inp $i --seed $s --fold $f --out results_ks_cv; done; done; done ;;
geoid_flood)        # test split and held-out floods, five seeds
  for s in 0 1 2 3 4; do
    geoid --inp ev --seed $s --extra_sup --out results_geoid
    for i in evwc evpre evprem evrand; do geoid --inp $i --seed $s --out results_geoid; done
  done ;;
impactmesh)         # U-Net from scratch, then the ResNet-50 U-Net
  for s in 0 1 2 3 4 5 6 7 8 9; do for i in S2 S21; do run training/flood_im3.py --inp $i --seed $s; done; done
  for s in 0 1 2 3 4 5 6; do for m in wc rand "wc --pre"; do run training/flood_wcin.py --mode $m --seed $s --out results_im3b; done; done
  for s in 0 1 2 3 4 5 6; do
    for i in S2 S21; do r50 --init moco --inp $i --seed $s; r50 --init rand --inp $i --seed $s; done
    for w in wc rand; do r50 --init moco --wc $w --inp S2 --seed $s; done
    r50 --init moco --inp S2 --sup --seed $s --out results_r50sup
    r50 --init moco --inp S21 --sup --seed $s --out results_r50sup
    r50 --init moco --inp S21 --prem --sup --seed $s --out results_r50sup
  done ;;
controls)           # map errors (needs the second event-only models of kuro_siwo), misplaced maps, pre-event water mask, oracle, difference image
  run analysis/eval_maperr.py
  for i in evwcshift evrandm evpm evpremor; do for s in 0 1 2 3 4; do ks --inp $i --seed $s --out results_ks_tgrs; done; done
  for s in 0 1 2 3 4 5 6; do ks --inp evdiff --seed $s --out results_ks_tgrs; done ;;
label_budget)       # 212, 1,000 and all 48,617 labels
  for s in 0 1 2; do for i in ev evwc evpre; do ks --inp $i --seed $s --n 1000 --steps 4000 --eval_every 500 --out results_ks_n1000; done; done
  for n in 212 1000; do for i in ev evwc; do for s in 0 1 2 3 4; do
    ks --inp $i --n $n --steps 4000 --batch 16 --eval_every 500 --seed $s --out results_ks_budget; done; done; done
  for s in 0 1 2 3 4; do for i in ev evwc; do ks --inp $i --seed $s --n 0 --batch 16 --steps 4000 --eval_every 500 --out results_ks_full; done; done
  for s in 0 1 2; do ks --inp evpre2 --seed $s --n 0 --batch 16 --steps 4000 --eval_every 500 --out results_ks_full; done ;;
all_labels)         # all labels, about 15 epochs, three seeds (about five hours per run on an RTX 3050)
  for s in 0 1 2; do for i in ev evwc evpre evprem; do
    ks --inp $i --seed $s --n 0 --batch 16 --steps 45600 --eval_every 3000 --nval 800 --out results_ks_conv; done; done ;;
terramind)          # TerraMind-base on Kuro Siwo, seven seeds
  for s in 0 1 2 3 4 5 6; do for i in ev evpre evprem; do run training/flood_tm.py --inp $i --seed $s; done; done ;;
retraining)         # event-only models a second time on GEOID-Flood (Kuro Siwo: part of kuro_siwo)
  for s in 0 1 2 3 4; do geoid --inp ev --seed $s --out results_v10/geoid_rt; done ;;
brightness)         # constant offset on the pre-event image; needs figure4 (seed 0) and the saved models of kuro_siwo and impactmesh
  run analysis/brightness_v10.py --set im
  for s in 1 2 3 4 5 6; do ks --inp evpre --seed $s --save_ckpt --out results_v10/ks_raw; done
  run analysis/brightness_v10.py --set ks ;;
figure4)            # seed-0 models with saved weights for the predictions on five chips
  for i in evwc evpre; do ks --inp $i --seed 0 --save_ckpt --out results_ks_viz; done
  run figures/viz_predict.py
  run figures/fig4_predictions.py ;;
*) sed -n '2,11p' "$0"; exit 1 ;;
esac
echo "done: $1"
