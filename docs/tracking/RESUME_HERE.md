# RESUME HERE (autonomous Phase 1 run)

Maintained by the orchestrator after every completed step of the user's AUTONOMOUS RUN instruction of 2026-12-18 (this revision written by Tracking on the orchestrator's request, 2026-12-18). If the session was paused or hit a usage limit: read this file first, then continue from **Next step**.

## Run scope (user, 2026-12-18)
Develop + test only. Out of scope: real training, Kaggle (DEC-011), Raspberry Pi/demo, any model evaluation on the RUOD test split. Ask the user only for: deleting data, actions outside the project folder, system-level installs, or changes to scope, frozen targets or the official split. Anything else: decide, log as a DEC marked "agent decision, needs user review", continue.

## L3 policy (user decision [DEC-019](decisions.md#dec-019), 2026-12-18)
- Every L3 run after TR-003 = **quick smoke**: 32 images, imgsz 320, a few iterations (32-image train/val sample from `scripts/make_sample.py` with a **separate `--out`**, run via `train.py --smoke --data`; `training/` untouched).
- Loop A bug-fix reruns: full L1 + L2 + quick smoke on **only the affected configs**.
- Step 6: **Case A** (no file under `models/`, `training/`, `configs/` changed after TR-003, baseline `95fdb01`/`364d6b4`) → L1 + L2 + quick smoke; TR-003's full L3 counts as the final full L3. **Case B** (any changed) → full 11-config L3 once. The final report must say which case applied.

## Work queue
| # | Step | State |
|---|---|---|
| 1 | Finish the gate: BUG-008 → Loop A; full L1+L2, 11 L3 configs, resume test, ONNX checks, dirty=false on every manifest; file TR-003; push | **DONE** — [TR-003](../test_reports/TR-003.md) PASS at gate commit `95fdb01` (L1+L2 304/304, L3 11/11, resume 26/26, ONNX YAML 8/8 + checkpoints 11/11 under DEC-018, discrimination test OK); BUG-002/005/006/007/008 CLOSED; pushed, GitHub == local == `364d6b4` |
| 2 | Log DEC-012..018, albumentations EXCLUDED, Δ in pp, clean test subset definition, epochs/batch DEFERRED, ONNX parity rule (agent decision); status board + risks | **DONE** (`422bc2d`, `bd6c72a`) |
| 3 | README_TRAINING.md generic Linux NVIDIA-GPU (Kaggle → appendix, fallback/untested); albumentations pinned as excluded; scripts/check_gpu_env.py + tests ("no GPU" on CPU); **32-image quick-smoke sample per DEC-019**; L1+L2 | **NEXT** |
| 4 | RUOD leakage audit (exact/near/both/union, annotation mismatches); clean test subset; docs/paper/ | PENDING |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | PENDING |
| 6 | Final regression on a clean commit per the DEC-019 case rule (Case A: L1+L2+quick smoke; Case B: L1+L2+full 11-config L3); push; verify GitHub == local | PENDING |
| 7 | FINAL_PHASE1_REPORT.md (+ PDF in handover/for_guide/), stating the DEC-019 case; commit, push | PENDING |

## Last completed step
Step 1 (TR-003 PASS at `95fdb01`, filed and pushed at `364d6b4`), with DEC-019 logged by Tracking afterwards. Step 2 was done before it.

## Next step
Step 3: Development — generic README_TRAINING.md (Kaggle → appendix, fallback/untested), albumentations exclusion in `requirements.txt` + README_TRAINING, `scripts/check_gpu_env.py` + tests, and the 32-image quick-smoke sample (train/val only, separate output dir; do not overwrite `data/processed/ruod_sample/`). Then Testing: L1+L2 (quick smoke only if a config is affected). Avoid changes under `models/`, `training/`, `configs/` unless needed (they would force Case B at step 6).

## Open issues
- **DEC-018 user review** (agent decision): ONNX parity rule for trained checkpoints / REC-006 V4-AC2. BUG-008's closure depends on it; if rejected, only `PT_PARITY_RULE` changes and Testing re-runs `tests/l3/run_onnx_all.sh` + the discrimination check.
- **CABW smoke limitation** ([RISK-013](risks.md#risk-013)): CABW's 3-epoch warm-up means no smoke run exercised w ≠ 1 (v2_dcep = v3_cabw = v4_final smoke checkpoints). Untested until full training unless a check is added (options in RISK-013). Quick smoke does not cover it either.
- **Step-6 case rule** (DEC-019): Case A holds so far (no change under `models/`, `training/`, `configs/` between `95fdb01` and `364d6b4`); re-check at step 6 and record in the final report.
- G1 Data: TR-003 has the evidence but no explicit "L0 PASS" line ([IF-016](status.md#if-016)); not gate-blocking.
- Research owes: replace the plain-text decision reference in performance_targets.md unit note with a link to DEC-015 (MSG-044) — do in step 5.
- Run commands only via `bash scripts/wsl.sh ...` (CLAUDE.md §8). Never edit tracked files while Testing's L3 runs (manifests record git.dirty).
