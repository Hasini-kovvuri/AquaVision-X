# AquaVision-X Status — 2026-12-17
**Current phase / gate:** **Handover build ([DEC-004](decisions.md#dec-004)), Stage 3 (testing) starting for V0–V4.** Stage 1 closed and TGT-V0…V4 FROZEN ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)). Stage 2 code committed in `cf6ad52`; later fixes uncommitted. Python now available via WSL2 ([RISK-006](risks.md#risk-006) CLOSED).  **Week (of 12):** 1

Scope: RUOD only ([DEC-001](decisions.md#dec-001)). Deliverable: a tested codebase + training handover package; every version must export to ONNX ([DEC-004](decisions.md#dec-004)). Standing approvals: [DEC-003](decisions.md#dec-003).

## Active tasks
| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-001"></a>TASK-001 | research | DONE (Stage 1). Open follow-ups: albumentations ruling ([MSG-019](../comms/inbox/tracking.md#msg-019-copy)), GAP mapping ([MSG-013](../comms/inbox/research.md#msg-013), low priority), unread leads ([RISK-007](risks.md#risk-007)) | [MSG-018](../comms/inbox/tracking.md#msg-018-copy) |
| <a id="task-004"></a>TASK-004 | development | DONE: V0–V4 code + handover package (`cf6ad52`, [HO-002](../handoffs/HO-002_v0_v4_implementation.md)); D5 refusal and requirements pins done, **uncommitted**. Sanity check only (not a TR): V0 2,461,861 params; V1/V1-u 2,607,747 | [MSG-017](../comms/inbox/tracking.md#msg-017), [MSG-021](../comms/inbox/tracking.md#msg-021) |
| <a id="task-005"></a>TASK-005 | testing | **RUNNING:** L1 + L2 tests and ONNX export checks for V0, V1, V1u, V2, V2u, V2c, V2cu, V4. No results yet | [MSG-020](../comms/inbox/tracking.md#msg-020-copy) |
| <a id="task-007"></a>TASK-007 | orchestrator | **RUNNING:** RUOD join + extraction into `data/raw/ruod/` (`scripts/download_ruod.py`). Download complete, sizes match, SHA256 recorded | [tech_inventory.md](tech_inventory.md) |
| <a id="task-008"></a>TASK-008 | development / testing | PENDING (after extraction): `prepare_ruod.py` (dHash split) → `make_sample.py` (≤ 200 train/val images) → L3 smoke (V1 and V3 configs, CPU, 1 epoch) | — |

## Blocked
- **`wsl` allow-list in `.claude/settings.json`:** the auto-mode classifier denied the edit (agent editing its own permissions). Who must act: **the user**. wsl commands still run under auto mode meanwhile.
- **L3 smoke, G1:** waiting on extraction (not a defect).
- **L4, Loop B, final test evaluation:** DEFERRED to the external GPU trainer ([DEC-004](decisions.md#dec-004)).

## Awaiting user decision
1. **settings.json `wsl` allow-list** — make or approve the edit yourself.
2. **albumentations** ([RISK-011](risks.md#risk-011)) — exclude or pin 2.0.4; Research ruling pending; a DEC is needed if it changes the frozen recipe. Must be settled before V0 seed 0.
3. **Commit** the uncommitted work (D5 refusal, requirements pins, README, env_info, checksums, `tests/`, .gitignore). Nothing committed this session.
4. **OneDrive** ([RISK-010](risks.md#risk-010)) — optionally exclude `.venv-linux/` and `data/` (~1 GB + ~11 GB) from sync.
5. Still open from before: epochs/batch 300 / 32 ([RISK-009](risks.md#risk-009)); AGPL objection ([RISK-008](risks.md#risk-008)); institutional access for the unread leads ([RISK-007](risks.md#risk-007)); which instruction governs V2+ code before V1 close ([MSG-017](../comms/inbox/tracking.md#msg-017) §3; configs are GATED meanwhile).

## Recently completed
- 2026-12-17: WSL2 Ubuntu 26.04.1 (user); uv 0.13.17, Python 3.11.18, `.venv-linux`, CPU torch 2.2.2 / torchvision 0.17.2; import check passed; `.tools/` deleted on the user's instruction ([RISK-006](risks.md#risk-006) closed).
- 2026-12-17: RUOD download complete under [APR-002](approvals.md#apr-002); SHA256 in `configs/data/ruod_checksums.json` (no published values to compare).
- 2026-12-17: Development D5 refusal, `huggingface-hub==0.23.2` / `protobuf==7.37.0` pins, glibc workaround documented ([MSG-021](../comms/inbox/tracking.md#msg-021)). Research rulings D1–D6 ([MSG-018](../comms/inbox/tracking.md#msg-018-copy)).
- 2026-12-17 06:52: `cf6ad52` Stage 2 code + handover package; 06:39 `f8cc676` Stage 1 close.

## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date inconsistency.** [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [DEC-001](decisions.md#dec-001)/[DEC-002](decisions.md#dec-002) and ACT-001 to ACT-014 are stamped 2026-12-17, but the system date is 2026-12-16. Still awaiting orchestrator/user confirmation.
<a id="if-002"></a>
- **IF-002 (medium): TGT-V1/V2 frozen before Research's stated precondition was met.** Research wrote that the two unresolved leads "must be read before the TGT-V1 freeze" ([MSG-009](../comms/inbox/tracking.md#msg-009) §1; [TGT-V1](../research/performance_targets.md#tgt-v1) uncertainty (d)). The orchestrator froze anyway under DEC-004 and recorded the leads as [RISK-007](risks.md#risk-007). Not a results-integrity breach, because no result exists. **Rule going forward:** if a lead is a MATCH, TGT-V1/V2 change only through a new user DEC, made **before** any V1/V2 training.
<a id="if-003"></a>
- **IF-003 (low): missing copies.** Development's [MSG-006](../comms/inbox/research.md#msg-006) (to research) and [MSG-007](../comms/inbox/testing.md#msg-007) (to testing) were not copied to the tracking inbox (CLAUDE.md §3). Both are summarised in [MSG-008](../comms/inbox/tracking.md#msg-008). Tracking read the originals and logged them (ACT-046). Development has been reminded ([MSG-012](../comms/inbox/development.md#msg-012)).
<a id="if-004"></a>
- **IF-004 (note): lane exception.** On the orchestrator's instruction, Tracking edited two files outside `docs/tracking/`. In `PROJECT_DIRECTION.md` §8/§9/§11 it applied the version map; old text is kept struck through, and each edit is marked "(DEC-003 rule, option C)". In `docs/research/performance_targets.md` it changed only the freeze markers; the pre-freeze banner is quoted. Research has been informed ([MSG-013](../comms/inbox/research.md#msg-013)).
- <a id="if-005"></a>**IF-005 (low): stale board.** Commits `f8cc676`/`cf6ad52` and MSG-017/MSG-018 were not in the activity log until today (now ACT-057…059, retroactive).
- No AquaVision-X metric exists. The parameter counts above are a Development sanity check, not a TR. No L1–L3 or ONNX result may be reported until Testing files a TR.
- Watch: `performance_targets.md` SHA256 must still equal FRZ-001 (Research reports no edit; re-check at G-A).

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED (static); environment now available for execution checks | [HO-001](../handoffs/HO-001_reconnaissance.md), [tech_inventory.md](tech_inventory.md) |
| G2.5 Novelty (V1–V2) | PASSED by rule ([APR-007](approvals.md#apr-007)); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| G-TGT V0–V4 | PASSED 2026-12-16 | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| G1 Data | NOT PASSED: download verified; extraction running; validation not run | [tech_inventory.md](tech_inventory.md) |
| G-A (L1–L3 + ONNX), all versions | IN PROGRESS (L1/L2/ONNX running; L3 pending data) | TR not yet filed |
| L4 / Loop B / G-Close | DEFERRED ([DEC-004](decisions.md#dec-004)) | [loops.md](loops.md#loop-b) |

## Next 3 actions
1. Testing finishes L1/L2/ONNX and files a TR; any failure opens Loop A (Tracking records it).
2. After extraction: prepare_ruod → make_sample → L3 smoke; G1 check.
3. User: allow-list, albumentations, commit, OneDrive (above).

## Links
- Depends on: [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
