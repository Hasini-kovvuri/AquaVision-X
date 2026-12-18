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
| 3 | README_TRAINING.md generic Linux NVIDIA-GPU (Kaggle → appendix, fallback/untested); albumentations pinned as excluded; scripts/check_gpu_env.py + tests ("no GPU" on CPU); **32-image quick-smoke sample per DEC-019**; L1+L2 | **DONE**: `c07e0d9`/`de0313b` (Development), [TR-004](../test_reports/TR-004.md) PASS (L1+L2 368/368 at `5092798`; check_gpu_env exit 2 NO_GPU on this PC; V0 quick smoke exit 0, ~70 s); pushed, GitHub == local == `c2a3c5f` |
| 4 | RUOD leakage audit (exact/near/both/union, annotation mismatches); clean test subset; docs/paper/ | **NEXT** |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | PENDING |
| 6 | Final regression on a clean commit per the DEC-019 case rule (Case A: L1+L2+quick smoke; Case B: L1+L2+full 11-config L3); push; verify GitHub == local | PENDING |
| 7 | FINAL_PHASE1_REPORT.md (+ PDF in handover/for_guide/), stating the DEC-019 case; commit, push | PENDING |

## Last completed step
Step 3 (TR-004 PASS, pushed at `c2a3c5f`). DEC-019 Case A still holds (no change under models/, training/, configs/ since `95fdb01`).

## Next step
Step 4: Testing runs a committed leakage-audit script (counts of exact / near / both / union duplicates against train+val; annotation mismatches for duplicate pairs) and recomputes the clean test subset (DEC-016: official test minus the full union). The subset is stored outside configs/ to keep DEC-019 Case A. This is a data audit only: no model is evaluated on test. Then Tracking records it in docs/paper/ (candidate contribution + limitations) and logs DEC-020 (RISK-013 handling, agent decision: accept as a documented limitation + the README_TRAINING §G4.2 epoch-3 check).

## Open issues
- **DEC-018 user review** (agent decision): ONNX parity rule for trained checkpoints / REC-006 V4-AC2. BUG-008's closure depends on it; if rejected, only `PT_PARITY_RULE` changes and Testing re-runs `tests/l3/run_onnx_all.sh` + the discrimination check.
- **CABW smoke limitation** ([RISK-013](risks.md#risk-013)): CABW's 3-epoch warm-up means no smoke run exercised w ≠ 1 (v2_dcep = v3_cabw = v4_final smoke checkpoints). Untested until full training unless a check is added (options in RISK-013). Quick smoke does not cover it either.
- **Step-6 case rule** (DEC-019): Case A holds so far (no change under `models/`, `training/`, `configs/` between `95fdb01` and `364d6b4`); re-check at step 6 and record in the final report.
- G1 Data: TR-003 has the evidence but no explicit "L0 PASS" line ([IF-016](status.md#if-016)); not gate-blocking.
- Research owes: replace the plain-text decision reference in performance_targets.md unit note with a link to DEC-015 (MSG-044) — do in step 5.
- Run commands only via `bash scripts/wsl.sh ...` (CLAUDE.md §8). Never edit tracked files while Testing's L3 runs (manifests record git.dirty).
