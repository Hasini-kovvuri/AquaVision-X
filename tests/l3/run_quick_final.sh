#!/usr/bin/env bash
# DEC-019 quick smoke on all 11 training configs (Testing agent, TR-006, final regression, Case A).
# Run via:  bash scripts/wsl.sh bash tests/l3/run_quick_final.sh [cfg ...]
# Seed 0, `training/train.py --smoke --device cpu --data data/processed/ruod_quick/ruod_sample.yaml`
# (24 train + 8 val images, imgsz 320; no test-split images). train.py --smoke always writes to
# runs/smoke/<name>, so the existing runs/smoke (TR-003 full L3 outputs) is MOVED aside first and
# MOVED back afterwards; nothing is deleted. Quick outputs -> runs/smoke_quick_final/<name>_s0/,
# logs + exit codes -> runs/smoke_quick_final/logs/. Smoke metrics are NOT results.
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO" || exit 2
# Overrides for the GPU server: AVX_PY=.venv/bin/python AVX_DEVICE=0 (defaults: laptop venv, CPU)
PY="${AVX_PY:-$REPO/.venv-linux/bin/python}"
DEVICE="${AVX_DEVICE:-cpu}"
DATA="data/processed/ruod_quick/ruod_sample.yaml"
OUT="$REPO/runs/smoke_quick_final"
HOLD="$REPO/runs/smoke_hold_tr006"
[ -e "$OUT" ] && { echo "refusing: $OUT exists"; exit 2; }
[ -e "$HOLD" ] && { echo "refusing: $HOLD exists"; exit 2; }
mkdir -p "$OUT/logs"
if [ -e runs/smoke ]; then mv runs/smoke "$HOLD" || exit 2; fi
if [ "$#" -gt 0 ]; then CFGS=("$@"); else
  CFGS=(); for f in configs/train/v*.yaml; do CFGS+=("$(basename "$f" .yaml)"); done
fi
echo "commit $(git rev-parse HEAD) porcelain_lines $(git status --porcelain | wc -l)" | tee "$OUT/logs/start.txt"
for c in "${CFGS[@]}"; do
  t0=$(date +%s)
  echo "=== $c start $(date -Is) commit $(git rev-parse HEAD)" | tee "$OUT/logs/$c.log"
  set -o pipefail
  "$PY" training/train.py --config "configs/train/$c.yaml" --seed 0 --smoke --device "$DEVICE" --data "$DATA" 2>&1 | tee -a "$OUT/logs/$c.log"
  rc=${PIPESTATUS[0]}
  set +o pipefail
  t1=$(date +%s)
  echo "=== $c exit $rc after $((t1 - t0)) s" | tee -a "$OUT/logs/$c.log"
  printf '%s\t%s\t%s\t%s\n' "$c" "$rc" "$((t1 - t0))" "$(date -Is)" >> "$OUT/logs/exit_codes.tsv"
done
# move quick outputs into OUT, then restore the TR-003 runs/smoke
if [ -d runs/smoke ]; then for d in runs/smoke/*; do mv "$d" "$OUT/"; done; rmdir runs/smoke; fi
if [ -e "$HOLD" ]; then mv "$HOLD" runs/smoke; fi
echo "done; runs/smoke restored: $(ls runs/smoke | wc -l) entries"
