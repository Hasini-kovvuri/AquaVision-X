# AquaVision-X Status — 2026-12-17
**Current phase / gate:** **Phase 1 ([DEC-008](decisions.md#dec-008)): handover build ([DEC-004](decisions.md#dec-004)), Stage 3 testing for V0–V4.** L1+L2 pass 244/244 ([TR-002](../test_reports/TR-002.md)); BUG-001 CLOSED ([LOOP-V0-A1](loops.md#loop-v0-a1)); ONNX 8/8 PASS ([TR-001](../test_reports/TR-001.md)); **L3 not yet run** (RUOD sample waits on the [DEC-006](decisions.md#dec-006) EXIF fix). TGT-V0…V4 FROZEN ([FRZ-001](targets_vs_results.md#freeze-2026-12-16), SHA256 re-checked unchanged 2026-12-17). `origin/main` = `20feb5c`.  **Week (of 12):** 1

Scope: RUOD only ([DEC-001](decisions.md#dec-001)). Deliverable: tested codebase + training handover; every version exports to ONNX ([DEC-004](decisions.md#dec-004)). Raspberry Pi deployment and the demo app are **out of scope for now** ([DEC-007](decisions.md#dec-007)). Licence AGPL-3.0 ([DEC-010](decisions.md#dec-010)). Tracking keeps paper-ready records in [docs/paper/](../paper/paper_ledger.md) ([DEC-009](decisions.md#dec-009)).

<a id="phase-1"></a>
## Phase 1 checklist ([DEC-008](decisions.md#dec-008))
| # | Item | State | Evidence |
|---|---|---|---|
| 1 | L1–L3 pass for every version, no open BUG | L1+L2 PASS; **L3 pending** | [TR-002](../test_reports/TR-002.md) |
| 2 | ONNX export check passes for every version | PASS (8 graphs, random init) | [TR-001](../test_reports/TR-001.md) |
| 3 | TGT-V0…V4 frozen | DONE | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| 4 | Handover package in `handover/` + `README_TRAINING.md` (Kaggle notebook, run/status/fetch scripts, results template, training-plan table) | IN PROGRESS (Development) | — |
| 5 | Root `README.md` cleaned (overview, structure, tests, link to README_TRAINING, AGPL-3.0, credits) | PENDING (Development) | — |
| 6 | RESEARCH_SUMMARY + guide PDFs updated with DEC-005…DEC-010 and test status | PENDING (Research) | [IF-007](#if-007) |
| 7 | Everything committed and pushed; GitHub == local | PENDING (orchestrator) | — |

## Active tasks
| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-001"></a>TASK-001 | research | DONE (Stage 1). Open follow-ups: albumentations ruling ([MSG-019](../comms/inbox/tracking.md#msg-019-copy)), V0-AC6/AC-3 wording after DEC-005 ([MSG-023](../comms/inbox/research.md#msg-023) item 3), GAP mapping ([MSG-013](../comms/inbox/research.md#msg-013), low), unread leads ([RISK-007](risks.md#risk-007)), Δ-target unit question ([MSG-027](../comms/inbox/tracking.md#msg-027)) | [MSG-027](../comms/inbox/tracking.md#msg-027) |
| <a id="task-004"></a>TASK-004 | development | DONE: V0–V4 code (`cf6ad52`, `af5f682`), FIX-001 (`6c364be`) | [FIX-001](../comms/inbox/testing.md#fix-001) |
| <a id="task-005"></a>TASK-005 | testing | DONE for L1/L2/ONNX ([TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)). L3 next | [MSG-028](../comms/inbox/tracking.md#msg-028) |
| <a id="task-008"></a>TASK-008 | development → testing | **RUNNING:** DEC-006 EXIF fix in `prepare_ruod.py` (uncommitted; `runs/prepare_ruod_r2.log` empty when checked) → re-run must reproduce the split SHA256 → `make_sample.py` (≤ 200 train/val images) → L3 CPU smoke for every version | [DEC-006](decisions.md#dec-006), [data record](experiments.md#data-ruod-split) |
| <a id="task-009"></a>TASK-009 | development | Handover package + root README (Phase 1 items 4–5) | [DEC-008](decisions.md#dec-008) |
| <a id="task-010"></a>TASK-010 | research | Update RESEARCH_SUMMARY + guide PDFs (Phase 1 item 6) | [IF-007](#if-007) |
| <a id="task-011"></a>TASK-011 | tracking | Maintain `docs/paper/` (DEC-009); Phase 1 completion report **after** all items have evidence | [docs/paper/](../paper/paper_ledger.md) |

## Blocked
- **L3 smoke, G1:** waits on the DEC-006 implementation and its verification (not a defect).
- **`wsl` allow-list in `.claude/settings.json`:** auto-mode classifier denied the agent edit. Who must act: the user.
- **L4, Loop B, final test evaluation:** DEFERRED to the external GPU trainer ([DEC-004](decisions.md#dec-004)).

## Awaiting user decision
1. **albumentations** ([RISK-011](risks.md#risk-011)) — exclude or pin; Research ruling pending; must be settled before V0 seed 0.
2. **Epochs/batch 300 / 32** ([RISK-009](risks.md#risk-009)) — still unconfirmed; must be fixed before the first training run (handover).
3. **Δ-target unit** ([MSG-027](../comms/inbox/tracking.md#msg-027)): Research reads the frozen Δ targets as mAP percentage points; any clarification of the target text needs a user DEC before training.
4. Optional secondary test analysis on the 3,313 non-leaked test images ([RISK-012](risks.md#risk-012)) — must be defined before any test evaluation if wanted.
5. Still open: institutional access for the unread leads ([RISK-007](risks.md#risk-007)); which instruction governs V2+ code before V1 close ([MSG-017](../comms/inbox/tracking.md#msg-017) §3; configs GATED); `wsl` allow-list.

## Recently completed
- 2026-12-17: user decisions [DEC-005](decisions.md#dec-005) (remap rule), [DEC-006](decisions.md#dec-006) (EXIF option A), [DEC-007](decisions.md#dec-007) (Pi/demo out of scope), [DEC-008](decisions.md#dec-008) (Phase 1 goal), [DEC-009](decisions.md#dec-009) (paper records), [DEC-010](decisions.md#dec-010) (AGPL-3.0; [RISK-008](risks.md#risk-008) closed).
- 2026-12-17 10:20: [TR-002](../test_reports/TR-002.md) L1+L2 244/244; BUG-001 CLOSED after 1 cycle (`c7419b5`).
- 2026-12-17 10:04: [FIX-001](../comms/inbox/testing.md#fix-001) (`6c364be`, `6b82802`).
- 2026-12-17 ~10:01–10:14: frozen DEC-003 split generated (8,330 / 1,470 / 4,200); leakage 887/4,200 → [RISK-012](risks.md#risk-012).
- 2026-12-17 10:23: RESEARCH_SUMMARY + guide PDFs (`20feb5c`).
- 2026-12-17 09:46: repo moved out of OneDrive; `.venv-linux` rebuilt; env-equivalence check reproduces TR-001; [RISK-010](risks.md#risk-010) closed (`069fbb1`).
- 2026-12-17 08:13: [TR-001](../test_reports/TR-001.md) (`af5f682`).

## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date inconsistency.** MSG-001, THR-001, DEC-001/DEC-002 and ACT-001 to ACT-014 are stamped 2026-12-17 while the system date then was 2026-12-16. Still awaiting confirmation.
<a id="if-002"></a>
- **IF-002 (medium): TGT-V1/V2 frozen before Research's precondition** (two unread leads, [RISK-007](risks.md#risk-007)). Rule: if a lead is a MATCH, TGT-V1/V2 change only through a new user DEC **before** any V1/V2 training.
<a id="if-003"></a>
- **IF-003 (low): missing copies** of MSG-006/MSG-007 (resolved by reading originals, ACT-046).
<a id="if-004"></a>
- **IF-004 (note): lane exception** (PROJECT_DIRECTION §8/§9/§11, performance_targets freeze markers), 2026-12-16.
<a id="if-005"></a>
- **IF-005 (low): stale board** — earlier, and again this session: TR-001, BUG-001 and commits `af5f682`…`20feb5c` were logged retroactively (ACT-066…ACT-073).
<a id="if-006"></a>
- **IF-006 (low, resolved): decisions cited before logging.** DEC-005 was cited in MSG-026, MSG-028, TR-002 and RESEARCH_SUMMARY, and DEC-006 in `docs/architecture.md` §11, before they existed in decisions.md. Both are now logged; the content cited matches.
<a id="if-007"></a>
- **IF-007 (medium): guide documents ahead of evidence.** [RESEARCH_SUMMARY.md](../research/RESEARCH_SUMMARY.md) v1.1 and its PDF in `handover/for_guide/` (sent to the academic guide) say the mis-rotated training image "is corrected in preprocessing" and DEC-005 "not yet logged"; at logging the DEC-006 implementation is uncommitted and unverified. Owner: Research — revise wording to "decided ([DEC-006](decisions.md#dec-006)); implementation pending verification" (or cite the verifying TR), add DEC-005…DEC-010, regenerate the PDFs.
<a id="if-008"></a>
- **IF-008 (low): unreported data work.** No Development message to tracking covers `prepare_ruod.py` run 1 (split generation, leakage audit) or the DEC-006 implementation in progress; facts were taken from the log, manifest and `git diff`. `configs/splits/` is untracked. Development: post a message with the run, commit the split files, and confirm the re-run reproduces the split SHA256 recorded in [experiments.md](experiments.md#data-ruod-split).
<a id="if-009"></a>
- **IF-009 (note): lane exception.** On the user's instruction (relayed by the orchestrator), Tracking edited `PROJECT_DIRECTION.md` (scope-update note; Pi/demo items marked "out of scope (DEC-007)" with text kept or struck through; DEC-008/DEC-010 lines in §1) and `CLAUDE.md` (scope line; development role "demo" note; §5 Phase 1 definition; §8 unchanged). Tracking also now writes `docs/paper/` (DEC-009).
- No AquaVision-X accuracy metric exists. Params/GFLOPs/ONNX checks are structural measurements in TR-001.
- Watch: `performance_targets.md` SHA256 = FRZ-001 (re-checked 2026-12-17: unchanged). TGT-V4 already states Pi latency "not measured"; it was not edited for DEC-007.

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED | [HO-001](../handoffs/HO-001_reconnaissance.md), [tech_inventory.md](tech_inventory.md) |
| G2.5 Novelty (V1–V2) | PASSED by rule ([APR-007](approvals.md#apr-007)); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| G-TGT V0–V4 | PASSED 2026-12-16 | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| G1 Data | NOT PASSED: split generated; DEC-006 fix pending; no L0 validation TR | [data record](experiments.md#data-ruod-split) |
| G-A (L1–L3 + ONNX), all versions | IN PROGRESS: L1/L2 PASS, ONNX PASS, **L3 pending**; no open BUG | [TR-002](../test_reports/TR-002.md), [TR-001](../test_reports/TR-001.md) |
| G8 Demo | OUT OF SCOPE for now ([DEC-007](decisions.md#dec-007)) | — |
| L4 / Loop B / G-Close | DEFERRED ([DEC-004](decisions.md#dec-004)) | [loops.md](loops.md#loop-b) |

## Next 3 actions
1. Development finishes and commits the DEC-006 fix + split files; Testing verifies (split SHA256 unchanged, 008431 consistent) → `make_sample.py` → L3 smoke for all versions (Loop A if it fails).
2. Development: handover package + root README; Research: RESEARCH_SUMMARY/PDF update (IF-007) and the DEC-005 wording update (MSG-023 item 3).
3. Orchestrator: commit/push, verify GitHub == local; then Tracking writes the Phase 1 completion report against the [checklist](#phase-1).

## Links
- Depends on: [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [experiments.md](experiments.md), [docs/paper/](../paper/paper_ledger.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
