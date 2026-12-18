# AquaVision-X Status — 2026-12-18 07:10 IST
**Current phase / gate:** **AUTONOMOUS RUN "Phase 1 completion (develop + test only)"** (user instruction 2026-12-18). Work queue step 1: **gate "model build & test complete" ([DEC-011](decisions.md#dec-011)) — NOT YET PASSED, blocked by BUG-008 (Loop A, [LOOP-V0-A5](loops.md#loop-v0-a5))**. TGT-V0…V4 FROZEN ([FRZ-001](targets_vs_results.md#freeze-2026-12-16); authorised wording-only edit [FRZ-001-A1](targets_vs_results.md#frz-001-a1), new SHA256 `c1552efc…eb6f6`, uncommitted). `origin/main` = `30f8ba5`; local `HEAD` = `ab16f66` (17 commits unpushed; push after the gate passes). **Week (of 12):** 1

Run scope (user, 2026-12-18): develop + test only. **Out of scope:** any real training, Kaggle (paused, [DEC-011](decisions.md#dec-011); fallback draft only, [DEC-013](decisions.md#dec-013)), Raspberry Pi/demo ([DEC-007](decisions.md#dec-007)), and evaluating any model on the RUOD test split. Ask the user only for: deleting data, actions outside the project folder, system-level installs, or changes to scope, frozen targets or the official split. Other unclear choices → a DEC marked "agent decision, needs user review". Resume file: [RESUME_HERE.md](RESUME_HERE.md) (orchestrator-maintained).

<a id="work-queue"></a>
## Autonomous-run work queue (mirrors [RESUME_HERE.md](RESUME_HERE.md))
| # | Step | State (07:10 IST) | Evidence / next |
|---|---|---|---|
| 1 | Finish the gate: BUG-008 → Loop A; full L1+L2, 11 L3 configs, resume, ONNX, dirty=false on every manifest; TR-003; push | **IN PROGRESS** | Gate run at `56b5952` passed everything except trained-checkpoint ONNX parity ([MSG-041](../comms/inbox/tracking.md#msg-041-copy)). FIX-008 part 1 (fused reference) in progress, uncommitted; part 2 per [DEC-018](decisions.md#dec-018) |
| 2 | Log the pre-approved decisions; update status board and risks | **DONE by Tracking 07:10** (not committed) | [DEC-012](decisions.md#dec-012)…[DEC-017](decisions.md#dec-017) (user, pre-approved), [DEC-018](decisions.md#dec-018) (agent decision, needs user review); [risks.md](risks.md) |
| 3 | Generic Linux/NVIDIA `README_TRAINING.md` (Kaggle → appendix, fallback/untested); albumentations exclusion pinned; `scripts/check_gpu_env.py` + tests ("no GPU" on CPU); L1+L2 | PENDING | Development, then Testing |
| 4 | RUOD leakage audit (exact / near / both / union, annotation mismatches); clean test subset ([DEC-016](decisions.md#dec-016)); `docs/paper/` | PENDING | Testing/Research, then Tracking |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | PENDING | Research ([IF-007](#if-007)) |
| 6 | Final full regression (L1+L2+L3) on a clean commit; push; GitHub == local | PENDING | Testing, orchestrator |
| 7 | `FINAL_PHASE1_REPORT.md` (+ PDF in `handover/for_guide/`), commit, push | PENDING | Tracking |

<a id="gate-model-build"></a>
<a id="phase-1"></a>
## Gate checklist: "model build & test complete" ([DEC-011](decisions.md#dec-011))
| # | Item | State | Evidence |
|---|---|---|---|
| 1 | BUG-002 fixed through Loop A, with a regression test | **FIX VERIFIED** (formal close in TR-003) | [LOOP-V0-A2](loops.md#loop-v0-a2): FIX-002 `9a3a3a2`; `tests/test_metrics_io.py`; L3 11/11 at `3b893a5` and `56b5952` |
| 2 | L3: 1-epoch CPU smoke for all 11 training configs | **PASS at `56b5952`** (11/11 exit 0, `check_l3.py` ALL pass, every manifest `git.dirty=false`) | [MSG-041](../comms/inbox/tracking.md#msg-041-copy), `runs/tests/l3/`; TR-003 pending |
| 3 | Resume test | **PASS at `56b5952`** (26/26) | [MSG-041](../comms/inbox/tracking.md#msg-041-copy), `runs/tests/l3/resume_smoke.json`; TR-003 pending |
| 4 | ONNX checks, every version | **PARTIAL:** 8/8 YAML graphs PASS (max abs 3.05e-5 – 4.58e-5); **0/11 trained checkpoints PASS → BUG-008** | [MSG-041](../comms/inbox/tracking.md#msg-041-copy), `runs/onnx_tr003/` |
| 5 | Full regression L1+L2+L3, no open BUG | **BLOCKED by BUG-008.** L1 128 + L2 173 = 301/301 at `56b5952`. BUG-005/006/007 fixes verified in that run (formal close in TR-003) | [loops.md](loops.md#loop-a) |
| 6 | TGT-V0…V4 frozen | **DONE** (wording-only edit [FRZ-001-A1](targets_vs_results.md#frz-001-a1) under [DEC-015](decisions.md#dec-015); values unchanged) | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| 7 | Commit + push; GitHub == local | PENDING (17 local commits unpushed) | — |

**Verdict: gate NOT YET PASSED — 4 of 7 items met or verified pending TR-003 (1, 2, 3, 6); item 4 partial; 5 and 7 blocked by BUG-008.**

## Active tasks
(TASK-002/003/006/007 done earlier; see [activity_log.md](activity_log.md).) <a id="task-002"></a>

| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-004"></a>TASK-004 | development | **FIX-008** for BUG-008: part 1 (fused reference, per-channel reporting) in progress in `scripts/export_onnx.py` (uncommitted); part 2 = `PT_PARITY_RULE` → allclose(rtol 1e-3, atol 1e-5) per [DEC-018](decisions.md#dec-018); README_TRAINING §G6 to match. Then step 3 (README_TRAINING generic, `check_gpu_env.py`, albumentations exclusion) | [LOOP-V0-A5](loops.md#loop-v0-a5) |
| <a id="task-005"></a>TASK-005 | testing | After FIX-008: measure ORT-vs-fused (Research request, [MSG-043](../comms/inbox/tracking.md#msg-043-copy)), full L1+L2+L3 + resume + ONNX (YAML and 11 checkpoints) → **TR-003** (formally closes BUG-002/005/006/007/008). Then step 3 tests and step 4 leakage audit | [MSG-041](../comms/inbox/tracking.md#msg-041-copy) |
| <a id="task-001"></a>TASK-001 | research | Step 4 (leakage audit with Testing; clean-subset wording); step 5 (RESEARCH_SUMMARY + PDFs, [IF-007](#if-007)); RUOD citation in `references.bib` ([IF-010](#if-010)); unread leads ([RISK-007](risks.md#risk-007)); GAP mapping (low). Done 2026-12-18: unit note in performance_targets.md ([MSG-044](../comms/inbox/tracking.md#msg-044)), MSG-043 ruling | [MSG-043](../comms/inbox/tracking.md#msg-043-copy) |
| <a id="task-008"></a>TASK-008 | testing | DEC-006 EXIF handling: regression tests `tests/test_prepare_exif.py` (39 L1) pass; smoke sample checked (160/40, no test images) ([MSG-032](../comms/inbox/tracking.md#msg-032)). G1 formal sign-off in TR-003 | [DEC-006](decisions.md#dec-006) |
| <a id="task-009"></a>TASK-009 | development | Kaggle package: **fallback draft, untested** ([DEC-013](decisions.md#dec-013)); Kaggle still paused ([DEC-011](decisions.md#dec-011)); BUG-003/BUG-004 DEFERRED | [MSG-031](../comms/inbox/development.md#msg-031) |
| <a id="task-011"></a>TASK-011 | tracking | Log every Loop A round; `docs/paper/` upkeep; record step-4 counts; write `FINAL_PHASE1_REPORT.md` (step 7) | [loops.md](loops.md) |

<a id="blocked"></a>
## Blocked
- **ACTIVE BLOCKER — [BUG-008](../comms/inbox/development.md#bug-008)** ([LOOP-V0-A5](loops.md#loop-v0-a5), cycle 1 of 5): `scripts/export_onnx.py` parity FAIL on all 11 trained smoke checkpoints (box channels 0.00302–0.00568 px vs 1e-3 absolute; class scores ≤ 1.3e-7; graphs and op sets clean). Research: float32/BN-fold rounding, not a conversion fault ([MSG-043](../comms/inbox/tracking.md#msg-043-copy)). Unblocked by FIX-008 under [DEC-018](decisions.md#dec-018) and Testing's re-run. Who acts: Development → Testing.
- **Push:** waits for the gate (TR-003).
- **`wsl` allow-list in `.claude/settings.json`:** pending the user (agents may not edit their own permissions).
- **L4, Loop B, final test evaluation:** DEFERRED to the campus GPU ([DEC-004](decisions.md#dec-004), [DEC-013](decisions.md#dec-013)); out of scope for this run.

<a id="awaiting-user"></a>
<a id="awaiting-user-decision"></a>
<a id="deferred"></a>
## Awaiting user decision / review
- **For user review (agent decision):** [DEC-018](decisions.md#dec-018) — ONNX parity for trained checkpoints and REC-006 V4-AC2 = allclose(rtol 1e-3, atol 1e-5) vs the BN-fused model; chosen after the 1e-3 absolute check failed (disclosed).
- **Deferred:** epochs/batch until the campus GPU is known ([DEC-017](decisions.md#dec-017), [RISK-009](risks.md#risk-009)); campus GPU details (model, VRAM, CUDA, PyTorch) unknown.
- **Open, not blocking:** institutional access to the two unread leads ([RISK-007](risks.md#risk-007)); which instruction governs V2+ code before V1 close ([MSG-017](../comms/inbox/tracking.md#msg-017) §3); `wsl` allow-list.
- **Resolved 2026-12-18:** albumentations ([DEC-014](decisions.md#dec-014)), Δ unit ([DEC-015](decisions.md#dec-015)), clean test subset definition ([DEC-016](decisions.md#dec-016)), option C for now ([DEC-012](decisions.md#dec-012)), campus GPU ([DEC-013](decisions.md#dec-013)).

## Recently completed
- 2026-12-18 07:10: Tracking logged [DEC-012](decisions.md#dec-012)…[DEC-018](decisions.md#dec-018); [FRZ-001-A1](targets_vs_results.md#frz-001-a1) (SHA256 `d8cdd563…7a59` → `c1552efc…eb6f6`, wording only, verified by word-diff); risks, loops, traceability, comms index, tech inventory, paper records updated.
- 2026-12-18: Research ruling on BUG-008 ([MSG-043](../comms/inbox/tracking.md#msg-043-copy)); unit note in performance_targets.md v0.2.1 and RESEARCH_SUMMARY v1.1.1 ([MSG-044](../comms/inbox/tracking.md#msg-044)), uncommitted.
- 2026-12-17: gate run at `56b5952`: L1+L2 301/301, L3 11/11 (dirty=false), resume 26/26, ONNX YAML 8/8; checkpoints 0/11 → BUG-008 (`ab16f66`).
- 2026-12-17: FIX-006 `3f5fc22` (`scripts/wsl.sh`), FIX-007 `6ea9257` (`setup_repo.sh`, `git_dirty()`), FIX-005 `e66d623`, FIX-002 `9a3a3a2`.
- 2026-12-17: BUG-002 … BUG-008 filed by Testing ([MSG-031](../comms/inbox/development.md#msg-031), [MSG-034](../comms/inbox/development.md#msg-034), [MSG-037](../comms/inbox/tracking.md#msg-037-copy), [MSG-038](../comms/inbox/tracking.md#msg-038-copy), [MSG-041](../comms/inbox/tracking.md#msg-041-copy)); BUG-003/004 deferred (Kaggle).
- 2026-12-17 13:35: [DEC-011](decisions.md#dec-011) (Kaggle paused; current gate).

<a id="integrity-flags"></a>
## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date inconsistency** in early records (MSG-001, THR-001, DEC-001/002, ACT-001…014). Still awaiting confirmation.
<a id="if-002"></a>
- **IF-002 (medium): TGT-V1/V2 frozen before Research's precondition** (two unread leads, [RISK-007](risks.md#risk-007)). Any MATCH → new user DEC before V1/V2 training.
<a id="if-003"></a>
- **IF-003 (low, resolved): missing copies** of MSG-006/MSG-007.
<a id="if-004"></a>
- **IF-004 (note): lane exception**, 2026-12-16.
<a id="if-005"></a>
- **IF-005 (low): stale board** (ACT-066…ACT-073 retroactive). **Recurred:** MSG-031…MSG-043 (2026-12-17 13:35 → 2026-12-18) were logged by Tracking only on 2026-12-18 (ACT-086…ACT-098, retroactive). All copies were present in the inbox; no message was missing.
<a id="if-006"></a>
- **IF-006 (low, resolved).**
<a id="if-007"></a>
- **IF-007 (medium, OPEN): guide documents ahead of evidence.** RESEARCH_SUMMARY v1.1.1 (unit line added, MSG-044) and the PDFs in `handover/for_guide/` still predate DEC-006 verification, BUG-002…008 and DEC-012…018. Owner: Research, work queue step 5.
<a id="if-008"></a>
- **IF-008 (low, mostly resolved):** DEC-006 re-run reported (MSG-029) and its regression tests pass (MSG-032). Closes with TR-003.
<a id="if-009"></a>
- **IF-009 (note): lane exception** (Tracking edited PROJECT_DIRECTION/CLAUDE.md for DEC-007/008/010/011).
<a id="if-010"></a>
- **IF-010 (medium, OPEN): unverified RUOD citation** in root README; no RUOD entry in `references.bib`. Owner: Research.
<a id="if-011"></a>
- **IF-011 (low, OPEN): README "ready" wording** ahead of evidence (L3 now passes, but the gate is not passed and nothing past `30f8ba5` is pushed). Owner: Development / orchestrator, before push.
<a id="if-012"></a>
- **IF-012 (closed 2026-12-18):** the unreported L3 failure was filed as BUG-002 ([MSG-031](../comms/inbox/development.md#msg-031)) and fixed (FIX-002).
<a id="if-013"></a>
- **IF-013 (medium, mostly resolved): exit codes reported through `wsl -- bash -c '...$?'` before FIX-006 are unreliable** ([BUG-006](../comms/inbox/development.md#bug-006): measured printed 0, real 1). Tracking re-check of earlier claims: Testing states its own were cross-checked against JUnit XML or script-file exit codes (`exit_codes.tsv` is written inside scripts) ([MSG-035](../comms/inbox/tracking.md#msg-035) item 4); TR-001/TR-002 counts come from JUnit XML. Development's self-check "wsl exit=0" lines (MSG-033, MSG-036) are **superseded** by the gate run at `56b5952`, which used `scripts/wsl.sh`. From now on only `scripts/wsl.sh` exit codes count (CLAUDE.md §8). Closes with TR-003.
<a id="if-014"></a>
- **IF-014 (note): post-hoc tolerance choice.** [DEC-018](decisions.md#dec-018) sets the trained-checkpoint ONNX parity rule after the 1e-3 absolute check failed. It is an external convention (PyTorch tutorial), disclosed in [negative_results.md N-12](../paper/negative_results.md), and marked for user review. It amends an acceptance check, not a TGT. Any wording that calls trained-checkpoint parity "passed under the original AC" is a flag.
<a id="if-015"></a>
- **IF-015 (watch): frozen file edited.** `performance_targets.md` changed under [DEC-015](decisions.md#dec-015) (wording only, verified; [FRZ-001-A1](targets_vs_results.md#frz-001-a1)). New watch value SHA256 `c1552efc…eb6f6` / blob `2f26b595…`. Must be committed as is.
- **Smoke metrics** in L3 logs are not results. No AquaVision-X accuracy metric exists.
- **Clean-subset count:** "3,313" (= 4,200 − 887) is superseded by the [DEC-016](decisions.md#dec-016) union definition; do not quote it.

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED | [HO-001](../handoffs/HO-001_reconnaissance.md) |
| G2.5 Novelty (V1–V2) | PASSED by rule ([APR-007](approvals.md#apr-007)); guide approval "for now" [DEC-012](decisions.md#dec-012); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| G-TGT V0–V4 | PASSED 2026-12-16; wording-only edit 2026-12-18 | [FRZ-001](targets_vs_results.md#freeze-2026-12-16), [FRZ-001-A1](targets_vs_results.md#frz-001-a1) |
| G1 Data | NOT FORMALLY PASSED: split committed; DEC-006 regression tests pass ([MSG-032](../comms/inbox/tracking.md#msg-032)); sign-off in TR-003 | [data record](experiments.md#data-ruod-split) |
| G-A (L1–L3 + ONNX), all versions | IN PROGRESS: all pass at `56b5952` except trained-checkpoint ONNX parity (BUG-008) | [loops.md](loops.md#loop-a) |
| **Model build & test complete ([DEC-011](decisions.md#dec-011))** | **NOT YET PASSED** (BUG-008) | [checklist](#gate-model-build) |
| Phase 1 complete (autonomous run) | NOT YET (steps 1, 3–7 pending) | [work queue](#work-queue) |
| G8 Demo | OUT OF SCOPE ([DEC-007](decisions.md#dec-007)) | — |
| L4 / Loop B / G-Close | DEFERRED to the campus GPU ([DEC-004](decisions.md#dec-004), [DEC-013](decisions.md#dec-013)) | [loops.md](loops.md#loop-b) |

## Next 3 actions
1. **Development:** finish and commit FIX-008 (fused reference + `PT_PARITY_RULE` per [DEC-018](decisions.md#dec-018)); reply FIX-008 to Testing, copy to Tracking.
2. **Testing:** measure ORT-vs-fused; full L1+L2+L3 + resume + ONNX (YAML + 11 checkpoints) on a clean tree → **TR-003**; any new defect → Loop A.
3. **Orchestrator:** commit (incl. performance_targets.md v0.2.1 at SHA256 `c1552efc…`, tracking records), push, verify GitHub == local; then step 3.

## Links
- Depends on: [RESUME_HERE.md](RESUME_HERE.md), [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [experiments.md](experiments.md), [docs/paper/](../paper/paper_ledger.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
