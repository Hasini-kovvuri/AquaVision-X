# AquaVision-X Status — 2026-12-17 13:35 IST
**Current phase / gate:** **"Model build & test complete" gate ([DEC-011](decisions.md#dec-011), amends [DEC-008](decisions.md#dec-008-amendment)): NOT YET PASSED — blocked by BUG-002 (Loop A).** All Kaggle work **PAUSED** (no Kaggle datasets, kernel pushes or Kaggle API use). TGT-V0…V4 FROZEN ([FRZ-001](targets_vs_results.md#freeze-2026-12-16), SHA256 re-checked unchanged 13:26). `origin/main` = `30f8ba5`; local `HEAD` = `a383bef` (3 commits unpushed: `1288747`, `a8a967e`, `a383bef`; push waits for the gate). **Week (of 12):** 1

Scope: RUOD only ([DEC-001](decisions.md#dec-001)). Deliverable: tested codebase + training handover; every version exports to ONNX ([DEC-004](decisions.md#dec-004)). Raspberry Pi deployment and the demo app are **out of scope for now** ([DEC-007](decisions.md#dec-007)). Licence AGPL-3.0 ([DEC-010](decisions.md#dec-010)). Tracking keeps paper-ready records in [docs/paper/](../paper/paper_ledger.md) ([DEC-009](decisions.md#dec-009)). **Focus now: building and testing the model** ([DEC-011](decisions.md#dec-011)).

<a id="gate-model-build"></a>
<a id="phase-1"></a>
## Gate checklist: "model build & test complete" ([DEC-011](decisions.md#dec-011)) — 2026-12-17 13:35 IST
| # | Item | State | Evidence | Who acts next |
|---|---|---|---|---|
| 1 | BUG-002 fixed through Loop A, with a regression test | **OPEN — active blocker** (see [Blocked](#blocked)) | `runs/tests/l3/v0_baseline.log`, `runs/tests/l3/exit_codes.tsv` (v0_baseline exit 1 after 845 s). BUG id and report: Testing (being filed) | Testing (file BUG-002) → Development (FIX) → Testing (regression) |
| 2 | L3: 1-epoch CPU smoke for all 11 training configs | **IN PROGRESS — 0 of 11 pass** (v0_baseline failed, BUG-002) | `runs/tests/l3/` | Testing |
| 3 | Resume test | **NOT YET RUN** (`tests/test_trainer_resume.py` modified locally, uncommitted) | — | Testing |
| 4 | ONNX checks, every version | **PASS earlier, re-check pending on HEAD** | [TR-001](../test_reports/TR-001.md): 8/8 PASS at `cf6ad52`+dirty | Testing |
| 5 | Full regression L1+L2+L3, no open BUG; any further defect → Loop A until all pass | **PENDING** | Last L1+L2: 244/244 at `c7419b5` ([TR-002](../test_reports/TR-002.md)); code changed since (`1288747`). EXIF regression test `tests/test_prepare_exif.py` untracked, not yet reported | Testing (TR-003) |
| 6 | TGT-V0…V4 frozen | **DONE** | [FRZ-001](targets_vs_results.md#freeze-2026-12-16); SHA256 `d8cdd563…7a59` unchanged | — |
| 7 | Commit + push after the gate passes; GitHub == local | **PENDING** | 3 local commits unpushed; `tests/l3/`, `tests/test_prepare_exif.py` untracked; `README.md`, `tests/test_trainer_resume.py` modified | Orchestrator |
| — | "Model build & test complete" report (tested / untested incl. GPU-only / deferred decisions) | PENDING (written after items 1–7) | — | Tracking |

**Not gate items now ([DEC-011](decisions.md#dec-011)):** the handover package (`handover/`, `README_TRAINING.md`, commit `a8a967e`) is kept as an **UNTESTED DRAFT** — it must not be described as tested or ready; Testing's package review ([MSG-030](../comms/inbox/tracking.md) a–f) is not required. RESEARCH_SUMMARY / guide-PDF refresh ([IF-007](#if-007)) and root README cleaning are not gate items; the orchestrator keeps README wording accurate ([IF-011](#if-011)).

**Verdict: gate NOT YET PASSED — 1 of 7 items done** (item 6).

<a id="deferred"></a>
### Deferred decisions ([DEC-011](decisions.md#dec-011)) — not to be raised until Kaggle work resumes
1. Epochs/batch (defaults 300 / 32; [RISK-009](risks.md#risk-009)); also whether batch 32 at 640 fits a 16 GB T4 (not verified).
2. Kaggle team account names (and N) for the split in README_TRAINING §P.3.
3. Creation of the private RUOD Kaggle dataset (who, from which source archive; checksums in `configs/data/ruod_checksums.json`).

### Still open, NOT deferred (do not block the current gate)
1. albumentations exclude or pin ([RISK-011](risks.md#risk-011); Research ruling pending, [MSG-019](../comms/inbox/tracking.md#msg-019-copy)). Must be settled before V0 seed 0.
2. Δ-target unit ([MSG-027](../comms/inbox/tracking.md#msg-027)): mAP percentage points? Any clarification of target text needs a user DEC.
3. Optional: secondary test analysis on the 3,313 non-leaked test images ([RISK-012](risks.md#risk-012)), to be defined before any test evaluation.

## Active tasks
| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-001"></a>TASK-001 | research | DONE (Stage 1). Open follow-ups: albumentations ruling ([MSG-019](../comms/inbox/tracking.md#msg-019-copy)), V0-AC6/AC-3 wording after DEC-005 ([MSG-023](../comms/inbox/research.md#msg-023) item 3), GAP mapping ([MSG-013](../comms/inbox/research.md#msg-013), low), unread leads ([RISK-007](risks.md#risk-007)), Δ-target unit question ([MSG-027](../comms/inbox/tracking.md#msg-027)) | [MSG-027](../comms/inbox/tracking.md#msg-027) |
| <a id="task-004"></a>TASK-004 | development | DONE: V0–V4 code (`cf6ad52`, `af5f682`), FIX-001 (`6c364be`). **Next: FIX for BUG-002** (Loop A, [LOOP-V0-A2](loops.md#loop-v0-a2)) | [FIX-001](../comms/inbox/testing.md#fix-001) |
| <a id="task-005"></a>TASK-005 | testing | **RUNNING: "model build & test" gate → TR-003** ([DEC-011](decisions.md#dec-011)): file BUG-002 with trace; after the fix, BUG-002 regression test; L3 1-epoch CPU smoke for all 11 training configs; resume test; ONNX re-check; full L1+L2+L3 regression (incl. EXIF regression test, BUG-001 regression). Handover package review **dropped from scope** (DEC-011). Done earlier: [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md) | [MSG-029](../comms/inbox/tracking.md#msg-029) |
| <a id="task-008"></a>TASK-008 | development → testing | **Implemented, committed (`1288747`, unpushed), not yet independently tested.** DEC-006 EXIF handling in `prepare_ruod.py`: re-run exit 0, 1 image corrected (`008431.jpg`), 8,330 / 1,470 / 4,200; split files committed, SHA256 match the [data record](experiments.md#data-ruod-split) (re-checked by Tracking 13:26); 200-image sample built (160 train / 40 val / 0 test) ([MSG-029](../comms/inbox/tracking.md#msg-029)) | [DEC-006](decisions.md#dec-006) |
| <a id="task-009"></a>TASK-009 | development | **PAUSED ([DEC-011](decisions.md#dec-011)):** handover package (`a8a967e`, `a383bef`; unpushed) kept as-is, **untested draft**. No Kaggle dataset, kernel push or Kaggle API use | [MSG-030](../comms/inbox/tracking.md), [DEC-011](decisions.md#dec-011) |
| <a id="task-010"></a>TASK-010 | research | PENDING, **not a gate item** (DEC-011): RESEARCH_SUMMARY + guide PDFs with DEC-005…DEC-011 and test status ([IF-007](#if-007)); verify the RUOD citation and add it to `references.bib` ([IF-010](#if-010)) | [IF-007](#if-007) |
| <a id="task-011"></a>TASK-011 | tracking | Maintain `docs/paper/` (DEC-009); log each Loop A round; write the **"model build & test complete" report** after the gate items have evidence | [docs/paper/](../paper/paper_ledger.md) |

<a id="blocked"></a>
## Blocked
- **ACTIVE BLOCKER — BUG-002** (id assigned by Testing; report being filed). `v0_baseline` L3 smoke **exit 1 after 845 s** (`runs/tests/l3/exit_codes.tsv`, 2026-12-17T07:54:52Z): the 1-epoch training and validation finished, then `training/metrics_io.py:78` `_layers, params, _grads, gflops = yolo.info(detailed=False, verbose=False)` (in `evaluate_weights`, called from `training/train.py:155`) got `None` → `TypeError: cannot unpack non-iterable NoneType object` (`runs/tests/l3/v0_baseline.log`; facts verified by the orchestrator and re-read by Tracking). Scope: the post-training evaluation path is shared, so it likely affects **every version** (not yet verified for V1–V4). Loop A record: [LOOP-V0-A2](loops.md#loop-v0-a2), cycle 0 of 5 (opens when Testing files the BUG). Who acts: Testing → Development.
- **Gate items 2, 3, 5, 7 and the gate report:** wait on BUG-002 and TR-003 (no push before the gate passes).
- **`wsl` allow-list in `.claude/settings.json`:** auto-mode classifier denied the agent edit. Who must act: the user.
- **Kaggle work:** PAUSED by the user ([DEC-011](decisions.md#dec-011)).
- **L4, Loop B, final test evaluation:** DEFERRED to the external GPU trainer ([DEC-004](decisions.md#dec-004)).

## Awaiting user decision
Deferred by [DEC-011](decisions.md#dec-011) (not to be raised now): epochs/batch ([RISK-009](risks.md#risk-009)), Kaggle accounts, RUOD Kaggle dataset — see [Deferred decisions](#deferred). Still open, not deferred (none blocks the current gate): albumentations ([RISK-011](risks.md#risk-011)), Δ-target unit, optional RISK-012 analysis, institutional access for the unread leads ([RISK-007](risks.md#risk-007)), which instruction governs V2+ code before V1 close ([MSG-017](../comms/inbox/tracking.md#msg-017) §3), `wsl` allow-list.

## Recently completed
- 2026-12-17 13:35: user decision [DEC-011](decisions.md#dec-011) logged (Kaggle paused; gate "model build & test complete"; DEC-008 amended, history kept).
- 2026-12-17 12:31: `a383bef` `.gitattributes` (LF line endings); frozen-target SHA256 unchanged afterwards (13:26).
- 2026-12-17 ~12:25: `a8a967e` handover package + root README ([MSG-030](../comms/inbox/tracking.md)); built, not yet reviewed.
- 2026-12-17: `1288747` DEC-006 EXIF handling + `configs/splits/` committed ([MSG-029](../comms/inbox/tracking.md#msg-029)); not yet tested.
- 2026-12-17: `30f8ba5` (pushed): DEC-005…DEC-010 records, LOOP-V0-A1, RISK-012, `docs/paper/`, AGPL-3.0 LICENSE.
- 2026-12-17: user decisions [DEC-005](decisions.md#dec-005)…[DEC-010](decisions.md#dec-010).
- 2026-12-17 10:20: [TR-002](../test_reports/TR-002.md) L1+L2 244/244; BUG-001 CLOSED after 1 cycle (`c7419b5`).
- 2026-12-17 10:23: RESEARCH_SUMMARY v1.1 + guide PDFs (`20feb5c`).
- 2026-12-17 09:46: repo moved out of OneDrive; [RISK-010](risks.md#risk-010) closed (`069fbb1`).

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
- **IF-005 (low): stale board** — TR-001, BUG-001 and commits `af5f682`…`20feb5c` were logged retroactively (ACT-066…ACT-073).
<a id="if-006"></a>
- **IF-006 (low, resolved): decisions cited before logging.** Both DEC-005 and DEC-006 are now logged; the content cited matches.
<a id="if-007"></a>
- **IF-007 (medium, OPEN): guide documents ahead of evidence.** [RESEARCH_SUMMARY.md](../research/RESEARCH_SUMMARY.md) v1.1 and its PDF in `handover/for_guide/` still say the mis-rotated image "is corrected in preprocessing (user decision, not yet logged)" (re-checked 13:26). DEC-006 is now logged and implemented (`1288747`) but not yet verified by Testing. Owner: Research — update after TR-003 with DEC-005…DEC-010 and test status, regenerate the PDFs.
<a id="if-008"></a>
- **IF-008 (low, mostly resolved): unreported data work.** Development reported the DEC-006 re-run in [MSG-029](../comms/inbox/tracking.md#msg-029); `configs/splits/` is committed (`1288747`) and its SHA256 match the [data record](experiments.md#data-ruod-split) (Tracking re-check 13:26). Still no message covers `prepare_ruod.py` run 1 itself (facts from its log). Closes when TR-003 independently confirms the split and EXIF handling.
<a id="if-009"></a>
- **IF-009 (note): lane exception.** On the user's instruction, Tracking edited `PROJECT_DIRECTION.md` and `CLAUDE.md` for DEC-007/DEC-008/DEC-010, and now writes `docs/paper/` (DEC-009).
<a id="if-010"></a>
- **IF-010 (medium): unverified citation in a public document.** Root `README.md` (`a8a967e`, unpushed) credits RUOD as "Fu et al., *Rethinking general underwater object detection: Datasets, challenges, and solutions*, Neurocomputing, 2023". This comes from orchestrator knowledge; there is **no RUOD entry in `docs/research/references.bib`** (only `fu2023hdp`, a different paper). Owner: Research — verify and add the bib entry before push, or mark the credit "unverified".
<a id="if-011"></a>
- **IF-011 (low): status wording ahead of evidence.** Root `README.md` line 7 says "The code, tests and training handover package are ready". At this time L3 has not passed, the package is unreviewed, and nothing past `30f8ba5` is on GitHub. Owner: Development — keep it only if TR-003 passes; otherwise reword before push.
<a id="if-012"></a>
- **IF-012 (watch, not a finding): an L3 failure has been seen but not reported.** `runs/tests/l3/exit_codes.tsv` records `v0_baseline` **exit 1 after 845 s**. The end of `runs/tests/l3/v0_baseline.log` shows the 1-epoch smoke training and validation finished, then `TypeError: cannot unpack non-iterable NoneType object` at `training/metrics_io.py:78` (`yolo.info(...)` inside `evaluate_weights`, called from `training/train.py:155`). **Update 13:35: escalated to a defect** — Testing is filing it as BUG-002; Loop A record [LOOP-V0-A2](loops.md#loop-v0-a2); see [Blocked](#blocked). IF-012 closes when the BUG-002 report is filed in the inbox with a copy to Tracking.
- **MSG numbering note:** MSG-030 says MSG-029 was "skipped on purpose" for a concurrent task; that task then used MSG-029 (Development → Testing, DEC-006). No collision; both logged in [comms_index.md](comms_index.md).
- No AquaVision-X accuracy metric exists. The L3 smoke logs print 1-epoch metrics on the 200-image sample; these are smoke outputs only and must **not** be quoted as results.
- Watch: `performance_targets.md` SHA256 = FRZ-001 (re-checked 2026-12-17 13:26: unchanged).

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED | [HO-001](../handoffs/HO-001_reconnaissance.md), [tech_inventory.md](tech_inventory.md) |
| G2.5 Novelty (V1–V2) | PASSED by rule ([APR-007](approvals.md#apr-007)); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| G-TGT V0–V4 | PASSED 2026-12-16 | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| G1 Data | NOT PASSED: split prepared and committed, DEC-006 implemented (`1288747`); awaits Testing's independent check (TR-003) | [data record](experiments.md#data-ruod-split), [MSG-029](../comms/inbox/tracking.md#msg-029) |
| G-A (L1–L3 + ONNX), all versions | IN PROGRESS: L1/L2 PASS at `c7419b5`, ONNX PASS ([TR-001](../test_reports/TR-001.md)); L3 **blocked by BUG-002** (v0_baseline exit 1) | [TR-002](../test_reports/TR-002.md) |
| **Model build & test complete ([DEC-011](decisions.md#dec-011))** | **NOT YET PASSED — 1 of 7** (blocked by BUG-002) | [checklist](#gate-model-build) |
| Phase 1 as originally defined ([DEC-008](decisions.md#dec-008)) | AMENDED by DEC-011 ([note](decisions.md#dec-008-amendment)); handover package = untested draft; Kaggle paused | — |
| G8 Demo | OUT OF SCOPE for now ([DEC-007](decisions.md#dec-007)) | — |
| L4 / Loop B / G-Close | DEFERRED ([DEC-004](decisions.md#dec-004)) | [loops.md](loops.md#loop-b) |

## Next 3 actions
1. **Testing:** file BUG-002 (full trace: test, command, stack trace, commit, suspected `training/metrics_io.py:78`) to Development, copy to Tracking → opens [LOOP-V0-A2](loops.md#loop-v0-a2) cycle 1.
2. **Development:** a FIX linked to BUG-002 (id by Development; only that bug, new commit) → **Testing:** BUG-002 regression test + full L1+L2+L3 regression (11 configs, resume, ONNX) → TR-003. Any further defect → Loop A (cap 5 cycles per bug); Tracking logs each round.
3. **Orchestrator:** after the gate passes, commit (incl. `tests/l3/`, `tests/test_prepare_exif.py`, TR-003), push, verify GitHub == local; then **Tracking** writes the "model build & test complete" report (tested / untested incl. GPU-only / [deferred decisions](#deferred)).

## Links
- Depends on: [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [experiments.md](experiments.md), [docs/paper/](../paper/paper_ledger.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
