# Loop Records

- **LOOP-V#-A#** — Defect loop (Loop A): BUG → FIX → full L1–L3 retest. **Cap: 5 cycles on the same bug**, then APPROVAL-NEEDED to the orchestrator.
- **LOOP-V#-B#** — Performance loop (Loop B): GAPR → RCA → action → result, validation split only. **Cap: 3 iterations per version**, then the user chooses: accept negative result / revise design / drop module.

## Loop A
| Loop ID | Bug | Fix (commit) | Retest TR | Result | Count vs cap |
|---|---|---|---|---|---|
| <a id="loop-v0-a1"></a>LOOP-V0-A1 (cycle 1) | [BUG-001](../comms/inbox/development.md#bug-001) ([MSG-022](../comms/inbox/development.md#msg-022), found in [TR-001](../test_reports/TR-001.md): 241 tests, 222 pass / 5 fail / 14 err, all 19 from BUG-001; BLOCKER, affects all versions) | [FIX-001](../comms/inbox/testing.md#fix-001) ([MSG-026](../comms/inbox/testing.md#msg-026)): code `6c364be`, message `6b82802`; spec per [DEC-005](decisions.md#dec-005) | [TR-002](../test_reports/TR-002.md) (commit `c7419b5`, tested `6b82802`) | **PASS (L1+L2):** 244/244 (L1 87/87, L2 157/157), log `runs/tests/pytest_loopA1.log`; 15 test assertions moved from the superseded 6-key rule to DEC-005, 3 tests added ([MSG-028](../comms/inbox/tracking.md#msg-028)). **BUG-001 CLOSED.** No new BUG | 1 of 5 |
| <a id="loop-v0-a2"></a>LOOP-V0-A2 (cycle 0, opened 2026-12-17 13:35) | BUG-002 (id assigned by Testing; report being filed). L3 smoke `v0_baseline` exit 1 after 845 s: `training/metrics_io.py:78` `yolo.info(detailed=False, verbose=False)` returned `None` → `TypeError` after the 1-epoch train + val finished (`runs/tests/l3/v0_baseline.log`). Shared post-training evaluation path: likely affects **all versions** (recorded under V0 because V0 is where it was found; not yet verified for V1–V4) | pending (Development) | pending: BUG-002 regression test + full L1+L2+L3 regression (11 configs, resume, ONNX) → TR-003 | OPEN — blocks the [DEC-011](decisions.md#dec-011) gate | 0 of 5 |

<a id="loop-v0-a1-detail"></a>
### LOOP-V0-A1 detail
- **Bug:** [BUG-001](../comms/inbox/development.md#bug-001), filed 2026-12-17 08:10 by Testing. COCO remap fails for every nc = 10 model: Detect's cls-branch width c3 depends on nc, so 51 tensors mismatch, not 6.
- **Spec question → user decision:** [MSG-024](../comms/inbox/tracking.md#msg-024) item 3 → [DEC-005](decisions.md#dec-005) (2026-12-17).
- **Fix:** [FIX-001](../comms/inbox/testing.md#fix-001), Development, commits `6c364be` (code, 10:04) and `6b82802` (message, 10:05). Counts COCO → V0 nc = 10: loaded 847 / 898, skipped 51 (`runs/tests/fix001_remap_v0.json`).
- **Retest:** [TR-002](../test_reports/TR-002.md), Testing, commit `c7419b5` (10:20): independent mismatch check (51 = the DEC-005 set) + full L1+L2 regression 244/244. Test changes were assertion updates to the superseded rule; tolerance 1e-5 kept, nothing weakened (per TR-002).
- **Pushed:** `c7419b5` is on `origin/main` (origin now at `20feb5c`, checked by Tracking 2026-12-17).
- **Pending:** the Loop A rule is "re-run **all** of L1–L3". **L3 has not run** in this cycle: the smoke sample is blocked by the 008431 EXIF issue until [DEC-006](decisions.md#dec-006) is implemented and verified. The loop is closed for BUG-001 at L1+L2; G-A for V0 is **not** passed until L3 passes. A failure at L3 traced to the remap would reopen BUG-001 as cycle 2.
- **Cycle count:** 1 of 5. No escalation needed.

<a id="loop-v0-a2-detail"></a>
### LOOP-V0-A2 detail
- **Context (2026-12-17):** the user ordered Loop A on BUG-002 until fixed, plus a regression test, then any further defect through Loop A until every test passes ([DEC-011](decisions.md#dec-011)).
- **Evidence so far:** `runs/tests/l3/exit_codes.tsv` (`v0_baseline 1 845 2026-12-17T07:54:52+00:00`), tail of `runs/tests/l3/v0_baseline.log` (traceback ends at `training/metrics_io.py:78`, `evaluate_weights`, called from `training/train.py:155`). Root cause not yet analysed (Development).
- **Rounds:** none yet. Each round (BUG → FIX commit → full L1–L3 retest) is logged here as cycle n of 5; at 5 cycles Tracking posts APPROVAL-NEEDED to the orchestrator.
- **Note:** the 1-epoch smoke metrics in the log are smoke outputs only and are not results.

## Loop B

**DEFERRED per [DEC-004](decisions.md#dec-004) (2026-12-16 20:57 IST).** No full training on this PC, so no L4 validation results exist to compare against targets. Loop B starts for a version only when the external GPU trainer returns that version's filled results template (logs + metrics), compared against the TGT frozen before handover. Cap (3 iterations per version) unchanged.

| Loop ID | GAPR | RCA | Classification | Action | Result | Count vs cap |
|---|---|---|---|---|---|---|

None yet (deferred).

## Links
- Depends on: [CLAUDE.md §2](../../CLAUDE.md), [DEC-004](decisions.md#dec-004), [DEC-005](decisions.md#dec-005), [DEC-011](decisions.md#dec-011), `runs/tests/l3/` (BUG-002), Testing BUG/GAPR reports ([BUG-001](../comms/inbox/development.md#bug-001), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)), Research RCA (none yet), Development FIX messages ([FIX-001](../comms/inbox/testing.md#fix-001))
- Used by: [traceability.md](traceability.md), [status.md](status.md), [reports/](reports/README.md)
