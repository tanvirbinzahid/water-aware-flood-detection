#!/bin/bash
# ImpactMesh MoCo ResNet-50 missing arms (pre-registered 2026-12-05 03:10): event-only+sup, pre-event+sup, matched+sup, seeds 0-6.
cd "$(dirname "$0")" || exit 1
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-0} OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONPATH=
log(){ echo "$(date '+%F %T') $*"; }
mkdir -p logs_r50sup
for s in 0 1 2 3 4 5 6; do
  for arm in "--inp S2 --sup" "--inp S21 --sup" "--inp S21 --prem --sup"; do
    tag=$(echo "$arm" | tr -d ' -')_s$s
    log START $tag
    .venv/Scripts/python.exe -u flood_r50.py --init moco $arm --seed $s --out results_r50sup > logs_r50sup/$tag.log 2>&1
    log END $tag rc=$?
  done
done
log IM_R50SUP_DONE
