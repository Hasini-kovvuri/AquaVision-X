# RESUME HERE (autonomous Phase 1 run)

Maintained by the orchestrator after every completed step of the user's AUTONOMOUS RUN instruction of 2026-12-18. If the session was paused or hit a usage limit: read this file first, then continue from **Next step**.

## Run scope (user, 2026-12-18)
Develop + test only. Out of scope: real training, Kaggle (DEC-011), Raspberry Pi/demo, any model evaluation on the RUOD test split. Ask the user only for: deleting data, actions outside the project folder, system-level installs, or changes to scope, frozen targets or the official split. Anything else: decide, log as a DEC marked "agent decision, needs user review", continue.

## Work queue
| # | Step | State |
|---|---|---|
| 1 | Finish the gate: BUG-008 (ONNX parity on trained checkpoints) → Loop A; full L1+L2, 11 L3 configs, resume test, ONNX checks, dirty=false on every manifest; file TR-003; push | IN PROGRESS |
| 2 | ✅ DONE (commit after 'Autonomous run step 2') — Log DEC-012 (option C approved for now), DEC-013 (campus GPU; Kaggle = fallback draft), albumentations EXCLUDED, Δ targets in mAP percentage points (wording only), clean test subset definition (official test minus union of exact + near duplicates of train/val), epochs/batch DEFERRED, ONNX parity rule (agent decision); update status board + risks | DONE |
| 3 | README_TRAINING.md generic Linux NVIDIA-GPU (Kaggle → appendix, fallback/untested); albumentations pinned as excluded; scripts/check_gpu_env.py + tests ("no GPU" on CPU); L1+L2 | PENDING |
| 4 | RUOD leakage audit (exact/near/both/union, annotation mismatches); clean test subset; docs/paper/ | PENDING |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | PENDING |
| 6 | Final full regression (L1+L2+L3) on a clean commit; push; verify GitHub == local | PENDING |
| 7 | FINAL_PHASE1_REPORT.md (+ PDF in handover/for_guide/), commit, push | PENDING |

## Last completed step
Step 2 (DEC-012..018 logged; Δ-unit wording FRZ-001-A1, targets SHA256 c1552efc…). Before the run: FIX-002/005/006/007 committed; gate at 56b5952 passed everything except ONNX parity on 11 trained smoke checkpoints (BUG-008, MSG-041); Research ruling MSG-043.

## Next step
Step 1: FIX-008 part 1 (decision-free: fused reference + per-channel logging) is with Development. Then switch the `.pt` parity rule to allclose(rtol=1e-3, atol=1e-5) vs the fused model (agent decision per MSG-043 option 1), then Testing's full gate → TR-003 → push.

## Open issues
- Unpushed local commits since 30f8ba5 (push after the gate passes).
- Research owes: replace the plain-text decision reference in performance_targets.md unit note with a link to DEC-015 (MSG-044) — do in step 5.
- Agent decisions needing user review (DEC-018): ONNX parity rule for trained checkpoints / REC-006 V4-AC2 (MSG-043 option 1).
- Run commands only via `bash scripts/wsl.sh ...` (CLAUDE.md §8). Never edit tracked files while Testing's L3 gate runs (manifests record git.dirty).
