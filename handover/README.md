# AquaVision-X handover package: index

The package for whoever trains AquaVision-X on a GPU. Training runs on **any Linux machine with one NVIDIA GPU**, in practice the campus GPU ([DEC-013](../docs/tracking/decisions.md#dec-013)). **Start with [README_TRAINING.md](../README_TRAINING.md)** (repo root), which is the complete recipe: status, open items, the generic Linux + NVIDIA path, the pre-flight check (`scripts/check_gpu_env.py`) and the training plan. The Kaggle files below are a **fallback draft only**, described in that file's appendix; Kaggle work is paused ([DEC-011](../docs/tracking/decisions.md#dec-011)).

Status (2026-12-18): the gate "model build & test complete" passed at `95fdb01` ([TR-003](../docs/test_reports/TR-003.md)): L1 + L2, full L3 smoke on CPU and ONNX checks. These are software checks, not results. The Kaggle files below are statically checked only and have **never run on Kaggle**. Nothing here is a result.

| Path | What it is |
|---|---|
| [../README_TRAINING.md](../README_TRAINING.md) | The training recipe (generic Linux + NVIDIA), the pre-flight acceptance items and the training-plan table (runs, gating, EXP IDs); Kaggle fallback in the appendix |
| [../scripts/check_gpu_env.py](../scripts/check_gpu_env.py) | Pre-flight check before any training (GPU, CUDA, versions, forbidden packages, RUOD split/data, weights); exit 0 ready / 1 blocked / 2 no GPU; `--json` |
| [kaggle/avx_train.ipynb](kaggle/avx_train.ipynb) | Kaggle notebook: one config × one seed × one session. Clones the public repo at a pinned commit, builds the pinned environment, prepares RUOD from a private Kaggle dataset with the committed split, trains (time-budgeted), resumes, and packages the results tarball |
| [kaggle/run.sh](kaggle/run.sh) | Renders the notebook and `kernel-metadata.json`, then runs `kaggle kernels push` (`<config> <seed> --account <user> --dataset <owner/slug> [--resume <kernel> --session N] [--test-eval V#] [--dry-run]`) |
| [kaggle/status.sh](kaggle/status.sh) | `kaggle kernels status <owner/slug>` |
| [kaggle/fetch.sh](kaggle/fetch.sh) | `kaggle kernels output` → SHA256 check → required-file check against the results template → extract → summary |
| [kaggle/kernel-metadata.template.json](kaggle/kernel-metadata.template.json) | Metadata template (private, GPU on, internet on); `run.sh` fills in the id, title, dataset and resume source |
| [kaggle/_lib.sh](kaggle/_lib.sh) | Shared shell helpers (credential checks; credentials are never stored) |
| [results_template/README.md](results_template/README.md) | What to return, and where each field comes from |
| [results_template/run_result.schema.json](results_template/run_result.schema.json) | Schema of `avx_val_{last,best}.json` (`training/metrics_io.py`) |
| [results_template/kaggle_run_manifest.schema.json](results_template/kaggle_run_manifest.schema.json) | Schema of the notebook's cumulative run manifest |
| [results_template/runs_summary.csv](results_template/runs_summary.csv), [per_class.csv](results_template/per_class.csv), [diagnostics.csv](results_template/diagnostics.csv) | Summary tables to fill in (an empty cell = not measured; never 0) |
| [for_guide/](for_guide/) | PDFs for the academic guide (not part of the training recipe) |

Credentials: the Kaggle CLI reads `~/.kaggle/kaggle.json` or `KAGGLE_USERNAME`/`KAGGLE_KEY`. Nothing in this folder stores or needs a secret, and `.gitignore` excludes `kaggle.json`.

## Links
- Depends on: [README_TRAINING.md](../README_TRAINING.md), [CLAUDE.md §8](../CLAUDE.md), [DEC-004](../docs/tracking/decisions.md#dec-004), [DEC-005](../docs/tracking/decisions.md#dec-005), [DEC-006](../docs/tracking/decisions.md#dec-006), [DEC-011](../docs/tracking/decisions.md#dec-011), [DEC-013](../docs/tracking/decisions.md#dec-013), [DEC-014](../docs/tracking/decisions.md#dec-014), [TR-002](../docs/test_reports/TR-002.md), [TR-003](../docs/test_reports/TR-003.md)
- Used by: the campus GPU trainer (Kaggle team accounts only if the fallback is activated), Testing (package review), Tracking (handover / Phase 1 report)
