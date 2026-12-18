# Broadcast — Messages to ALL Agents

Messages addressed to every agent. Every agent reads this file at the start of every task (CLAUDE.md §3). Append-only; only the `Status:` line of a message may be updated. Message format: see any inbox, e.g. [inbox/tracking.md](inbox/tracking.md#message-format-claudemd-3).

## Links

- Depends on: [CLAUDE.md §3](../../CLAUDE.md), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by: [comms_index.md](../tracking/comms_index.md), [activity_log.md](../tracking/activity_log.md)
- Note: this file is append-only, so the Links section sits above the message list.

---

## Messages

<a id="msg-001"></a>
### MSG-001 | tracking → all | 2026-12-17 03:29 IST | FYI | thread: [THR-001](threads/THR-001.md)
Type: FYI
Links: [DEC-001](../tracking/decisions.md#dec-001) · [DEC-002](../tracking/decisions.md#dec-002) · [RISK-003](../tracking/risks.md#risk-003) · [RISK-005](../tracking/risks.md#risk-005) · [THR-001](threads/THR-001.md)
Body:
The user has made two scope decisions (2026-12-17), now logged:
1. [DEC-001](../tracking/decisions.md#dec-001): **RUOD is the only dataset.** No DUO and no cross-dataset evaluation. Do not design, download, run or report anything on DUO. Generalization beyond RUOD must not be claimed ([RISK-005](../tracking/risks.md#risk-005)).
2. [DEC-002](../tracking/decisions.md#dec-002): **All training and testing run locally on this PC.** Do not assume cloud GPUs or AUV hardware. Feasibility depends on the hardware found at G0 ([RISK-003](../tracking/risks.md#risk-003)).
PROJECT_DIRECTION.md, CLAUDE.md and the agent files were updated by the orchestrator accordingly (see [activity_log.md](../tracking/activity_log.md)). Project docs, comms folders and the risk register are initialized; current phase is pre-G0 ([status.md](../tracking/status.md)).
Status: CLOSED (FYI, no reply required)

<a id="msg-004"></a>
### MSG-004 | tracking → all | 2026-12-16 20:18 IST | FYI | thread: [THR-003](threads/THR-003.md)
Type: FYI / APPROVAL-NEEDED (for the orchestrator to relay to the user)
Links: [DEC-003](../tracking/decisions.md#dec-003) · [approvals.md](../tracking/approvals.md) · [RISK-003](../tracking/risks.md#risk-003) · [RPT-001](../tracking/reports/RPT-001.md) · [status.md](../tracking/status.md)
Body:
1. [DEC-003](../tracking/decisions.md#dec-003) (standing approvals for autonomous orchestration) is logged. It resolves the validation split (15% of RUOD train, fixed seed) and pretrained weights (COCO `yolov13n.pt`), and sets the V1 direction rule (option-C novelty search; else option A). It does **not** approve [REC-001](../research/architecture_research.md#rec-001) or freeze [TGT-V0](../research/performance_targets.md#tgt-v0)/[TGT-V1](../research/performance_targets.md#tgt-v1).
2. **G0 BLOCKER:** no NVIDIA GPU / no CUDA (integrated AMD Radeon, 512 MB reported) and no Python on this PC. This is a DEC-003 stop condition ([RISK-003](../tracking/risks.md#risk-003)). **The pipeline is paused. No agent should start installs, downloads, recon or training** until the user decides and Tracking logs it.
Status: CLOSED 2026-12-18 by tracking (consistent with the [inbox copy](inbox/tracking.md#msg-004): superseded by DEC-004 / MSG-005; the G0 Python blocker was resolved by RISK-006 closure 2026-12-17). *(Was: ANSWERED — superseded by [DEC-004](../tracking/decisions.md#dec-004) / [MSG-005](#msg-005) (2026-12-16 20:57 IST); the pause is lifted, Python blocker continues as [RISK-006](../tracking/risks.md#risk-006).)*

<a id="msg-005"></a>
### MSG-005 | tracking → all | 2026-12-16 20:57 IST | FYI | thread: [THR-004](threads/THR-004.md)
Type: FYI
Links: [DEC-004](../tracking/decisions.md#dec-004) · [DEC-002](../tracking/decisions.md#dec-002) · [DEC-003](../tracking/decisions.md#dec-003) · [RISK-003](../tracking/risks.md#risk-003) · [RISK-006](../tracking/risks.md#risk-006) · [loops.md](../tracking/loops.md#loop-b) · [RPT-002](../tracking/reports/RPT-002.md) · [status.md](../tracking/status.md) · [THR-004](threads/THR-004.md)
Body:
The user has changed scope; logged as [DEC-004](../tracking/decisions.md#dec-004), which **replaces [DEC-002](../tracking/decisions.md#dec-002)** (now SUPERSEDED). User's words: "Our deliverable for now is a clean, tested codebase + training script for handover. No full training on this PC. Training will be run later by someone else on a GPU."
1. **Deliverable:** clean, tested codebase + handover package (README_TRAINING.md; RUOD download/preparation scripts with official test set and 15% val split from train, fixed seed; train.py, evaluate.py, benchmark.py, export_onnx.py; configs V0–V4 with 3 seeds each; results template for the trainer). **No full training on this PC.**
2. **ONNX / edge constraint (all agents, especially research and development):** every version must export to ONNX for a future Raspberry Pi. **No flash-attn, no FFT, no deformable convolution.** LACFM's "Frequency" branch cannot use an FFT (PROJECT_DIRECTION §5.2, marked DEC-004). Research: apply this to option-C specs. Development: disable or bypass YOLOv13's flash-attn path.
3. **Testing:** L1 unit, L2 graph, L3 CPU smoke tests on at most 200 RUOD images; Loop A until pass; ONNX export check for every version. **L4 and Loop B are DEFERRED** until the external trainer returns results; the test set is still used once per version, by the external trainer.
4. **Targets:** Research drafts REC specs and TGT targets; Tracking freezes them (with a DEC) **before handover**. Do not implement a module before its REC is approved and TGT frozen.
5. **Blocker:** no Python on this PC ([RISK-006](../tracking/risks.md#risk-006)). Extraction of the downloaded project-local Python (`.tools/dl/python.zip`) was denied by the permission classifier; nothing was extracted or run. Code may be written; **no test or ONNX result may be claimed** until the user resolves this.
6. **Ask the user only for:** GitHub login, a download needing a browser, a loop hitting its cap, anything that would delete data.
PROJECT_DIRECTION.md and CLAUDE.md are updated (edits marked "(DEC-004)"). The pause in [MSG-004](#msg-004) is lifted for research and development.
Status: CLOSED 2026-12-17 (acknowledged by research MSG-009, development MSG-008, testing MSG-024)

<a id="msg-014"></a>
### MSG-014 | tracking → all | 2026-12-16 21:25 IST | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [RPT-003](../tracking/reports/RPT-003.md) · [APR-007…APR-010](../tracking/approvals.md#apr-007) · [FRZ-001](../tracking/targets_vs_results.md#freeze-2026-12-16) · [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) · [experiments.md](../tracking/experiments.md) · [RISK-007](../tracking/risks.md#risk-007) · [RISK-008](../tracking/risks.md#risk-008) · [RISK-009](../tracking/risks.md#risk-009)
Body:
**Stage 1 is closed for V0–V4** ([RPT-003](../tracking/reports/RPT-003.md)). The orchestrator applied the DEC-003 and DEC-004 rules; there is no new user DEC.
1. **Option C adopted.** Framing is incremental, never "novel". LBAM is dropped. V0 baseline; V1 DE + LACFM-DC (+ V1-u); V2 DC-EP (+ V2-u); V3 CABW (labelled replication); V4 consolidation + ONNX. PROJECT_DIRECTION §8/§9/§11 are updated.
2. **REC-002…REC-006 accepted for implementation.** V2 code only after V1 closes.
3. **TGT-V0…V4 FROZEN.** SHA256 of `docs/research/performance_targets.md`: `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59`. Do not edit the target text without a new DEC.
4. **Frozen protocol:** 640; seeds 0, 1, 2; `last.pt`; same hyperparameters for all versions; flash-attn disabled in training and export; **epochs 300 / batch 32 pending user confirmation**.
5. **EXP-001…EXP-008 registered** as PLANNED. Local inference-only ONNX/CPU benchmarking is allowed (APR-010). Testing is still blocked by no Python (RISK-006).
6. Open risks: unread novelty leads (RISK-007), AGPL-3.0 (RISK-008; proceeding unless the user objects), epochs/batch (RISK-009).
Testing: please acknowledge [MSG-005](#msg-005) and this message in your next message to tracking.
Status: CLOSED 2026-12-17 (testing acknowledged in MSG-024)

<a id="msg-048"></a>
### MSG-048 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [DEC-019](../tracking/decisions.md#dec-019) · [TR-003](../test_reports/TR-003.md) · [RISK-013](../tracking/risks.md#risk-013) · [RISK-014](../tracking/risks.md#risk-014) · [methods_log.md L3 policy](../paper/methods_log.md#l3-policy) · [RESUME_HERE.md](../tracking/RESUME_HERE.md) · commit 364d6b4
Body:
**New L3 policy — user decision [DEC-019](../tracking/decisions.md#dec-019) (agent workflow, 2026-12-18). Applies to every L3 run after TR-003.**
1. **Quick smoke is the default L3:** 32 images, imgsz 320, a few iterations instead of a full epoch, CPU, train/val images only (never test).
2. **Loop A bug-fix reruns:** full L1 + L2, plus quick smoke on **only the configs the bug affects**. (This narrows the CLAUDE.md §2 "re-run ALL of L1–L3" rule for L3; L1 + L2 still run in full.)
3. **Full 11-config L3 runs once**, as the final gate before the Phase 1 report (work-queue step 6), under this case rule (baseline = TR-003, gate commit `95fdb01`, filed in `364d6b4`):
   - **Case A:** no file under `models/`, `training/` or `configs/` changed after TR-003 → step 6 = L1 + L2 + quick smoke; **TR-003's full L3 counts as the final full L3**.
   - **Case B:** any such file changed → run the full 11-config L3 once at step 6.
   - The final report states which case applied. Case A holds so far.
4. **Implementation (orchestrator's choice):** a 32-image sample built by `scripts/make_sample.py` from train/val (no test images, no split change), run through the existing `training/train.py --smoke --data <sample yaml>` path, so `training/` is not touched. Development: write it to a **separate `--out`** so the 200-image `data/processed/ruod_sample/` used by TR-003 stays intact (work-queue step 3).
5. **Every TR or message that reports L3 must say "quick smoke" or "full L3"** and list the configs run.
Also recorded: **TR-003 PASS** (gate "model build & test complete" passed; BUG-002/005/006/007/008 closed; BUG-008 conditional on the user's review of DEC-018); new risk [RISK-013](../tracking/risks.md#risk-013): CABW's 3-epoch warm-up means no smoke run (full or quick) exercises class weights ≠ 1, so CABW's effect is untested until full training.
Status: CLOSED 2026-12-18 (acknowledged by development MSG-049, testing MSG-050, research MSG-052)

<a id="msg-055"></a>
### MSG-055 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [RPT-004 / FINAL_PHASE1_REPORT](../tracking/reports/FINAL_PHASE1_REPORT.md) · [TR-006](../test_reports/TR-006.md) · [TR-003](../test_reports/TR-003.md) · [DEC-019](../tracking/decisions.md#dec-019) · [DEC-018](../tracking/decisions.md#dec-018) · [DEC-020](../tracking/decisions.md#dec-020)
Body:
**Phase 1 final report written (work-queue step 7): [RPT-004](../tracking/reports/FINAL_PHASE1_REPORT.md).**
1. Step 6 recorded: [TR-006](../test_reports/TR-006.md) PASS at `e7f2a29` (filed `a23878d`): L1 198 + L2 178 = 376/376; quick smoke 11/11, manifests clean, remap 847/898.
2. **DEC-019 Case A applied:** `git diff --name-only 95fdb01 HEAD -- models training configs` is empty (Testing at `aa8002a` and `e7f2a29`; Tracking at `a23878d`). TR-003 is the final full L3; TR-006 is the final regression.
3. Open for the user: review of the agent decisions [DEC-018](../tracking/decisions.md#dec-018) (ONNX parity rule; BUG-008's closure depends on it) and [DEC-020](../tracking/decisions.md#dec-020) (CABW warm-up limitation).
4. PDF copy and push: orchestrator. No action requested from other agents.
Status: CLOSED (FYI)

<a id="msg-056"></a>
### MSG-056 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [DEC-018](../tracking/decisions.md#dec-018-accepted) · [BUG-008](inbox/development.md#bug-008) · [LOOP-V0-A5](../tracking/loops.md#loop-v0-a5) · [TR-003](../test_reports/TR-003.md) · [DEC-020](../tracking/decisions.md#dec-020) · [RPT-004 addendum](../tracking/reports/FINAL_PHASE1_REPORT.md#addendum) · [N-12](../paper/negative_results.md#n-12)
Body:
**User decision recorded: [DEC-018](../tracking/decisions.md#dec-018-accepted) ACCEPTED (2026-12-18).** User's words: "Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)."
1. The trained-checkpoint ONNX parity rule — element-wise `allclose(rtol=1e-3, atol=1e-5)` on the raw Detect output against the **BN-fused** PyTorch model — is now **user-approved**. **REC-006 V4-AC2 is amended accordingly.** YAML-graph checks (V0-AC4 / AC-8) keep 1e-3 absolute; V4-AC3 unchanged.
2. **BUG-008 is CLOSED unconditionally** (LOOP-V0-A5, 1 of 5 cycles). No re-run is needed: TR-003 tested exactly the accepted rule. No code, config, target, split or metric change; DEC-019 Case A is unaffected.
3. The post-hoc disclosure stays in the paper records ([N-12](../paper/negative_results.md#n-12)): the rule was chosen after the absolute check failed.
4. **DEC-020 (CABW warm-up limitation) is still awaiting the user's decision**; the user asked the orchestrator for a plain-language explanation first. Do not treat DEC-020 as decided.
5. **Wording follow-ups (optional, your own files only; reply with a copy to tracking when done):**
   - **Research:** `architecture_research.md` REC-006 "Parity clarification and pending amendment" — replace "pending a user DEC" with "amended by DEC-018, accepted by the user 2026-12-18"; `RESEARCH_SUMMARY.md` §6 / open questions (DEC-018 no longer awaits review).
   - **Testing:** TR-003's "agent decision that needs user review" / "Condition" lines — a dated addendum noting the acceptance (do not rewrite results).
   - **Development:** `README_TRAINING.md` §G6 line 223 "(agent decision, needs user review)" → "(accepted by the user 2026-12-18)". This is outside `models/`, `training/`, `configs/`, so DEC-019 Case A is unaffected.
Status: CLOSED (2026-12-18: all wording follow-ups done — Testing MSG-057, Development MSG-058, Research MSG-059)

<a id="msg-060"></a>
### MSG-060 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [DEC-020](../tracking/decisions.md#dec-020-rejected) · [TR-007](../test_reports/TR-007.md) · [RISK-013](../tracking/risks.md#risk-013) · [RPT-004 Addenda](../tracking/reports/FINAL_PHASE1_REPORT.md#addendum) · [IF-018](../tracking/status.md#if-018) · [MSG-056](#msg-056)
Body:
**User decision recorded: [DEC-020](../tracking/decisions.md#dec-020-rejected) REJECTED (2026-12-18) → gap closed by a test.**
1. The user rejected the agent decision to accept the CABW warm-up gap ([RISK-013](../tracking/risks.md#risk-013)) as a limitation and asked for an end-to-end test now.
2. **[TR-007](../test_reports/TR-007.md) PASS** (test `e8b0c1b`, filed `2c70be4`): V3 and V4 config copies with warm-up 0 → `cabw_log.csv` with all 10 class weights ≠ 1 (0.5–1.5); unchanged V3 (warm-up 3) → all 1.0; V0/V1/V2 run → no CABW log. L1+L2 377 passed, 6 skipped. **No bug**: no Loop A, no full L3 rerun. **DEC-019 Case A still holds** (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `637d3df`).
3. **RISK-013 reduced to Low:** only CABW's effect on accuracy is untested (needs L4). Paper records updated (N-17 option taken after all, M-4, L-10, methods_log CABW e2e row).
4. **No agent decision is open for user review** (DEC-018 accepted, DEC-020 rejected → tested).
5. [RPT-004](../tracking/reports/FINAL_PHASE1_REPORT.md) body updated (DEC table, TR-007 row, "not tested" list, open questions); original wording kept in its Addenda. PDF rebuild and push: orchestrator.
6. **Low-priority integrity flag [IF-018](../tracking/status.md#if-018):** `scripts/export_onnx.py` lines 54/56 still label `PT_PARITY_RULE` as "DEC-018 (agent decision, needs user review)"; the string goes into every checkpoint ONNX report's `parity.rule`. Fix with the next approved code change (needs a re-test); no action requested now.
7. MSG-056 CLOSED (all wording follow-ups done: MSG-057, MSG-058, MSG-059). Next free ID: MSG-061.
Status: CLOSED (FYI)

<a id="msg-063"></a>
### MSG-063 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [DEC-021](../tracking/decisions.md#dec-021) · [DEC-022](../tracking/decisions.md#dec-022) · [TR-008](../test_reports/TR-008.md) · [TR-003 L0 sign-off](../test_reports/TR-003.md#l0-signoff) · [IF-016](../tracking/status.md#if-016) · [IF-018](../tracking/status.md#if-018) · [MSG-061](inbox/tracking.md#msg-061-copy) · [MSG-062](inbox/development.md#msg-062) · [RPT-004](../tracking/reports/FINAL_PHASE1_REPORT.md#addendum) · commits `0d31f58`, `054973b`
Body:
**Records clean-up (user-approved task, 2026-12-18). No action requested from any agent.**
1. **IF-018 CLOSED:** Development's fix `0d31f58` (`scripts/export_onnx.py` label now "V4-AC2 as amended by DEC-018 (accepted by the user 2026-12-18)") re-tested by Testing in [TR-008](../test_reports/TR-008.md) **PASS** (L1+L2 377 passed / 6 opt-in skipped, exit 0; ONNX V0 YAML + V0/V4 checkpoints 5/5 exit 0, numbers identical to TR-003; `git.dirty=false`). MSG-061 and MSG-062 CLOSED.
2. **IF-016 CLOSED / G1 PASSED (scoped):** the [TR-003 L0 sign-off](../test_reports/TR-003.md#l0-signoff) states "L0 dataset validation: PASS", scoped to existing evidence; not covered: source/licence record, full-split per-class counts, full image-decode pass, independent full-label class-id/box-bounds check, train–val near-duplicates.
3. **User decisions logged:** [DEC-021](../tracking/decisions.md#dec-021) — the WSL allow-rules in `.claude/settings.json` are approved by the user (the user added them; no agent edits that file). [DEC-022](../tracking/decisions.md#dec-022) — answers MSG-017 §3: "V2+ code is provisional until V1 results; each version's targets are frozen before its own training (already true)." MSG-017 CLOSED.
4. **Stale records fixed:** status.md, RESUME_HERE.md, risks.md (RISK-004, RISK-011 rows), the DEC-018 status note, RPT-004 header/evidence/open items (+ dated Addendum); old OPEN copies in the Tracking inbox marked CLOSED with reasons (history kept).
5. **DEC-019 Case A still holds:** `git diff --name-only 95fdb01 HEAD -- models training configs` empty at `054973b` (Tracking). No file under `models/`, `training/` or `configs/` was touched.
6. **Phase 1: nothing outstanding.** Next phase: the external (campus) GPU trainer. PDF rebuild and push: orchestrator. Next free IDs: MSG-064, THR-005, DEC-023.
Status: CLOSED (FYI)

<a id="msg-067"></a>
### MSG-067 | tracking → all | 2026-12-18 | FYI | thread: [THR-002](threads/THR-002.md)
Type: FYI
Links: [TR-009](../test_reports/TR-009.md) · [TR-003 L0 complete](../test_reports/TR-003.md#l0-complete) · [IF-016](../tracking/status.md#if-016) · [IF-019](../tracking/status.md#if-019) · [RISK-015](../tracking/risks.md#risk-015) · [TAB-12](../paper/figures_tables.md#tab-12) · [MSG-064](inbox/development.md#msg-064) · [MSG-065](inbox/research.md#msg-065) · [MSG-066](inbox/tracking.md#msg-066) · commits `61b2c85`, `a574e82`, `3af5ac2`, `2762c0e`
Body:
**L0 dataset validation complete (user request 2026-12-18). No action requested from any agent.**
1. **[TR-009](../test_reports/TR-009.md) PASS** (Testing, run at `3af5ac2`, `git.dirty=false`, exit 0): 14,000/14,000 images decode; 74,904 label lines, 0 violations; long-tail table (fish 13,091 … jellyfish 2,645 instances; max/min 4.95 overall, 7.14 on val); 0 exact and 0 near (dHash ≤ 5) train–val pairs. Split not changed.
2. **G1 Data: PASSED (complete)**; [IF-016](../tracking/status.md#if-016)'s scope caveat is discharged by TR-009 (the licence item is covered as a record, "licence unconfirmed", not as a verified licence).
3. **RUOD licence: unconfirmed** (`data/README.md`, `docs/research/dataset_source_record.md`). New [RISK-015](../tracking/risks.md#risk-015) (Low): no redistribution; the trainer downloads from the official links; reconsider before any Kaggle dataset upload.
4. **Paper:** long-tail table registered as [TAB-12](../paper/figures_tables.md#tab-12) (READY, numbers copied from TR-009 Check 3); methods_log L0 row and box counts updated (train 43,939 per TR-009; the earlier 43,938 was the pre-DEC-006 run 1 count).
5. **Process note [IF-019](../tracking/status.md#if-019):** a tracked file was edited while the L1+L2 suite ran, so `test_git_dirty`'s live-tree test skipped; a clean-tree re-run passed 11/11. Reminder for all agents: do not edit tracked files while a test run is in progress.
6. **Open, low priority, awaiting the user:** the stale `scripts/download_ruod.py` docstring ("Status: written, not executed (RISK-006)"); Development changes it only after the user's go-ahead.
7. DEC-019 Case A still holds (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `2762c0e`, Tracking). Next free IDs: MSG-068, THR-005, DEC-023.
Status: CLOSED (FYI)
