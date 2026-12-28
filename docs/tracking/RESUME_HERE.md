# RESUME HERE (autonomous Phase 1 run)

Maintained by the orchestrator after every completed step of the user's AUTONOMOUS RUN instruction of 2026-12-18 (this revision written by Tracking on the orchestrator's request, 2026-12-18). If the session was paused or hit a usage limit: read this file first, then continue from **Next step**.

<a id="gpu-phase"></a>
## CURRENT: training phase (user instruction, 2026-12-28) — read this first
Machine: college DGX server (one NVIDIA B200, shared). Setup: `source scripts/gpu_env.sh` from the repo root ([CLAUDE.md §8 "GPU server"](../../CLAUDE.md)). The sections below this one are Phase 1 history.

**Full training is PRE-APPROVED for the plan in [DEC-024](decisions.md#dec-024)** (100 epochs, batch 32, validation split only, at most ~55 GB in total since [DEC-025](decisions.md#dec-025), if other users still have room). Ask the user only before: deleting data, pushing to GitHub, anything outside the repo folder. Never touch other users' processes. **No test-split evaluation.**

**Pushing:** ask the user before each push (user, 2026-12-28: a push after each completed run is fine, but ask first). Git credentials are cached until about 14:00 on 2026-12-29. Last verified push: GitHub == local == `37ad4dc` (2026-12-28 14:28 IST).

### RESUME WAVE 1 (also after a crash or idle shutdown, [RISK-016](risks.md#risk-016))
```bash
source scripts/gpu_env.sh; git status --short      # commit pending record edits; runs wait for a clean tree
nvidia-smi; pgrep -u $(id -u) -af "run_queue.py|run_protocol.py"   # if anything is still running, do NOT start another queue
setsid nohup python scripts/run_queue.py --parallel 5 --max-gb 11 v0_baseline:0 v1_lacfm_dc:0 v2_dcep:0 v0_baseline:1 v0_baseline:2 >> runs/queue/queue.log 2>&1 < /dev/null &
grep -h "^\[run\]" runs/queue/*_s?.log | tail     # each run must say "resume (<epoch in the table below>/100 epochs done)"
bash runs/queue/progress.sh                        # status; runs/queue/watch.sh = background alert (update its fixed PIDs first)
```
Use `--parallel 5` only if at least 60 GB of GPU memory is free, otherwise `--parallel 3`. Finished runs are skipped. To pause again: `python scripts/stop_runs.py` (stops each run after its next save and checks the checkpoints; takes up to one epoch).

**Paused cleanly 2026-12-28 16:34 IST (user left campus). All five checkpoints load; `last.pt`, backup and `results.csv` agree:**

| Run | Epochs done (of 100) |
|---|---|
| `v0_baseline_s0` | **54** |
| `v1_lacfm_dc_s0` | **52** |
| `v2_dcep_s0` | **51** |
| `v0_baseline_s1` | **17** |
| `v0_baseline_s2` | **17** |

### State
| Step | State |
|---|---|
| Environment, RUOD checksums and split hashes, trials | DONE ([TR-010](../test_reports/TR-010.md)) |
| L1 + L2 + quick smoke, BUG-010 fix, crash rehearsal | DONE ([TR-011](../test_reports/TR-011.md)) |
| Epochs / batch, plan, V4 selection rule | DONE ([DEC-024](decisions.md#dec-024)) |
| Wave 1 (5 runs) | **PAUSED** at the epochs above; resume with the command above ([DEC-024](decisions.md#dec-024), [DEC-025](decisions.md#dec-025)). At five parallel runs the total was 55.8 GB, accepted by the user on 2026-12-28 |
| **Loop B for V1** (user instruction) | START when `runs/train/v1_lacfm_dc_s0/avx_val_last.json` exists: explain the cause of the latency miss (+16.8% / +16.5% on the laptop, limit +15%, [TR-012](../test_reports/TR-012.md)) and give the user the options, lighter variant or drop, with trade-offs. **The user decides.** Do not change the target |
| Choose V4's modules with the rule in DEC-024 | after Wave 1 **and** the user's Loop B decision; LACFM-DC as designed is excluded |
| Wave 2 (V4 seeds 0, 1, 2; V4 with degradation zeroed, seed 0) | after the choice; CABW is off, so existing configs apply: both modules = `v2_dcep` / `v2u_dcep_uncond`; LACFM-DC only = `v1_lacfm_dc` / `v1u_lacfm_dc_uncond`; DC-EP only = `v2c_v0base_dcep` / `v2cu_v0base_dcep_uncond`; none = ask the user |

### Finished runs
<!-- runs:start -->
None yet.
<!-- runs:end -->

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
| 6 | Final regression on a clean commit per the DEC-019 case rule — **Case A applied**: L1+L2 + quick smoke on all 11 configs (`data/processed/ruod_quick/`); push; verify GitHub == local | **DONE** — [TR-006](../test_reports/TR-006.md) PASS at `e7f2a29` (L1 198 + L2 178 = 376/376; quick smoke 11/11 exit 0, manifests dirty=false, remap 847/898); Case A evidence: `git diff --name-only 95fdb01 HEAD -- models training configs` empty at `aa8002a`, `e7f2a29` (Testing) and `a23878d` (Tracking); filed in `a23878d`; pushed, GitHub == local == `a23878d` (orchestrator-verified) |
| 7 | FINAL_PHASE1_REPORT.md (+ PDF in handover/for_guide/), stating the DEC-019 case; commit, push | **DONE** — report committed: [RPT-004 / FINAL_PHASE1_REPORT.md](reports/FINAL_PHASE1_REPORT.md) (states Case A with the diff evidence); PDF `handover/for_guide/FINAL_PHASE1_REPORT.pdf` (7 pages) in `987d726`; pushed, GitHub == local (orchestrator-verified) |

## Last completed step
**2026-12-18 L0 dataset validation complete (user request: "run the 5 missing L0 dataset checks … File the result as a TR and update the L0 PASS line. Commit and push."):** [TR-009](../test_reports/TR-009.md) **PASS** (Testing; run at `3af5ac2`, `git.dirty=false`, exit 0): 14,000/14,000 images decode; 74,904 label lines, 0 violations; per-class long-tail table (max/min 4.95 overall, 7.14 on val); 0 exact / 0 near train–val pairs (split unchanged). Item 5: RUOD source/licence record in `data/README.md` (`a574e82`) and `docs/research/dataset_source_record.md` (`61b2c85`): **licence unconfirmed** ([RISK-015](risks.md#risk-015), Low). TR-003 annotated [#l0-complete](../test_reports/TR-003.md#l0-complete) (L0 PASS, complete); TR-008 MSG-061 link fixed. **G1 Data PASSED (complete).** Recorded by Tracking (status, risks, tech_inventory, paper TAB-12, RPT-004 addendum; [MSG-067](../comms/broadcast.md#msg-067)). Commits `61b2c85`, `a574e82`, `3af5ac2`, `2762c0e` + the Tracking records commit; **not yet pushed at the time of writing — the orchestrator pushes, verifies GitHub == local and records the hash under Next step.** DEC-019 Case A still holds (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `2762c0e`); nothing under `models/`, `training/`, `configs/` or `scripts/` changed.
Before that, **2026-12-18 records clean-up (user-approved task):** IF-018 fixed (`0d31f58`) and re-tested ([TR-008](../test_reports/TR-008.md) PASS, filed `054973b`); IF-016 closed by the [TR-003 L0 sign-off](../test_reports/TR-003.md#l0-signoff) (scoped PASS); user decisions [DEC-021](decisions.md#dec-021) (`.claude/settings.json` WSL allow-rules approved, user-added) and [DEC-022](decisions.md#dec-022) (MSG-017 §3: V2+ code provisional until V1 results; targets frozen before each version's training) logged; stale records (status, risks, inbox statuses, RPT-004) brought up to date by Tracking. Last code/test commit verified by Tracking: `054973b`; DEC-019 Case A still holds (`git diff --name-only 95fdb01 HEAD -- models training configs` empty).
*(Earlier: step 7, the final Phase 1 report [RPT-004](reports/FINAL_PHASE1_REPORT.md) and its PDF committed and pushed; step 6 [TR-006](../test_reports/TR-006.md) PASS (`e7f2a29`, filed `a23878d`), DEC-019 Case A.)*

## Post-run updates (2026-12-18, after the work queue)
- **DEC-018 ACCEPTED by the user** → BUG-008 closed unconditionally ([decisions.md](decisions.md#dec-018-accepted), [MSG-056](../comms/broadcast.md#msg-056)).
- **DEC-020 REJECTED by the user** ("Fix now") → CABW end-to-end test `tests/test_cabw_e2e.py` (`e8b0c1b`, temporary config copies, no `models/`/`training/`/`configs/` change) → **[TR-007](../test_reports/TR-007.md) PASS** (filed `2c70be4`): V3/V4 at warm-up 0 → 10/10 class weights ≠ 1; V0–V2 no CABW log; L1+L2 377 passed. No bug, no Loop A, no full L3 rerun; **DEC-019 Case A still holds**. RISK-013 reduced to CABW's accuracy effect (needs L4).
- Wording follow-ups done (`637d3df`, `2c70be4`): README_TRAINING §G4.2/§G6, RESEARCH_SUMMARY v1.3, architecture_research v0.3.3, TR-003 addendum. RPT-004 body updated by Tracking (original wording in its Addenda); PDF rebuilt and pushed in `e46ed43` (orchestrator).
- **IF-018 / IF-016 / DEC-021 / DEC-022 (2026-12-18):** see Last completed step. No file under `models/`, `training/` or `configs/` changed.

## Next step
**Update 2026-12-18 (Tracking, after the read-only Phase 1 gate status check):** latest orchestrator-verified hash = **`780f849`** (`780f849c556e46a541468a7160259e8a86724279`; HEAD == origin/main at the start of this records task). Commits after `023b105`: `3440ae9`, `aa6215e`, `780f849` (records only) and **`6e08dff` (not records-only: Development changed `scripts/download_ruod.py`, docstring text only, outside `models/`/`training/`/`configs/`; `py_compile` exit 0; no test references the script; DEC-019 Case A unaffected, `git diff --name-only 95fdb01 HEAD -- models training configs` empty at `780f849`)**. Correction: the note below "(this hash note is a records-only commit on top …)" was true for `3440ae9`/`aa6215e`, but the commits on top of `023b105` were not all records-only (`6e08dff`). Later commits (this records fix and the PDF rebuild) are records/PDF-only and are verified by the orchestrator, which records the new hash here. **Done 2026-12-18 (orchestrator):** records fix `ae90324` and FINAL_PHASE1_REPORT PDF rebuild (11 pp) `07c77bd` pushed; verified HEAD == origin/main == `git ls-remote` == `07c77bdbd8b43705a73bf421dc4c67ce320b33c1`. This hash note is a records-only commit on top, pushed and verified the same way. Still: **nothing is outstanding in Phase 1.**

*(Previous text follows.)* ~~Orchestrator: push the L0 commits and record the verified hash here~~ **Done 2026-12-18 (orchestrator):** guide PDFs FINAL_PHASE1_REPORT (11 pp), TR-003 (8 pp) and new TR-009 (4 pp) rebuilt in `023b105`; `61b2c85`, `a574e82`, `3af5ac2`, `2762c0e`, `60dbc47`, `023b105` pushed; verified HEAD == origin/main == `git ls-remote` == `023b1054f3a836a244a37d8bf45750a7bb52fa04` (this hash note is a records-only commit on top, pushed and verified the same way). **Nothing is outstanding in Phase 1** (the `download_ruod.py` docstring item was closed in `6e08dff` on 2026-12-18; nothing awaits the user). *(Previous text follows.)* **None outstanding in Phase 1.** *(Done 2026-12-18, orchestrator: guide PDFs FINAL_PHASE1_REPORT (9 pp) and TR-003 (8 pp) rebuilt and committed in `5b919e7`; `0d31f58`, `054973b`, `c0323c8`, `5b919e7` pushed; verified HEAD == origin/main == `git ls-remote` == `5b919e7f37db69e49d4d8f527c2fd677ddfbba01`. This hash note is a records-only commit on top, pushed and verified the same way.)* **Next phase: the external (campus) GPU trainer** (README_TRAINING: `check_gpu_env.py` → data prep → epochs/batch DEC-017 → wave 1 V0, V1, V1-u × 3 seeds → results template → Loop B vs the frozen TGTs → test evaluation once per version). **No user review is pending.**

## Open issues
- **CLOSED 2026-12-18:** user go-ahead given; docstring fixed by Development in `6e08dff` ([MSG-068](../comms/inbox/tracking.md#msg-068)); `py_compile` exit 0; no test references the script. *(Was:)* ~~Open, low priority, awaiting the user's go-ahead (2026-12-18):~~ `scripts/download_ruod.py` line 17 docstring "Status: written, not executed (RISK-006)" is out of date (download done 2026-12-17). Development fixes it only after the user says so ([status.md](status.md#oi-download-docstring)). Not gate-blocking; outside `models/`/`training/`/`configs/`.
- **RUOD licence unconfirmed** ([RISK-015](risks.md#risk-015), Low): do not redistribute RUOD (including any Kaggle dataset upload or a copy for the trainer); the trainer downloads from the official links. Reconsider before Kaggle resumes.
- **Process rule ([IF-019](status.md#if-019)):** do not edit tracked files while any test or check run is in progress (applies to every test run, not only L3).
- **No open user reviews. No open BUG** except BUG-003/BUG-004 (DEFERRED, Kaggle fallback only).
- **Closed 2026-12-18:** IF-018 (stale `export_onnx.py` label; fix `0d31f58`, [TR-008](../test_reports/TR-008.md) PASS); IF-016 (G1 L0 sign-off, scoped; items not covered listed in [status.md](status.md#if-016)); `wsl` allow-list ([DEC-021](decisions.md#dec-021)); MSG-017 §3 version gating ([DEC-022](decisions.md#dec-022)).
- **Open for the next phase (not Phase 1 items):** epochs/batch (DEC-017), campus GPU specification, I-5 prior-work search (GAP-005), RISK-007 institutional access.
- **DEC-020 — RESOLVED 2026-12-18: REJECTED by the user** → [TR-007](../test_reports/TR-007.md) PASS (see Post-run updates). The predicted Case B did not happen: the test used temporary config copies.
- ~~**Low-priority flag [IF-018](status.md#if-018):** `scripts/export_onnx.py` lines 54/56 still label the parity rule "DEC-018 (agent decision, needs user review)"; fix with the next approved code change (needs a re-test).~~ **CLOSED 2026-12-18** (`0d31f58`, TR-008 PASS).
- **DEC-018 — RESOLVED 2026-12-18: ACCEPTED by the user** ("Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)"). ONNX parity rule for trained checkpoints / REC-006 V4-AC2 = `allclose(rtol=1e-3, atol=1e-5)` vs the BN-fused model is user-approved; **BUG-008 closed unconditionally**; no re-run needed ([decisions.md](decisions.md#dec-018-accepted), [MSG-056](../comms/broadcast.md#msg-056)). Wording follow-ups: all done (MSG-057, MSG-058, MSG-059).
- **Step-6 case rule** (DEC-019): **Case A applied** (TR-006; re-checked by Tracking at `a23878d`). Resolved.
- **I-5 (RUOD leakage audit)** stays a CANDIDATE contribution until Research's fuller prior-work search ([GAP-005](../research/research_gap_analysis.md#gap-005)); not a Phase 1 gate item.
- ~~G1 Data: TR-003 has the evidence but no explicit "L0 PASS" line ([IF-016](status.md#if-016)); not gate-blocking.~~ **CLOSED 2026-12-18:** "L0 dataset validation: PASS" (scoped) in [TR-003 #l0-signoff](../test_reports/TR-003.md#l0-signoff); **completed the same day by [TR-009](../test_reports/TR-009.md)** (no scope restriction left).
- Run commands only via `bash scripts/wsl.sh ...` (CLAUDE.md §8). Never edit tracked files while Testing's L3 runs (manifests record git.dirty).

## Links
- Depends on: [status.md](status.md#work-queue), [TR-006](../test_reports/TR-006.md), [RPT-004](reports/FINAL_PHASE1_REPORT.md), [decisions.md](decisions.md) ([DEC-019](decisions.md#dec-019)), [targets_vs_results.md](targets_vs_results.md#frz-001-a2), [TR-003](../test_reports/TR-003.md), [TR-004](../test_reports/TR-004.md), [TR-005](../test_reports/TR-005.md), [MSG-052](../comms/inbox/tracking.md#msg-052), [TR-007](../test_reports/TR-007.md), [DEC-020](decisions.md#dec-020-rejected), [MSG-060](../comms/broadcast.md#msg-060), [TR-008](../test_reports/TR-008.md), [DEC-021](decisions.md#dec-021), [DEC-022](decisions.md#dec-022), [MSG-063](../comms/broadcast.md#msg-063), [TR-009](../test_reports/TR-009.md), [RISK-015](risks.md#risk-015), [MSG-066](../comms/inbox/tracking.md#msg-066), [MSG-067](../comms/broadcast.md#msg-067)
- Used by: orchestrator (session resume), all agents
