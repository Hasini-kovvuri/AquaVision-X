# AquaVision-X Status — 2026-12-18 (after autonomous-run steps 6–7, the user's DEC-018 acceptance and DEC-020 rejection → TR-007; Tracking update)
**Current phase / gate:** **AUTONOMOUS RUN "Phase 1 completion (develop + test only)"** (user instruction 2026-12-18). **Work queue steps 1–7 DONE** (step 7's PDF and push by the orchestrator). Gate "model build & test complete" ([DEC-011](decisions.md#dec-011)) PASSED in [TR-003](../test_reports/TR-003.md) (`95fdb01`, the **final full L3**); **step 6 final regression [TR-006](../test_reports/TR-006.md) PASS** at `e7f2a29` (L1 198 + L2 178 = 376/376; quick smoke 11/11; filed `a23878d`; pushed, GitHub == local == `a23878d`, orchestrator-verified); **DEC-019 Case A applied** (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `aa8002a`, `e7f2a29`, `a23878d`). **Step 7: final Phase 1 report [RPT-004](reports/FINAL_PHASE1_REPORT.md) written and committed.** **[DEC-018](decisions.md#dec-018-accepted) ACCEPTED by the user (2026-12-18); BUG-008 closed unconditionally.** **[DEC-020](decisions.md#dec-020-rejected) REJECTED by the user (2026-12-18) → CABW end-to-end test [TR-007](../test_reports/TR-007.md) PASS** (V3/V4 at warm-up 0: 10/10 class weights ≠ 1; V0–V2 no CABW log; L1+L2 377 passed; no bug, no Loop A; DEC-019 Case A still holds). **No user review is pending.** TGT-V0…V4 FROZEN ([FRZ-001](targets_vs_results.md#freeze-2026-12-16), [FRZ-001-A1](targets_vs_results.md#frz-001-a1), [FRZ-001-A2](targets_vs_results.md#frz-001-a2); values unchanged). No AquaVision-X accuracy result exists. **Week (of 12):** 1

Run scope (user, 2026-12-18): develop + test only. **Out of scope:** any real training, Kaggle (paused, [DEC-011](decisions.md#dec-011); fallback draft only, [DEC-013](decisions.md#dec-013)), Raspberry Pi/demo ([DEC-007](decisions.md#dec-007)), and evaluating any model on the RUOD test split. Ask the user only for: deleting data, actions outside the project folder, system-level installs, or changes to scope, frozen targets or the official split. Other unclear choices → a DEC marked "agent decision, needs user review". Resume file: [RESUME_HERE.md](RESUME_HERE.md).

<a id="work-queue"></a>
## Autonomous-run work queue (mirrors [RESUME_HERE.md](RESUME_HERE.md))
| # | Step | State | Evidence / next |
|---|---|---|---|
| 1 | Finish the gate: BUG-008 → Loop A; full L1+L2, 11 L3 configs, resume, ONNX, dirty=false on every manifest; TR-003; push | **DONE 2026-12-18** | [TR-003](../test_reports/TR-003.md) PASS at `95fdb01`; [MSG-047](../comms/inbox/tracking.md#msg-047-copy); pushed at `364d6b4` (GitHub == local) |
| 2 | Log the pre-approved decisions; update status board and risks | **DONE** (`422bc2d`, `bd6c72a`) | [DEC-012](decisions.md#dec-012)…[DEC-018](decisions.md#dec-018) |
| 3 | Generic Linux/NVIDIA `README_TRAINING.md` (Kaggle → appendix, fallback/untested); albumentations exclusion pinned; `scripts/check_gpu_env.py` + tests ("no GPU" on CPU); **plus the 32-image quick-smoke sample per [DEC-019](decisions.md#dec-019)**; L1+L2 | **DONE** | Development `c07e0d9`, `de0313b`; [TR-004](../test_reports/TR-004.md) PASS at `5092798` (L1+L2 368/368; `check_gpu_env.py` exit 2 NO_GPU on this PC; V0 quick smoke exit 0, ≈ 70 s; Case A); pushed `c2a3c5f` |
| 4 | RUOD leakage audit (exact / near / both / union, annotation mismatches); clean test subset ([DEC-016](decisions.md#dec-016)); `docs/paper/` | **DONE** | [TR-005](../test_reports/TR-005.md) PASS (data only; union 887 = 0 exact-only + 538 near-only + 349 both; clean 3,313, SHA256 `7ad940f5…de87de68`; 224/405 byte-identical pairs with different labels); `f3bdada` pushed (GitHub == local); recorded by Tracking ([DEC-016](decisions.md#dec-016), [RISK-012](risks.md#risk-012), [methods_log.md](../paper/methods_log.md#clean-test-subset), [TAB-11](../paper/figures_tables.md#tab-11)) |
| 5 | RESEARCH_SUMMARY.md + guide PDFs final status | **DONE** (`79cf54d`, pushed; GitHub == local) | [MSG-052](../comms/inbox/tracking.md#msg-052): RESEARCH_SUMMARY v1.2 (§6 Phase 1 status; 1,448 words by Research's own regex count, not re-measured by Tracking); DEC-006 wording fixed ([IF-007](#if-007) closed); `fu2023ruod` Crossref-verified + `awad2026ruodr`, 18 bib entries ([IF-010](#if-010) closed); performance_targets v0.2.2 link-only ([FRZ-001-A2](targets_vs_results.md#frz-001-a2), SHA256 `da0a42f3…69`); architecture_research v0.3.2 (847/898, 51 skipped; DEC-005 doc item closed); [GAP-005](../research/research_gap_analysis.md#gap-005) (prior RUOD leakage work UNCERTAIN; [I-5](../paper/paper_ledger.md#i-5) stays CANDIDATE). PDFs in `handover/for_guide/`: RESEARCH_SUMMARY (3 pp), TR-003 (8 pp, new), TR-005 (4 pp, new); architecture_comparison, TR-002 unchanged |
| 6 | Final regression on a clean commit; push; GitHub == local. **Per [DEC-019](decisions.md#dec-019): Case A** → L1 + L2 + quick smoke, TR-003's full L3 counts as final | **DONE 2026-12-18 (Case A applied)** | [TR-006](../test_reports/TR-006.md) PASS at `e7f2a29`: L1 198 + L2 178 = 376/376 (exit 0); **quick smoke** 11/11 configs exit 0, every manifest `dirty=false` at `e7f2a29`, remap 847/898; resume + ONNX not re-run (code unchanged; evidence TR-003). Case A diff empty at `aa8002a`, `e7f2a29` (Testing) and `a23878d` (Tracking). Filed `a23878d`, pushed (GitHub == local). [MSG-054](../comms/inbox/tracking.md#msg-054) |
| 7 | `FINAL_PHASE1_REPORT.md` (+ PDF in `handover/for_guide/`), commit, push; **must state DEC-019 Case A or B** | **DONE (report committed); PDF + push by the orchestrator** | [RPT-004 / FINAL_PHASE1_REPORT.md](reports/FINAL_PHASE1_REPORT.md) (states **Case A** with the diff evidence); [MSG-055](../comms/broadcast.md#msg-055) |

<a id="gate-model-build"></a>
<a id="phase-1"></a>
## Gate checklist: "model build & test complete" ([DEC-011](decisions.md#dec-011))
| # | Item | State | Evidence |
|---|---|---|---|
| 1 | BUG-002 fixed through Loop A, with a regression test | **DONE — CLOSED** | [LOOP-V0-A2](loops.md#loop-v0-a2); FIX-002 `9a3a3a2`; `tests/test_metrics_io.py`; [TR-003](../test_reports/TR-003.md) |
| 2 | L3: 1-epoch CPU smoke for all 11 training configs | **PASS** (11/11 exit 0, `check_l3` ALL PASS, every manifest `git.dirty=false` at `95fdb01`) | [TR-003 §L3](../test_reports/TR-003.md), `runs/tests/l3/` |
| 3 | Resume test | **PASS** (26/26; CABW state restored) | [TR-003](../test_reports/TR-003.md), `runs/tests/l3/resume_smoke.json` |
| 4 | ONNX checks, every version | **PASS:** 8/8 YAML graphs (`abs_1e-3`, ≤ 6.1e-5); **11/11 trained checkpoints** (`allclose_rtol1e-3_atol1e-5`, [DEC-018](decisions.md#dec-018), user-accepted 2026-12-18, 0 violating elements); discrimination test: corruptions FAIL as required | [TR-003 §ONNX](../test_reports/TR-003.md), `runs/onnx_tr003/` |
| 5 | Full regression L1+L2+L3, no open BUG | **PASS:** L1 128 + L2 176 = 304/304; BUG-002/005/006/007/008 CLOSED; BUG-003/004 DEFERRED (Kaggle, out of gate scope) | [TR-003](../test_reports/TR-003.md), [Loop A closure](loops.md#loop-a-closure-2026-12-18) |
| 6 | TGT-V0…V4 frozen | **DONE** (wording-only edit [FRZ-001-A1](targets_vs_results.md#frz-001-a1) under [DEC-015](decisions.md#dec-015) and link-only edit [FRZ-001-A2](targets_vs_results.md#frz-001-a2); values unchanged) | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| 7 | Commit + push; GitHub == local | **DONE** at `364d6b4` (orchestrator-verified) | `git rev-parse origin/main HEAD` both `364d6b49…` (Tracking re-read the local refs) |

**Verdict: gate PASSED (7 of 7), 2026-12-18.** ~~Condition: item 4's checkpoint verdict rests on DEC-018 (agent decision, user review pending).~~ **Condition discharged 2026-12-18:** the user ACCEPTED [DEC-018](decisions.md#dec-018-accepted); item 4 and BUG-008's closure are unconditional.

## Active tasks
(TASK-002/003/006/007 done earlier; see [activity_log.md](activity_log.md).) <a id="task-002"></a>

| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-004"></a>TASK-004 | development | Step 3 done (`c07e0d9`, `de0313b`; quick-smoke sample `data/processed/ruod_quick/`, 24 + 8 train/val). Idle until a BUG or step 6. Do **not** touch `models/`, `training/`, `configs/` (Case B). Optional suggestion from Testing (not requested): `--project` for smoke runs ([MSG-050](../comms/inbox/tracking.md#msg-050)) | [TR-004](../test_reports/TR-004.md) |
| <a id="task-005"></a>TASK-005 | testing | TR-004, TR-005, **TR-006 (step 6, Case A)**, **TR-007 (CABW e2e, after DEC-020 rejected) DONE**. Idle. Optional: formal G1 (L0) sign-off ([IF-016](#if-016)) | [TR-006](../test_reports/TR-006.md) |
| <a id="task-001"></a>TASK-001 | research | Step 5 DONE (`79cf54d`, [MSG-052](../comms/inbox/tracking.md#msg-052)). Open, not gate items: fuller prior-work search for RUOD leakage ([GAP-005](../research/research_gap_analysis.md#gap-005): Google Scholar, forward citations of `fu2023ruod`, RUOD-R full text) before [I-5](../paper/paper_ledger.md#i-5) can become a contribution; unread leads ([RISK-007](risks.md#risk-007)) | [MSG-053](../comms/inbox/research.md#msg-053) |
| <a id="task-008"></a>TASK-008 | testing | DEC-006 EXIF handling: regression tests pass in TR-003's 304; smoke sample verified (160/40, 0 test names) in [TR-003 §Data](../test_reports/TR-003.md). G1 formal wording: see [IF-016](#if-016) | [DEC-006](decisions.md#dec-006) |
| <a id="task-009"></a>TASK-009 | development | Kaggle package: **fallback draft, untested** ([DEC-013](decisions.md#dec-013)); Kaggle still paused ([DEC-011](decisions.md#dec-011)); BUG-003/BUG-004 DEFERRED | [MSG-031](../comms/inbox/development.md#msg-031) |
| <a id="task-011"></a>TASK-011 | tracking | Step 7 DONE: [RPT-004](reports/FINAL_PHASE1_REPORT.md) committed; DEC-019 Case A recorded. DEC-018 acceptance logged ([MSG-056](../comms/broadcast.md#msg-056)); **DEC-020 rejection + TR-007 logged, RPT-004 body updated** ([MSG-060](../comms/broadcast.md#msg-060)). Ongoing: `docs/paper/` upkeep | [loops.md](loops.md) |

<a id="blocked"></a>
## Blocked
- **Nothing blocks the work queue** (steps 1–7 done; PDF + push by the orchestrator).
- **`wsl` allow-list in `.claude/settings.json`:** pending the user (agents may not edit their own permissions).
- **L4, Loop B, final test evaluation:** DEFERRED to the campus GPU ([DEC-004](decisions.md#dec-004), [DEC-013](decisions.md#dec-013)); out of scope for this run.
- *(Resolved 2026-12-18: BUG-008 blocker, closed by TR-003; push done at `364d6b4`.)*

<a id="awaiting-user"></a>
<a id="awaiting-user-decision"></a>
<a id="deferred"></a>
## Awaiting user decision / review
- **No agent decision awaits user review** (2026-12-18).
- **Resolved 2026-12-18 (user review):** [DEC-020](decisions.md#dec-020-rejected) (accept the CABW warm-up gap, [RISK-013](risks.md#risk-013), as a documented limitation) — **REJECTED by the user** ("Fix now, as you recommended"). Outcome: `tests/test_cabw_e2e.py` via temporary config copies (no `models/`/`training/`/`configs/` change) → [TR-007](../test_reports/TR-007.md) PASS, no bug, no Loop A, no full L3 rerun (Case A held). RISK-013 reduced to CABW's accuracy effect (needs L4).
- **Deferred:** epochs/batch until the campus GPU is known ([DEC-017](decisions.md#dec-017), [RISK-009](risks.md#risk-009)); campus GPU details (model, VRAM, CUDA, PyTorch) unknown.
- **Open, not blocking:** institutional access to the two unread leads ([RISK-007](risks.md#risk-007)); which instruction governs V2+ code before V1 close ([MSG-017](../comms/inbox/tracking.md#msg-017) §3); `wsl` allow-list.
- **Resolved 2026-12-18 (user review):** [DEC-018](decisions.md#dec-018-accepted) — ONNX parity for trained checkpoints and REC-006 V4-AC2 = allclose(rtol 1e-3, atol 1e-5) vs the BN-fused model — **ACCEPTED by the user** ("Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)"); BUG-008 closed unconditionally. The post-hoc disclosure stays ([N-12](../paper/negative_results.md#n-12)).
- **Resolved 2026-12-18:** clean test subset counts and list (measured, [TR-005](../test_reports/TR-005.md); [DEC-016](decisions.md#dec-016) ACTIVE); L3 quick-smoke policy ([DEC-019](decisions.md#dec-019)); albumentations ([DEC-014](decisions.md#dec-014)), Δ unit ([DEC-015](decisions.md#dec-015)), clean test subset definition ([DEC-016](decisions.md#dec-016)), option C for now ([DEC-012](decisions.md#dec-012)), campus GPU ([DEC-013](decisions.md#dec-013)).

## Recently completed
- 2026-12-18: **User REJECTED [DEC-020](decisions.md#dec-020-rejected)** → Testing `tests/test_cabw_e2e.py` (`e8b0c1b`) → **[TR-007](../test_reports/TR-007.md) PASS** (filed `2c70be4`; e2e 7/7, 426 s; V3/V4 10/10 w_c ≠ 1, 0.5–1.5; V0/V1/V2 no CABW log; L1 198 + L2 179 = 377 passed, 6 skipped); TR-003 addendum (DEC-018 accepted). Wording: README_TRAINING §G4.2/§G6 (Development), RESEARCH_SUMMARY v1.3 + architecture_research v0.3.3 (Research) in `637d3df`. Tracking: DEC-020, RISK-013 (Low), N-17, M-4, L-10, methods_log, loops, traceability, RPT-004 body + Addenda, RESUME_HERE; [MSG-060](../comms/broadcast.md#msg-060).
- 2026-12-18: **User ACCEPTED [DEC-018](decisions.md#dec-018-accepted)**; BUG-008 closed unconditionally ([LOOP-V0-A5](loops.md#loop-v0-a5)); IF-014 closed; records updated (decisions, loops, traceability, status, paper records, RPT-004 addendum, RESUME_HERE); [MSG-056](../comms/broadcast.md#msg-056) (Tracking).
- 2026-12-18: **Step 7 — final Phase 1 report [RPT-004](reports/FINAL_PHASE1_REPORT.md)** (Tracking): plain-language report for the user and the guide; states DEC-019 Case A; flags DEC-018 and DEC-020 for review; [MSG-055](../comms/broadcast.md#msg-055).
- 2026-12-18: **Step 6 — [TR-006](../test_reports/TR-006.md) PASS** at `e7f2a29` (final regression, DEC-019 **Case A**): L1 198 + L2 178 = 376/376; quick smoke 11/11 exit 0, manifests clean, remap 847/898; TR-003 remains the final full L3. Testing closed stale OPEN message statuses (development.md: BUG-002/003/004 message, BUG-005, BUG-008; testing.md: MSG-036, 2026-12-17 self-note, MSG-039, MSG-040). Filed `a23878d`; pushed, GitHub == local ([MSG-054](../comms/inbox/tracking.md#msg-054)).
- 2026-12-18: **Step 5 DONE** — Research ([MSG-052](../comms/inbox/tracking.md#msg-052)): RESEARCH_SUMMARY v1.2, performance_targets v0.2.2 ([FRZ-001-A2](targets_vs_results.md#frz-001-a2)), architecture_research v0.3.2, literature_review S25–S31 / Appendix D, [GAP-005](../research/research_gap_analysis.md#gap-005), references.bib (`fu2023ruod`, `awad2026ruodr`; 18 entries); orchestrator rebuilt the guide PDFs; committed and pushed at `79cf54d` (GitHub == local). Tracking: IF-007, IF-010 closed; DEC-005 doc item closed; I-5 CANDIDATE, R-6; [MSG-053](../comms/inbox/research.md#msg-053).
- 2026-12-18: **Step 4 — [TR-005](../test_reports/TR-005.md) PASS** (RUOD leakage audit, data only, no model evaluated): of 4,200 test images, exact 349, near 887, union **887 (21.1 %)** = 0 exact-only + 538 near-only + 349 both; 224/405 byte-identical pairs (55.3 %) have different RUOD labels; clean subset **3,313**, `evaluation/clean_test_subset/ruod_test_clean.txt`, SHA256 `7ad940f5…de87de68` (line count and SHA re-checked by Tracking). Commits `bc2b68f`, `c5f762c`, `f3bdada`; pushed ([MSG-051](../comms/inbox/tracking.md#msg-051)). Tracking: DEC-016 counts, RISK-012, docs/paper (I-5, L-1, L-11, TAB-11 READY, N-16, N-17), agent decision [DEC-020](decisions.md#dec-020).
- 2026-12-18: **Step 3 — [TR-004](../test_reports/TR-004.md) PASS** at `5092798`: `tests/test_check_gpu_env.py` (64 tests), L1+L2 368/368; `check_gpu_env.py` exit 2 NO_GPU on this PC; V0 quick smoke exit 0 (≈ 70 s; Case A). Development `c07e0d9` (generic README_TRAINING, `check_gpu_env.py`, DEC-014 pin, §G4.2 item 3), `de0313b` ([MSG-049](../comms/inbox/tracking.md#msg-049-copy)); [MSG-050](../comms/inbox/tracking.md#msg-050); pushed `c2a3c5f`. CLAUDE.md now references DEC-019 (`1783749`).
- 2026-12-18: **User decision [DEC-019](decisions.md#dec-019)** logged (quick smoke for future L3; full 11-config L3 once at step 6 unless Case A); broadcast [MSG-048](../comms/broadcast.md#msg-048).
- 2026-12-18: **[TR-003](../test_reports/TR-003.md) PASS at `95fdb01`** — L1 128 + L2 176 = 304/304; L3 11/11 exit 0, `check_l3` PASS, dirty=false everywhere; resume 26/26; ONNX YAML 8/8, checkpoints 11/11 (DEC-018 rule); discrimination corruptions FAIL as required. **BUG-002/005/006/007/008 CLOSED** (1 Loop A cycle each). Filed in `364d6b4` and pushed; GitHub == local ([MSG-047](../comms/inbox/tracking.md#msg-047-copy)).
- 2026-12-18: FIX-008 part 1 `bac7448` ([MSG-045](../comms/inbox/tracking.md#fix-008-p1-copy)), part 2 `5bf1070` ([MSG-046](../comms/inbox/tracking.md#fix-008-copy)); discrimination test committed in `95fdb01`.
- 2026-12-18: step 2 committed (`422bc2d`; RESUME_HERE `bd6c72a`): DEC-012…DEC-018, FRZ-001-A1.
- 2026-12-17: gate run at `56b5952` (all but checkpoint parity) → BUG-008; FIX-002/005/006/007.

<a id="integrity-flags"></a>
## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date/time inconsistency** in early records (MSG-001, THR-001, DEC-001/002, ACT-001…014). Still awaiting confirmation. **Recurred 2026-12-18:** this update's system clock reads about 04:3x–04:4x IST, earlier than the 07:05–07:15 IST stamps on ACT-098 and DEC-012…DEC-018 written the same day. Commit order (`422bc2d` → `364d6b4`) is the reliable sequence; this update's entries are stamped with the system clock and marked.
<a id="if-002"></a>
- **IF-002 (medium): TGT-V1/V2 frozen before Research's precondition** (two unread leads, [RISK-007](risks.md#risk-007)). Any MATCH → new user DEC before V1/V2 training.
<a id="if-003"></a>
- **IF-003 (low, resolved): missing copies** of MSG-006/MSG-007.
<a id="if-004"></a>
- **IF-004 (note): lane exception**, 2026-12-16.
<a id="if-005"></a>
- **IF-005 (low): stale board** (ACT-066…ACT-073 retroactive). Recurred for MSG-031…MSG-043 (logged retroactively as ACT-086…ACT-098). MSG-045…MSG-047 logged 2026-12-18 (ACT-099…ACT-103); all copies were present in the inbox.
<a id="if-006"></a>
- **IF-006 (low, resolved).**
<a id="if-007"></a>
- **IF-007 (closed 2026-12-18, `79cf54d`): guide documents ahead of evidence.** RESEARCH_SUMMARY v1.2 (§6 Phase 1 status, DEC-006 option A wording) and the rebuilt/added PDFs (RESEARCH_SUMMARY, TR-003, TR-005) now cover TR-003…TR-005 and DEC-012…DEC-020 ([MSG-052](../comms/inbox/tracking.md#msg-052)). Note: `architecture_comparison.pdf` and `TR-002.pdf` are unchanged historical documents.
<a id="if-008"></a>
- **IF-008 (closed 2026-12-18):** DEC-006 regression tests pass in TR-003's 304, and TR-003 §Data verifies the smoke sample (160/40 train/val, 0 test names, 008431.jpg not in it).
<a id="if-009"></a>
- **IF-009 (note): lane exception** (Tracking edited PROJECT_DIRECTION/CLAUDE.md for DEC-007/008/010/011).
<a id="if-010"></a>
- **IF-010 (closed 2026-12-18, `79cf54d`): RUOD citation.** Verified by Research via Crossref (DOI 10.1016/j.neucom.2022.10.039), added as `fu2023ruod`; the root README citation is consistent with it (adding the DOI there is optional, Development/orchestrator). Full text not read: RUOD statistics are not verified from the paper.
<a id="if-011"></a>
- **IF-011 (low, OPEN): README "ready" wording.** The gate has now passed and is pushed, but "ready for training" must still not be claimed: README_TRAINING is being rewritten (step 3), the handover package is an untested draft ([DEC-011](decisions.md#dec-011)), and CABW after warm-up is untested ([RISK-013](risks.md#risk-013)). *(2026-12-18: CABW's code path after warm-up is now tested end to end on CPU, [TR-007](../test_reports/TR-007.md); its accuracy effect and GPU behaviour are not.)* Owner: Development / orchestrator, step 3.
<a id="if-012"></a>
- **IF-012 (closed 2026-12-18).**
<a id="if-013"></a>
- **IF-013 (closed 2026-12-18): exit codes before FIX-006.** TR-003 ran entirely through `scripts/wsl.sh` with exit codes recorded inside WSL; earlier unreliable self-checks are superseded. Rule stays: only `scripts/wsl.sh` exit codes count (CLAUDE.md §8).
<a id="if-014"></a>
- **IF-014 (CLOSED 2026-12-18: user accepted [DEC-018](decisions.md#dec-018-accepted); the disclosure rule below stays in force for all wording): post-hoc tolerance choice.** [DEC-018](decisions.md#dec-018) sets the trained-checkpoint parity rule after the 1e-3 absolute check failed; disclosed in [N-12](../paper/negative_results.md#n-12). TR-003 states it correctly ("REC-006 V4-AC2 as amended by DEC-018"). Any wording that says trained checkpoints "passed the original 1e-3 criterion" is a flag: under `abs_1e-3` the same exports still have 34–176 violating elements (TR-003 control column).
<a id="if-015"></a>
- **IF-015 (watch): frozen file.** `performance_targets.md` watch value now SHA256 `da0a42f3eca1f5459df6d7c6396ab8c991204aeab8330614fb39091d23256969` (v0.2.2, `79cf54d`, link-only edit [FRZ-001-A2](targets_vs_results.md#frz-001-a2); previous `c1552efc…eb6f6`, `422bc2d`). Word-diff re-run by Tracking: no value changed.
<a id="if-016"></a>
- **IF-016 (low, OPEN): G1 Data sign-off wording.** Earlier records said "G1 formal sign-off in TR-003". TR-003 contains the evidence (§Data; EXIF tests within the 304) but its verdict lists L1, L2, L3, resume and ONNX and does not state "L0 dataset validation PASS". Tracking therefore does not mark G1 passed. Owner: Testing (one line in a later TR or a note), not gate-blocking.
<a id="if-017"></a>
- **IF-017 (note, resolved 2026-12-18 by `1783749`: CLAUDE.md §2 now references DEC-019): Loop A rule narrowed by user decision.** [DEC-019](decisions.md#dec-019) changes the CLAUDE.md §2 Loop A retest from "re-run ALL of L1–L3" to L1 + L2 + quick smoke on affected configs. CLAUDE.md §2/§8 and the testing agent's own instructions do not mention DEC-019 yet; this is not a violation (the DEC governs), but the orchestrator may add a reference. Any L3 claim after TR-003 must say whether it was quick smoke or full L3.
<a id="if-018"></a>
- **IF-018 (low, OPEN, 2026-12-18): stale DEC-018 label in code.** `scripts/export_onnx.py` lines 54 (comment) and 56 (`PT_PARITY_RULE` label string) still say "DEC-018 (agent decision, needs user review)"; the string is written into every checkpoint ONNX report's `parity.rule`, so reports produced now carry an out-of-date status label. The rule itself is correct and user-accepted ([DEC-018](decisions.md#dec-018-accepted)). Left unchanged on purpose: editing it is a code change that needs a re-test (and is outside `models/`/`training/`/`configs/`, so it would not by itself trigger DEC-019 Case B). Owner: Development, with the next approved code change; Testing re-checks the ONNX report field. Reported by Development ([MSG-058](../comms/inbox/tracking.md#msg-058)); listed in [RPT-004 §7](reports/FINAL_PHASE1_REPORT.md).
- **Smoke metrics** in L3 logs are not results. No AquaVision-X accuracy metric exists.
- **Clean-subset count (updated 2026-12-18):** 3,313 is now **measured** under the [DEC-016](decisions.md#dec-016) union definition ([TR-005](../test_reports/TR-005.md); exact ⊆ near). It may be quoted with its TR-005 link and SHA256. Any text that still calls 3,313 an assumed near-only count, or quotes leakage numbers without TR-005, is a flag.
- **Leakage-audit framing:** the leakage audit is a **candidate** contribution only ([I-5](../paper/paper_ledger.md#i-5)). Research's brief search (S25–S31) found no prior RUOD leakage analysis, but the search is incomplete ([GAP-005](../research/research_gap_analysis.md#gap-005), UNCERTAIN). Any text that calls it a contribution or "first" before the fuller search is a flag. It contains no model result.

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED | [HO-001](../handoffs/HO-001_reconnaissance.md) |
| G2.5 Novelty (V1–V2) | PASSED by rule ([APR-007](approvals.md#apr-007)); guide approval "for now" [DEC-012](decisions.md#dec-012); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| G-TGT V0–V4 | PASSED 2026-12-16; wording-only edits 2026-12-18 (values unchanged) | [FRZ-001](targets_vs_results.md#freeze-2026-12-16), [FRZ-001-A1](targets_vs_results.md#frz-001-a1), [FRZ-001-A2](targets_vs_results.md#frz-001-a2) |
| G1 Data | NOT FORMALLY PASSED: evidence in [TR-003 §Data](../test_reports/TR-003.md) and the DEC-006 tests; explicit L0 verdict missing ([IF-016](#if-016)) | [data record](experiments.md#data-ruod-split) |
| G-A (L1–L3 + ONNX), all versions | **PASSED 2026-12-18** (BUG-008 part unconditional since the user accepted [DEC-018](decisions.md#dec-018-accepted) on 2026-12-18) | [TR-003](../test_reports/TR-003.md), [loops.md](loops.md#loop-a-closure-2026-12-18) |
| **Model build & test complete ([DEC-011](decisions.md#dec-011))** | **PASSED 2026-12-18** (7/7; pushed `364d6b4`) | [checklist](#gate-model-build) |
| **Phase 1 complete (autonomous run, DEC-008 as amended by DEC-011)** | **Work queue complete** (steps 1–7; step-7 PDF + push by the orchestrator). Evidence: L1–L3 + resume + ONNX for every version and all 11 configs ([TR-003](../test_reports/TR-003.md), final full L3); final regression ([TR-006](../test_reports/TR-006.md), Case A); no open BUG except BUG-003/004 (DEFERRED, Kaggle); TGT-V0…V4 frozen ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)); GitHub == local == `a23878d` (orchestrator-verified). **Conditions: none open** (DEC-018 accepted, BUG-008 closed; DEC-020 rejected → [TR-007](../test_reports/TR-007.md) PASS, Case A held). Not passed: G1 formal wording ([IF-016](#if-016)) | [work queue](#work-queue), [RPT-004](reports/FINAL_PHASE1_REPORT.md) |
| G8 Demo | OUT OF SCOPE ([DEC-007](decisions.md#dec-007)) | — |
| L4 / Loop B / G-Close | DEFERRED to the campus GPU ([DEC-004](decisions.md#dec-004), [DEC-013](decisions.md#dec-013)) | [loops.md](loops.md#loop-b) |

## Next 3 actions
1. **Orchestrator:** rebuild `handover/for_guide/FINAL_PHASE1_REPORT.pdf` from the updated [RPT-004](reports/FINAL_PHASE1_REPORT.md) (the user asked for the PDF to show the DEC-020 outcome); push; verify GitHub == local.
2. **User / guide:** no agent decision is pending. Answer the open questions in [RPT-004 §8.2](reports/FINAL_PHASE1_REPORT.md) (epochs/batch DEC-017, campus GPU spec, I-5 prior-work search, RISK-007 access, MSG-017 gating). Optional: approve the one-line `export_onnx.py` label fix ([IF-018](#if-018)) with the next code change.
3. **Campus GPU (next phase):** `check_gpu_env.py` → data prep → epochs/batch DEC → wave 1 (V0, V1, V1-u × 3 seeds) → results template → Loop B vs frozen TGTs → test evaluation once per version.

## Links
- Depends on: [RESUME_HERE.md](RESUME_HERE.md), [TR-006](../test_reports/TR-006.md), [RPT-004](reports/FINAL_PHASE1_REPORT.md), [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [experiments.md](experiments.md), [TR-003](../test_reports/TR-003.md), [TR-004](../test_reports/TR-004.md), [TR-005](../test_reports/TR-005.md), [TR-007](../test_reports/TR-007.md), [DEC-020](decisions.md#dec-020), [MSG-057](../comms/inbox/tracking.md#msg-057)…[MSG-060](../comms/broadcast.md#msg-060), [docs/paper/](../paper/paper_ledger.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
