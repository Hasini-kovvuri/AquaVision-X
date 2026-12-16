# AquaVision-X Status — 2026-12-17
**Current phase / gate:** Pre-G0 (project setup; G0 Recon not started)          **Week (of 12):** 1 (start date taken as 2026-12-17, the first tracking entry)

Scope: RUOD only ([DEC-001](decisions.md#dec-001)); all training and testing local ([DEC-002](decisions.md#dec-002)).

## Active tasks
None yet. (TASK IDs will be issued when work is assigned.)

## Blocked
None yet.

## Awaiting user decision
- **G0 reconnaissance not yet run.** The Development recon (PROJECT_DIRECTION §16) must run and its report be reviewed by the user before environment setup or any dataset download.

## Recently completed
- 2026-12-17 — [DEC-001](decisions.md#dec-001) and [DEC-002](decisions.md#dec-002) logged; scope edits by the orchestrator recorded in [activity_log.md](activity_log.md).
- 2026-12-17 — Tracking docs, comms folders and risk register ([RISK-001](risks.md#risk-001)…[RISK-005](risks.md#risk-005)) initialized; [MSG-001](../comms/broadcast.md#msg-001) broadcast ([THR-001](../comms/threads/THR-001.md)).

## Integrity flags
None yet. (No metrics, results or claims exist in `docs/` at initialization.)

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | NOT STARTED | — |
| G1–G9 | NOT STARTED | — |

## Next 3 actions
1. Development: run the reconnaissance (PROJECT_DIRECTION §16) and report to the user (G0).
2. Research: Stage 1 for V0 and V1 using `sources/papers/` (overlap analysis for [RISK-001](risks.md#risk-001), REC, H, TGT).
3. Verify local hardware (GPU, VRAM, CUDA, RAM, disk) during recon to resolve [RISK-003](risks.md#risk-003) and fill [tech_inventory.md](tech_inventory.md).

## Links
- Depends on: [decisions.md](decisions.md), [risks.md](risks.md), [approvals.md](approvals.md), [activity_log.md](activity_log.md), [PROJECT_DIRECTION.md §8, §14](../../PROJECT_DIRECTION.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
