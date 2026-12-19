#!/bin/bash
# TerraMind-base + matched pre-event image (evprem) on Kuro Siwo (official split, 212 labels), seeds 0-6.
# Pre-registered (docs/preregistration.md, 2026-12-19). Same protocol as the TerraMind ev/evpre runs; 4 CPU threads.
# Launch through run_low.py (below-normal priority); GPU busy fraction comes from gpu_duty.txt. Resumable.
cd "$(dirname "$0")" || exit 1
unset PYTHONPATH
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-0} OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 TORCH_THREADS=4
PY=".venv/Scripts/python.exe -u -W ignore"
log() { echo "[$(date +%H:%M:%S)] $*"; }
for s in 0 1 2 3 4 5 6; do
  $PY flood_tm.py --inp evprem --seed $s > tm_evprem_s$s.log 2>&1
  log "evprem s$s rc=$? $(tail -1 tm_evprem_s$s.log | cut -c1-230)"
done
log "TM_EVPREM_DONE"
