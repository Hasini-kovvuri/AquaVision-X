# Results template: what the external trainer returns

Status (2026-12-17): written and checked for consistency with the code (`training/train.py`, `training/trainer.py`, `training/metrics_io.py`, `scripts/evaluate.py`, `handover/kaggle/avx_train.ipynb`). No real run has produced these files yet. Schema owner: development. Tracking and Testing consume it (Loop B and version close, both deferred under [DEC-004](../../docs/tracking/decisions.md#dec-004)).

Nothing in a returned file is a project result until Testing has checked it and Tracking has recorded it.

## 1. Per run (one config × one seed): the results tarball

**Kaggle path:** every notebook session writes `/kaggle/working/avx_results_<name>_s<seed>.tar.gz` and a `.sha256` file next to it. `handover/kaggle/fetch.sh` downloads them, verifies them and checks the file list below. The tarball of the **last** session holds the whole run: each session carries the previous sessions' records forward.

**Generic Linux path:** return the same files with the same layout: the run directory `runs/train/<name>_s<seed>/`, plus the console log and `pip_freeze.txt`.

```
avx_results_<name>_s<seed>/
├── runs/train/<name>_s<seed>/          # the Ultralytics run directory (unchanged)
├── avx_kaggle/                         # Kaggle path only (notebook records)
│   ├── kaggle_run_manifest.json        # cumulative over sessions; schema: kaggle_run_manifest.schema.json
│   ├── prepare_manifest.json           # copy of data/processed/ruod/prepare_manifest.json
│   ├── split_manifest.json             # copy of configs/splits/split_manifest.json
│   ├── pip_freeze.txt                  # environment of the latest session
│   └── sessions/session_<k>/           # one folder per session: train.log, setup.log, env.log,
│                                       #   prepare_ruod.log, data.log, pip_freeze.txt, session.json,
│                                       #   avx_manifest.json or avx_manifest_resume.json copy
└── runs/test_eval_ledger.json, runs/eval/   # ONLY if a version-close test evaluation was requested
```

### 1.1 Files in the run directory

| File | Written by | Required | Purpose |
|---|---|---|---|
| `avx_manifest.json` | `training/train.py` | always | config, seed, git, environment, deviations (fields in §1.2) |
| `avx_manifest_resume.json` | `training/train.py` | when resumed | same fields for a resumed session. It is **overwritten** by each resume, so the notebook keeps a copy per session in `avx_kaggle/sessions/session_<k>/` |
| `args.yaml`, `results.csv` | Ultralytics | always | full arguments (`epochs` = target); one row per finished epoch (row count = epochs completed) |
| `weights/last.pt` | Ultralytics | always | **the compared checkpoint** (frozen protocol); also the resume point |
| `weights/best.pt` | Ultralytics | complete runs | reported, never used for the comparison |
| `avx_val_last.json`, `avx_val_best.json` | `training/train.py` → `training/metrics_io.py` | complete runs | validation metrics, schema [run_result.schema.json](run_result.schema.json) |
| `avx_val_last/predictions.json`, `avx_val_best/predictions.json` | Ultralytics (`save_json`) | complete runs | validation predictions (COCO format), used for AP_S/M/L |
| `avx_remap_report.json` | `training/trainer.py` → `models/weight_remap.py` | always (written in session 1) | COCO → nc = 10 initialisation under [DEC-005](../../docs/tracking/decisions.md#dec-005): `source_tensors`, `loaded_tensors` (= `transferred_tensors`), `skipped_tensors`, `skipped_nc_dependent` (key list), `source_nc`, `target_nc`, `index_map`, `avx_layers_left_at_init`. Testing measured 898 / 847 / 51 for this mapping ([TR-002](../../docs/test_reports/TR-002.md)); copy the real values, do not assume them |
| `avx_lambda_log.csv` | `training/trainer.py` | V1, V2, V4 (AVX layers) | per epoch: `epoch`, `L<i>_<Type>_lam` |
| `cabw_log.csv`, `weights/cabw_state.pt` | `training/trainer.py` | CABW runs (β > 0: V3, V4) | per epoch `m_<class>`, `w_<class>`; the side-car is needed to resume (a CABW resume without it is refused) |

### 1.2 `avx_manifest.json` fields (from `training/train.py`)

`run_name`, `version`, `experiment`, `config_file`, `model_yaml`, `model_yaml_sha256`, `data_yaml`, `seed`, `pretrained_weights`, `pretrained_sha256`, `pretrained_layout`, `cabw` (`beta`, `ema`, `warmup_epochs`), `ultralytics_overrides` (everything passed to the trainer), `deviations_from_common_recipe` (every CLI override such as `--batch`; must be `{}` for a protocol run), `resumed_from`, `git` (`commit`, `branch`, `dirty`, `submodule_yolov13_commit`), `env` (see `training/env_info.py`: python, torch, CUDA, cuDNN, GPUs with compute capability and memory, NVIDIA driver, package versions, `ultralytics_default_yaml_sha256`, `flash_attn_disabled`, `flash_attn_installed`).

### 1.3 `kaggle_run_manifest.json` (Kaggle path)

Schema: [kaggle_run_manifest.schema.json](kaggle_run_manifest.schema.json). It holds the fields Tracking needs and `train.py` does not record:
- `status` (`complete` / `incomplete_resume_needed` / `failed`), `epochs_target`, `epochs_completed`;
- sessions: `sessions_total`, `resumes`, `sessions_history[]` (account, kernel, GPU, start and end, session and training wall hours, exit code, timed out), `train_wall_hours_total`;
- `kaggle_accounts`, `gpu_types` (must be a single type), `machine` (all visible GPUs, CPU count, RAM);
- `repo.commit` and the submodule commit (the same for every session of the run);
- `data`: source (private Kaggle dataset or GitHub fallback), annotation SHA256 (checked against `split_manifest.json`), the per-split check, and `exif_corrected_count` / `exif_corrected_files` (from `prepare_manifest.json` → `exif_orientation.corrected`, [DEC-006](../../docs/tracking/decisions.md#dec-006));
- `remap`: `source_tensors`, `loaded_tensors`, `skipped_tensors`, `source_nc`, `target_nc` (copied from `avx_remap_report.json`);
- `test_eval` (requested, ran) and `deviations`.

## 2. Summary tables (fill in one row per run and checkpoint)

Tracking or the trainer fills these from the returned files. Leave a cell **empty** if a value was not measured. Never write 0 for a missing value.

- [runs_summary.csv](runs_summary.csv): one row per (run, checkpoint, split). Sources:

  | Columns | Source |
  |---|---|
  | `map50_95` … `recall`, `f1_mean` | `avx_val_<ckpt>.json` → `metrics` (`f1_mean` = `f1_mean_over_classes`) |
  | `coco_AP_small/medium/large` | `avx_val_<ckpt>.json` → `coco` (empty if `coco.error`) |
  | `params`, `gflops_640` | `avx_val_<ckpt>.json` → `model_info` |
  | `epochs_target`, `epochs_completed`, `status`, `train_wall_hours` (= `train_wall_hours_total`), `sessions`, `resumes`, `kaggle_account` (`;`-separated), `kernel_refs` (`;`-separated), `remap_*`, `exif_corrected_images`, `split_verified` | `kaggle_run_manifest.json` (generic path: from `results.csv`, `args.yaml`, `avx_remap_report.json`, `prepare_manifest.json` and your own timing) |
  | `platform` | `kaggle` or a short machine description |
  | `gpu_name`, `gpu_count_visible`, `gpu_count_used` (always 1), `torch`, `cuda`, `flash_attn_disabled` | `avx_manifest.json` → `env`, and `machine.gpus_visible` |
  | `git_commit`, `git_dirty`, `submodule_commit` | `avx_manifest.json` → `git` |
  | `deviations` | `avx_manifest.json` → `deviations_from_common_recipe` plus `kaggle_run_manifest.json` → `deviations` |

- [per_class.csv](per_class.csv): one row per (run, checkpoint, split, class), from `avx_val_<ckpt>.json` → `per_class`.
- [diagnostics.csv](diagnostics.csv): optional, from `avx_lambda_log.csv` and `cabw_log.csv` (the last epoch is enough).

## 3. Test-set rule (CLAUDE.md §5, rule 5)

- The official RUOD test split is evaluated **once per version and seed**, and **only** when Tracking asks for the version close.
- Generic path: `python scripts/evaluate.py --weights .../last.pt --version V1 --seed 0 --split test --confirm-test-close`.
- Kaggle path: `handover/kaggle/run.sh ... --test-eval V1 --resume <last session's kernel> --session <k+1>` (the notebook sets `RUN_TEST_EVAL = True`, skips training because all epochs are done, and runs the same command).
- The script records every test evaluation in `runs/test_eval_ledger.json` and refuses a second one. On Kaggle the ledger is carried between sessions inside the tarball. Return it.
- Never choose checkpoints, hyperparameters or anything else by looking at test results.

## 4. Before sending

1. Every run has `avx_manifest.json` with `git.dirty: false` and `env.flash_attn_disabled: true`, and `deviations_from_common_recipe` is `{}` (or the deviation is listed in `notes`).
2. Every run reached the configured number of epochs (`epochs_completed == epochs_target`, `status: complete`). If not, mark it in `notes`.
3. All runs of all versions used the same commit (or an unchanged `configs/train/common.yaml`), the same pinned environment (torch 2.2.2+cu121), and the same GPU type (`gpu_types` has one entry, and it is the same for every run).
4. `remap.skipped_tensors` and `exif_corrected_count` are the same for every run (they depend only on the code and the data).
5. `fetch.sh` printed `RESULT: all required files present` for the last session of every run.

## Links
- Depends on: [README_TRAINING.md](../../README_TRAINING.md), [handover/README.md](../README.md), [handover/kaggle/avx_train.ipynb](../kaggle/avx_train.ipynb), [training/train.py](../../training/train.py), [training/metrics_io.py](../../training/metrics_io.py), [training/trainer.py](../../training/trainer.py), [scripts/evaluate.py](../../scripts/evaluate.py), [frozen protocol](../../docs/tracking/targets_vs_results.md#frozen-protocol), [performance_targets.md](../../docs/research/performance_targets.md), [DEC-005](../../docs/tracking/decisions.md#dec-005), [DEC-006](../../docs/tracking/decisions.md#dec-006), [TR-002](../../docs/test_reports/TR-002.md)
- Used by: [handover/kaggle/fetch.sh](../kaggle/fetch.sh) (required-file check), Testing (L4 comparison, deferred), Tracking (EXP registry, Loop B, version close), Research (RCA)
