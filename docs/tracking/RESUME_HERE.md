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
| 4 | RUOD leakage audit (exact/near/both/union, annotation mismatches); clean test subset; docs/paper/ | **DONE**: [TR-005](../test_reports/TR-005.md) PASS (data only; union 887 = 0 exact-only + 538 near-only + 349 both; 224/405 byte-identical pairs label-inconsistent; clean subset 3,313, `evaluation/clean_test_subset/ruod_test_clean.txt`, SHA256 `7ad940f5bb4bb37155d5b678acc8eaa830d4064a9da0386a726c7a1dec87de68`); commits `bc2b68f`, `c5f762c`, `f3bdada`; pushed, GitHub == local == `f3bdada`. Tracking: DEC-016 counts, RISK-012, docs/paper, [DEC-020](decisions.md#dec-020) (RISK-013 handling) |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | **DONE** at `79cf54d` (pushed, GitHub == local): RESEARCH_SUMMARY v1.2; guide PDFs RESEARCH_SUMMARY, TR-003, TR-005; `fu2023ruod` verified (IF-010 closed); performance_targets v0.2.2 link-only ([FRZ-001-A2](targets_vs_results.md#frz-001-a2), SHA256 `da0a42f3eca1f5459df6d7c6396ab8c991204aeab8330614fb39091d23256969`); architecture_research v0.3.2 (51 keys); GAP-005 ([MSG-052](../comms/inbox/tracking.md#msg-052)). Tracking records committed after it |
| 6 | Final regression on a clean commit per the DEC-019 case rule — **Case A applies**: L1+L2 + quick smoke on all 11 configs (`data/processed/ruod_quick/`); push; verify GitHub == local | **NEXT** |
| 7 | FINAL_PHASE1_REPORT.md (+ PDF in handover/for_guide/), stating the DEC-019 case; commit, push | PENDING |

## Last completed step
Step 5 (Research step-5 work, guide PDFs; committed and pushed at `79cf54d`, GitHub == local). Tracking recorded it (FRZ-001-A2, IF-007/IF-010 closed, paper_ledger I-5 kept CANDIDATE pending the prior-work check, GAP-005).

## Next step
**Step 6 (Testing, orchestrator): final regression on a clean commit under [DEC-019](decisions.md#dec-019) Case A.**
- **Why Case A:** no file under `models/`, `training/` or `configs/` has changed since the TR-003 gate commit `95fdb01`. Evidence: `git diff --name-only 95fdb01 79cf54d -- models training configs` gives no output (exit 0), checked by Tracking 2026-12-18 (`git diff --stat 95fdb01 79cf54d` = 41 files, all outside those three folders). Re-run the same diff against the regression commit and quote it in the TR. If it is not empty, Case B applies (full 11-config L3 once).
- **What to run:** full L1 + L2 (`bash scripts/wsl.sh python -m pytest tests/ -p no:cacheprovider -rA`) + **quick smoke on all 11 configs** (v0_baseline, v1_lacfm_dc, v1u, v2_dcep, v2u, v2c, v2cu, v3_cabw, v4_final, v4_loo_minus_dcep, v4_loo_minus_lacfm = the 11 files in `configs/train/` other than `common.yaml`) using `training/train.py --smoke --device cpu --data data/processed/ruod_quick/ruod_sample.yaml` (24 train + 8 val, imgsz 320, no test images). Clean tree; every manifest `git.dirty=false`.
- **TR wording:** say "quick smoke" and list the 11 configs; state that TR-003's full 11-config L3 counts as the final full L3 (Case A).
- Then push and verify GitHub == local.

**Then step 7 (Tracking): `FINAL_PHASE1_REPORT.md`** (+ PDF in `handover/for_guide/`), stating that DEC-019 Case A applied, with the diff evidence; commit, push.

## Open issues
- **DEC-020 user review** (agent decision): [RISK-013](risks.md#risk-013) accepted as a documented limitation (post-warm-up CABW covered by L1 `tests/test_cabw.py`; end-to-end check after epoch 3 of the first V3 GPU run, README_TRAINING §G4.2 item 3). If rejected: a test-only warm-up override → changes `training/`/`configs/` → step 6 becomes Case B.
- **DEC-018 user review** (agent decision): ONNX parity rule for trained checkpoints / REC-006 V4-AC2. BUG-008's closure depends on it; if rejected, only `PT_PARITY_RULE` changes and Testing re-runs `tests/l3/run_onnx_all.sh` + the discrimination check.
- **Step-6 case rule** (DEC-019): Case A holds (no change under `models/`, `training/`, `configs/` between `95fdb01` and `79cf54d`); re-check at the step-6 commit and record in the final report.
- **I-5 (RUOD leakage audit)** stays a CANDIDATE contribution until Research's fuller prior-work search ([GAP-005](../research/research_gap_analysis.md#gap-005)); not a Phase 1 gate item.
- G1 Data: TR-003 has the evidence but no explicit "L0 PASS" line ([IF-016](status.md#if-016)); not gate-blocking.
- Run commands only via `bash scripts/wsl.sh ...` (CLAUDE.md §8). Never edit tracked files while Testing's L3 runs (manifests record git.dirty).

## Links
- Depends on: [status.md](status.md#work-queue), [decisions.md](decisions.md) ([DEC-019](decisions.md#dec-019)), [targets_vs_results.md](targets_vs_results.md#frz-001-a2), [TR-003](../test_reports/TR-003.md), [TR-004](../test_reports/TR-004.md), [TR-005](../test_reports/TR-005.md), [MSG-052](../comms/inbox/tracking.md#msg-052)
- Used by: orchestrator (session resume), all agents
