#!/usr/bin/env bash
# Download the output of a finished AquaVision-X Kaggle run and check it against the results template.
#
# usage: handover/kaggle/fetch.sh <owner/kernel-slug> [dest]
#   dest defaults to runs/external/<owner>__<kernel-slug>/ (git-ignored)
#
# Steps: `kaggle kernels output` -> verify the tarball SHA256 -> list it -> check the files required by
# handover/results_template/README.md -> extract into <dest>/extracted/ -> print the run manifest summary.
# Exit code 0 = all required files present; 1 = something is missing (the summary says what).
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh"

[ $# -ge 1 ] && [ $# -le 2 ] || { sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
REF="$1"
is_ref "$REF" || die "expected <owner/kernel-slug>, got '$REF'"
DEST="${2:-$AVX_REPO/runs/external/${REF//\//__}}"
need_cmd tar "needed to inspect the results tarball"
need_cmd sha256sum "needed to verify the tarball"
check_kaggle_ready

mkdir -p "$DEST"
kaggle kernels output "$REF" -p "$DEST"

shopt -s nullglob
TARS=("$DEST"/avx_results_*.tar.gz)
[ ${#TARS[@]} -eq 1 ] || die "expected exactly one avx_results_*.tar.gz in $DEST, found ${#TARS[@]}"
TAR="${TARS[0]}"
TARNAME="$(basename "$TAR")"
PKG="${TARNAME%.tar.gz}"
[ -f "$TAR.sha256" ] || die "$TARNAME.sha256 missing"
( cd "$DEST" && sha256sum -c "$TARNAME.sha256" ) || die "SHA256 check failed for $TARNAME"

LIST="$DEST/$PKG.contents.txt"
tar -tzf "$TAR" | sed 's#/$##' > "$LIST"
RUN_NAME="${PKG#avx_results_}"
RUN="$PKG/runs/train/$RUN_NAME"

MANIFEST="$PKG/avx_kaggle/kaggle_run_manifest.json"
grep -qx "$MANIFEST" "$LIST" || die "$MANIFEST missing from the tarball"
STATUS="$(tar -xzOf "$TAR" "$MANIFEST" | python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])')"

# Required by handover/results_template/README.md; the last group only for completed runs.
REQUIRED=(
  "$MANIFEST"
  "$PKG/avx_kaggle/prepare_manifest.json"
  "$PKG/avx_kaggle/split_manifest.json"
  "$PKG/avx_kaggle/pip_freeze.txt"
  "$RUN/avx_manifest.json"
  "$RUN/args.yaml"
  "$RUN/results.csv"
  "$RUN/avx_remap_report.json"
  "$RUN/weights/last.pt"
)
if [ "$STATUS" = "complete" ]; then
  REQUIRED+=("$RUN/weights/best.pt" "$RUN/avx_val_last.json" "$RUN/avx_val_best.json"
             "$RUN/avx_val_last/predictions.json" "$RUN/avx_val_best/predictions.json")
fi
MISSING=0
for f in "${REQUIRED[@]}"; do
  if ! grep -qx "$f" "$LIST"; then echo "MISSING: $f"; MISSING=1; fi
done
grep -Eq "^$PKG/avx_kaggle/sessions/session_[0-9]+/train\.log$" "$LIST" || { echo "MISSING: a sessions/session_<k>/train.log"; MISSING=1; }

mkdir -p "$DEST/extracted"
tar -xzf "$TAR" -C "$DEST/extracted" --no-same-owner

python3 - "$DEST/extracted/$MANIFEST" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
keys = ["run_name", "version", "experiment", "seed", "status", "epochs_completed", "epochs_target",
        "sessions_total", "resumes", "train_wall_hours_total", "kaggle_accounts", "gpu_types", "remap", "deviations"]
for k in keys:
    print(f"{k:24s} {m.get(k)}")
d = m.get("data", {})
print(f"{'split_verified':24s} {d.get('split_verified')}")
print(f"{'exif_corrected_count':24s} {d.get('exif_corrected_count')}")
print(f"{'commit':24s} {m.get('repo', {}).get('commit')}")
print(f"{'test_eval':24s} {m.get('test_eval')}")
PY
echo "extracted to $DEST/extracted/$PKG"
if [ "$STATUS" = "incomplete_resume_needed" ]; then
  echo "NEXT: resume with handover/kaggle/run.sh ... --resume $REF --session <k+1> (see README_TRAINING.md K5)"
fi
[ "$MISSING" -eq 0 ] || { echo "RESULT: required files missing (see above)"; exit 1; }
echo "RESULT: all required files present (status: $STATUS)"

# Links: depends on _lib.sh, handover/results_template/README.md (required files), README_TRAINING.md (K4);
#        used by Tracking/Testing to collect results; index: handover/README.md
