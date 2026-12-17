# Results template: what the external trainer returns

Status: written, not executed. Schema owner: development. Tracking and Testing consume it (Loop B, version close).

## 1. Per run (one version × one seed), return the whole run directory

`runs/train/<config-name>_s<seed>/`, for example `runs/train/v1_lacfm_dc_s0/`, must contain:

| File | Written by | Purpose |
|---|---|---|
| `avx_manifest.json` (+ `avx_manifest_resume.json` if resumed) | training/train.py | config, seed, git commit, environment, deviations |
| `args.yaml`, `results.csv` | Ultralytics | full arguments, per-epoch losses and val metrics |
| `weights/last.pt`, `weights/best.pt` | Ultralytics | **last.pt is the compared checkpoint** (frozen protocol) |
| `avx_val_last.json`, `avx_val_best.json` | training/train.py | val metrics in [run_result.schema.json](run_result.schema.json) |
| `avx_val_last/predictions.json`, `avx_val_best/predictions.json` | Ultralytics | val predictions (COCO format) |
| `avx_remap_report.json` | training/trainer.py | proof that all COCO tensors were transferred |
| `avx_lambda_log.csv` | training/trainer.py | λ of every AVX module per epoch (V1, V2) |
| `cabw_log.csv`, `weights/cabw_state.pt` | training/trainer.py | CABW m_c and w_c per epoch (V3, V4) |
| console log | you | `python training/train.py ... 2>&1 | tee train.log` |
| `pip_freeze.txt` | you | `pip freeze > pip_freeze.txt` once per machine/environment |

Do not edit any of these files.

## 2. Summary tables (fill in one row per run and checkpoint)

- [runs_summary.csv](runs_summary.csv): one row per (run, checkpoint, split). Copy the values from `avx_val_*.json`. Leave a cell **empty** if a value was not measured. Never write 0 for a missing value.
- [per_class.csv](per_class.csv): one row per (run, checkpoint, split, class).
- [diagnostics.csv](diagnostics.csv): optional, from `avx_lambda_log.csv` and `cabw_log.csv` (last epoch is enough).
- `train_wall_hours`: wall-clock time of the run (start to final epoch), plus the GPU model.

## 3. Test-set rule (CLAUDE.md §5, rule 5)

- The official RUOD test split is evaluated **once per version and seed**, and **only** when Tracking asks for the version close.
- Use `python scripts/evaluate.py --weights .../last.pt --version V1 --seed 0 --split test --confirm-test-close`.
- The script records every test evaluation in `runs/test_eval_ledger.json` and refuses a second one. Return this ledger file.
- Never choose checkpoints, hyperparameters or anything else by looking at test results.

## 4. Before sending

1. Every run has `avx_manifest.json`, with `git.dirty: false` (or a recorded reason) and `env.flash_attn_disabled: true`.
2. Every run reached the configured number of epochs (`results.csv` row count). If not, mark it in `notes`.
3. All runs of all versions used the same `configs/train/common.yaml` (same `git.commit` or an unchanged common.yaml).

## Links
- Depends on: [README_TRAINING.md](../../README_TRAINING.md), [training/metrics_io.py](../../training/metrics_io.py), [frozen protocol](../../docs/tracking/targets_vs_results.md#frozen-protocol), [performance_targets.md](../../docs/research/performance_targets.md)
- Used by: Testing (L4 comparison, deferred), Tracking (EXP registry, Loop B), Research (RCA)
