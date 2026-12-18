#!/usr/bin/env bash
# Full TR-003 gate (Testing agent): L1+L2 pytest -> all L3 smoke configs -> resume smoke -> check_l3.py -> ONNX.
# Run from Git Bash: bash scripts/wsl.sh bash tests/l3/run_gate.sh   (FIX-006 wrapper)
# Each step's REAL exit code (PIPESTATUS / $?) is appended to runs/tests/l3/gate_exit_codes.tsv. Logs under runs/.
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO" || exit 2
export GLIBC_TUNABLES=glibc.rtld.execstack=2
PY="$REPO/.venv-linux/bin/python"
OUT="$REPO/runs/tests/l3"
mkdir -p "$OUT"
G="$OUT/gate_exit_codes.tsv"
echo -e "step\texit\tcommit\tutc" >> "$G"
C="$(git rev-parse HEAD)"

set -o pipefail
"$PY" -m pytest tests/ -m "l1 or l2" -p no:cacheprovider -rA --junitxml=runs/tests/pytest_tr003_gate.xml 2>&1 | tee runs/tests/pytest_tr003_gate.log
rc=${PIPESTATUS[0]}
set +o pipefail
echo -e "pytest_l1_l2\t$rc\t$C\t$(date -Is)" | tee -a "$G"

bash tests/l3/run_l3.sh
echo -e "run_l3_all\tdone\t$C\t$(date -Is)" | tee -a "$G"

"$PY" tests/l3/resume_smoke.py --config configs/train/v3_cabw.yaml > "$OUT/resume_smoke.stdout" 2>&1
rc=$?
echo -e "resume_smoke_v3_cabw\t$rc\t$C\t$(date -Is)" | tee -a "$G"

"$PY" tests/l3/check_l3.py --expect-commit "$C" > "$OUT/check_l3.stdout" 2>&1
rc=$?
echo -e "check_l3\t$rc\t$C\t$(date -Is)" | tee -a "$G"

# ONNX (L2 export check, FIX-008 rules) on the YAML graphs and on the checkpoints just produced by L3.
bash tests/l3/run_onnx_all.sh
echo -e "onnx_all\tdone\t$C\t$(date -Is)" | tee -a "$G"
