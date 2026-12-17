#!/usr/bin/env bash
# ONNX export check for every version (Testing agent, TR-003; same settings as TR-001):
# scripts/export_onnx.py, opset 17, static 1x3x640x640, onnxslim, CPU FP32, ORT parity.
#   (a) YAML graphs, random init; AVX versions with --nontrivial (lam = 0.1, random selection convs);
#   (b) the L3 smoke checkpoints runs/smoke/<cfg>_s0/weights/last.pt (COCO-remapped + 1 smoke epoch).
# Run from Git Bash:  bash scripts/wsl.sh bash tests/l3/run_onnx_all.sh
# Real exit codes -> runs/onnx_tr003/exit_codes.tsv (0 PASS, 1 FAIL, 2 REVIEW).
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO" || exit 2
export GLIBC_TUNABLES=glibc.rtld.execstack=2
PY="$REPO/.venv-linux/bin/python"
OUT="runs/onnx_tr003"
mkdir -p "$OUT"
T="$OUT/exit_codes.tsv"
C="$(git rev-parse HEAD)"
run() {  # tag, args...
    local tag="$1"; shift
    "$PY" scripts/export_onnx.py "$@" > "$OUT/$tag.log" 2>&1
    local rc=$?
    printf '%s\t%s\t%s\t%s\n' "$tag" "$rc" "$C" "$(date -Is)" | tee -a "$T"
}
BASE="$OUT/v0.onnx.report.json"
run v0 --model configs/baseline_yolov13n.yaml --out "$OUT/v0.onnx" --is-baseline
for pair in v1:aquavision_v1_lacfm_dc v1u:aquavision_v1u_lacfm_dc_uncond v2:aquavision_v2_dcep \
            v2u:aquavision_v2u_dcep_uncond v2c:aquavision_v2c_v0base_dcep v2cu:aquavision_v2cu_v0base_dcep_uncond \
            v4:aquavision_v4_final; do
    run "${pair%%:*}" --model "configs/${pair#*:}.yaml" --out "$OUT/${pair%%:*}.onnx" --nontrivial --baseline-ops "$BASE"
done
for cfg in v0_baseline v1_lacfm_dc v1u_lacfm_dc_uncond v2_dcep v2u_dcep_uncond v2c_v0base_dcep \
           v2cu_v0base_dcep_uncond v3_cabw v4_final v4_loo_minus_dcep v4_loo_minus_lacfm; do
    ck="runs/smoke/${cfg}_s0/weights/last.pt"
    if [ -f "$ck" ]; then
        run "ckpt_$cfg" --model "$ck" --out "$OUT/ckpt_$cfg.onnx" --baseline-ops "$BASE"
    else
        printf '%s\t%s\t%s\t%s\n' "ckpt_$cfg" "missing" "$C" "$(date -Is)" | tee -a "$T"
    fi
done
