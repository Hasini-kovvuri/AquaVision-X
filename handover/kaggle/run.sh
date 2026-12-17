#!/usr/bin/env bash
# Push ONE AquaVision-X training session (one config, one seed) to Kaggle as a committed notebook run.
#
# usage:
#   handover/kaggle/run.sh <config> <seed> --account <kaggle-user> --dataset <owner/ruod-dataset-slug> \
#       [--resume <owner/previous-kernel-slug> --session <N>] [--commit <40-hex>] \
#       [--test-eval <VERSION>] [--machine-shape <shape>] [--dry-run]
#
# examples:
#   handover/kaggle/run.sh configs/train/v0_baseline.yaml 0 --account alice --dataset alice/ruod-private
#   handover/kaggle/run.sh configs/train/v0_baseline.yaml 0 --account alice --dataset alice/ruod-private \
#       --resume alice/avx-v0-baseline-s0-k1 --session 2
#
# What it does: renders handover/kaggle/avx_train.ipynb with the parameters filled in and a
# kernel-metadata.json (private, GPU on, internet on, the RUOD dataset attached, and for --resume the
# previous session's notebook output attached) into runs/external/kaggle_push/<slug>/, then runs
# `kaggle kernels push`, which starts a committed ("Save & Run All") version. Nothing is stored in the repo.
# --commit defaults to the local HEAD, which must be clean and already pushed (Kaggle clones the public repo).
# --test-eval sets RUN_TEST_EVAL=True: ONLY when Tracking has requested the version close.
# --machine-shape adds "machine_shape" to the metadata (newer kaggle CLI versions; UNVERIFIED, omit by default).
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh"

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
[ $# -ge 2 ] || usage
CONFIG="$1"; SEED="$2"; shift 2
ACCOUNT=""; DATASET=""; RESUME=""; SESSION=""; COMMIT=""; TEST_EVAL=""; SHAPE=""; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --account) ACCOUNT="${2:?}"; shift 2 ;;
    --dataset) DATASET="${2:?}"; shift 2 ;;
    --resume) RESUME="${2:?}"; shift 2 ;;
    --session) SESSION="${2:?}"; shift 2 ;;
    --commit) COMMIT="${2:?}"; shift 2 ;;
    --test-eval) TEST_EVAL="${2:?}"; shift 2 ;;
    --machine-shape) SHAPE="${2:?}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) usage ;;
    *) die "unknown argument $1" ;;
  esac
done

# ---- argument checks ---------------------------------------------------------------------------
[[ "$CONFIG" =~ ^configs/train/[a-z0-9_]+\.yaml$ ]] || die "config must look like configs/train/<name>.yaml"
[ -f "$AVX_REPO/$CONFIG" ] || die "$CONFIG not found in $AVX_REPO"
[[ "$SEED" =~ ^[012]$ ]] || die "seed must be 0, 1 or 2"
[ -n "$ACCOUNT" ] || die "--account <kaggle-username> is required (the notebook owner)"
is_ref "$DATASET" || die "--dataset <owner/slug> of the private RUOD dataset is required"
if [ -n "$RESUME" ]; then
  is_ref "$RESUME" || die "--resume needs <owner/kernel-slug>"
  SESSION="${SESSION:-2}"
else
  SESSION="${SESSION:-1}"
fi
[[ "$SESSION" =~ ^[0-9]+$ ]] && [ "$SESSION" -ge 1 ] || die "--session must be a positive integer"
if [ "$SESSION" -gt 1 ] && [ -z "$RESUME" ]; then die "--session $SESSION needs --resume <previous kernel>"; fi
if [ "$SESSION" -eq 1 ] && [ -n "$RESUME" ]; then die "--resume needs --session >= 2"; fi
if [ -n "$TEST_EVAL" ] && [ -z "$RESUME" ]; then die "--test-eval only on a completed run: pass --resume <last session> --session <k+1>"; fi
grep -Eq 'GATE: ' "$AVX_REPO/$CONFIG" && echo "WARNING: $CONFIG is GATED (see its header). Run it only after Tracking opens the gate." >&2

# ---- commit: clean, pushed --------------------------------------------------------------------
if [ -z "$COMMIT" ]; then
  [ -z "$(git -C "$AVX_REPO" status --porcelain --untracked-files=no)" ] || die "local tree has uncommitted changes; commit and push first, or pass --commit"
  COMMIT="$(git -C "$AVX_REPO" rev-parse HEAD)"
fi
[[ "$COMMIT" =~ ^[0-9a-f]{40}$ ]] || die "--commit must be a full 40-hex commit"
if [ -z "$(git -C "$AVX_REPO" branch -r --contains "$COMMIT" 2>/dev/null)" ]; then
  die "commit $COMMIT is not on any remote branch (git push first; Kaggle clones the public repo)"
fi

# ---- credentials (only checked, never copied; skipped for --dry-run) ------------------------
need_cmd python3 "needed to render JSON"
if [ "$DRY" -eq 0 ]; then
  check_kaggle_ready
  CRED_USER="$(kaggle_cred_user || true)"
  if [ -n "$CRED_USER" ] && [ "$CRED_USER" != "$ACCOUNT" ]; then
    die "credentials belong to '$CRED_USER' but --account is '$ACCOUNT'; the kernel owner must be the authenticated user"
  fi
fi

NAME="$(sed -n 's/^name:[[:space:]]*\([^[:space:]#]*\).*/\1/p' "$AVX_REPO/$CONFIG" | head -n1)"
[ -n "$NAME" ] || die "no 'name:' in $CONFIG"
SLUG="avx-${NAME//_/-}-s${SEED}-k${SESSION}"
OUTDIR="$AVX_REPO/runs/external/kaggle_push/$SLUG"
mkdir -p "$OUTDIR"

# ---- render notebook + metadata --------------------------------------------------------------
python3 - "$AVX_HERE" "$OUTDIR" "$ACCOUNT" "$SLUG" "$CONFIG" "$SEED" "$SESSION" "$RESUME" "$COMMIT" \
  "$DATASET" "$TEST_EVAL" "$SHAPE" <<'PY'
import json, re, sys
from pathlib import Path
here, outdir, account, slug, config, seed, session, resume, commit, dataset, test_eval, shape = sys.argv[1:]
here, outdir = Path(here), Path(outdir)

nb = json.loads((here / "avx_train.ipynb").read_text(encoding="utf-8"))
params = [c for c in nb["cells"] if "parameters" in c.get("metadata", {}).get("tags", [])]
assert len(params) == 1, "template must have exactly one 'parameters' cell"
values = {
    "KAGGLE_ACCOUNT": account, "KERNEL_SLUG": f"{account}/{slug}", "CONFIG": config, "SEED": int(seed),
    "SESSION": int(session), "RESUME_FROM": resume, "COMMIT": commit, "RUOD_SOURCE": "kaggle_dataset",
    "RUOD_DATASET": dataset, "RUN_TEST_EVAL": bool(test_eval), "TEST_EVAL_VERSION": test_eval,
}
src = "".join(params[0]["source"])
for k, v in values.items():
    lit = repr(v) if isinstance(v, (bool, int)) else json.dumps(v)
    src, n = re.subn(rf"^({k}\s*=\s*)(\"[^\"\n]*\"|-?\d+|True|False)", lambda m: m.group(1) + lit, src, flags=re.M)
    assert n == 1, f"parameter {k} not found exactly once in the template"
params[0]["source"] = src.splitlines(keepends=True)
(outdir / "avx_train.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

meta = json.loads((here / "kernel-metadata.template.json").read_text(encoding="utf-8"))
meta["id"], meta["title"] = f"{account}/{slug}", slug
meta["dataset_sources"] = [dataset]
meta["kernel_sources"] = [resume] if resume else []
if shape:
    meta["machine_shape"] = shape
(outdir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
print(f"rendered {outdir}/avx_train.ipynb and kernel-metadata.json")
PY

echo "kernel:   $ACCOUNT/$SLUG"
echo "config:   $CONFIG  seed $SEED  session $SESSION  commit $COMMIT"
echo "dataset:  $DATASET   resume from: ${RESUME:-<none>}   test eval: ${TEST_EVAL:-off}"
if [ "$DRY" -eq 1 ]; then
  echo "dry run: not pushed. Files in $OUTDIR"
  exit 0
fi
kaggle kernels push -p "$OUTDIR"
echo "pushed. Check with: handover/kaggle/status.sh $ACCOUNT/$SLUG"
echo "when complete:      handover/kaggle/fetch.sh $ACCOUNT/$SLUG"

# Links: depends on avx_train.ipynb, kernel-metadata.template.json, _lib.sh, README_TRAINING.md (K2, K5, K6);
#        used by the trainer / team accounts; output checked by fetch.sh; index: handover/README.md
