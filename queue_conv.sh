#!/bin/bash
# Kuro Siwo with all labels (docs/preregistration.md, 2026-12-20): does the comparison of the designs change for models trained longer?
# All 48,617 training chips (--n 0), batch 16, 45,600 steps (about 15 epochs; the published model used 20), validation
# every 3,000 steps on the fixed 800 validation chips, seeds 0-2. Designs: event-only (also scores WorldCover
# suppression), WorldCover conditioning, raw pre-event stacking, matched pre-event stacking -> 12 runs, ~4.7 h each at
# the 0.65 GPU duty cycle (gpu_duty.txt). One job at a time, BELOW_NORMAL priority (run_low.py), 2 CPU threads.
# Resumable: flood_ks.py skips runs whose result JSON exists. Summary: summ_conv.py.
cd "$(dirname "$0")" || exit 1
unset PYTHONPATH
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-0} OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 TORCH_HOME="./.torch_cache"
PY=".venv/Scripts/python.exe -u -W ignore"
log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }
mkdir -p results_ks_conv
for s in 0 1 2; do
  for inp in ev evwc evpre evprem; do
    $PY flood_ks.py --inp $inp --init moco --seed $s --n 0 --batch 16 --steps 45600 --eval_every 3000 --nval 800 \
      --out results_ks_conv > conv_${inp}_s$s.log.tmp 2>&1
    rc=$?; if grep -q "^exists " conv_${inp}_s$s.log.tmp; then rm -f conv_${inp}_s$s.log.tmp; continue; fi
    mv -f conv_${inp}_s$s.log.tmp conv_${inp}_s$s.log
    log "$inp s$s rc=$rc $(tail -1 conv_${inp}_s$s.log | cut -c1-220)"
    if [ $rc -ne 0 ]; then log "stopping: run failed (check memory/GPU), rerun queue_conv.sh to resume"; exit 1; fi
  done
done
n=$(ls results_ks_conv/ks_moco_*_nall_s*.json 2>/dev/null | wc -l)
if [ "$n" -eq 12 ]; then log "G9 queue done"; else log "queue pass ended with $n/12 results (not done)"; fi
