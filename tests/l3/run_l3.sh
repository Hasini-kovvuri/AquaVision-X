#!/usr/bin/env bash
# L3 CPU smoke runner (Testing agent, TR-003). Run inside WSL from anywhere:
#   bash tests/l3/run_l3.sh [cfg ...]        # default: every configs/train/*.yaml except common.yaml
# One run per config, seed 0, `training/train.py --smoke --device cpu` on data/processed/ruod_sample
# (train/val images only). Each log -> runs/tests/l3/<cfg>.log; real exit codes (PIPESTATUS) ->
# runs/tests/l3/exit_codes.tsv. Smoke metrics are NOT results (1 epoch, imgsz 320, 160 images).
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO" || exit 2
PY="$REPO/.venv-linux/bin/python"
export GLIBC_TUNABLES=glibc.rtld.execstack=2
OUT="$REPO/runs/tests/l3"
mkdir -p "$OUT"
if [ "$#" -gt 0 ]; then CFGS=("$@"); else
  CFGS=(); for f in configs/train/v*.yaml; do CFGS+=("$(basename "$f" .yaml)"); done
fi
for c in "${CFGS[@]}"; do
  t0=$(date +%s)
  echo "=== $c start $(date -Is) commit $(git rev-parse HEAD)" | tee "$OUT/$c.log"
  set -o pipefail
  "$PY" training/train.py --config "configs/train/$c.yaml" --seed 0 --smoke --device cpu 2>&1 | tee -a "$OUT/$c.log"
  rc=${PIPESTATUS[0]}
  set +o pipefail
  t1=$(date +%s)
  echo "=== $c exit $rc after $((t1 - t0)) s" | tee -a "$OUT/$c.log"
  printf '%s\t%s\t%s\t%s\n' "$c" "$rc" "$((t1 - t0))" "$(date -Is)" >> "$OUT/exit_codes.tsv"
done
