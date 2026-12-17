#!/usr/bin/env bash
# Show the status of a pushed AquaVision-X Kaggle run.
#
# usage: handover/kaggle/status.sh <owner/kernel-slug>
# e.g.   handover/kaggle/status.sh alice/avx-v0-baseline-s0-k1
#
# Kaggle reports the notebook status (queued / running / complete / error / cancelled). "complete" only
# means the notebook finished: the training status (complete / incomplete_resume_needed / failed) is in
# avx_kaggle/kaggle_run_manifest.json inside the output, which fetch.sh prints.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh"

[ $# -eq 1 ] || { sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
is_ref "$1" || die "expected <owner/kernel-slug>, got '$1'"
check_kaggle_ready
kaggle kernels status "$1"

# Links: depends on _lib.sh, README_TRAINING.md (K3); index: handover/README.md
