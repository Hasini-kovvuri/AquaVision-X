# Activity Log (append-only)

Timestamped record of every agent action and message. **Never edit past entries**; corrections are new entries that reference the earlier one. Times are local (IST). "time NR" = time not recorded.

| # | Date / time | Actor | Action | Links |
|---|---|---|---|---|
| ACT-001 | 2026-12-17, time NR | user (via orchestrator) | Decided: RUOD only, no DUO, no cross-dataset evaluation | [DEC-001](decisions.md#dec-001) |
| ACT-002 | 2026-12-17, time NR | user (via orchestrator) | Decided: all training and testing run locally on this PC | [DEC-002](decisions.md#dec-002) |
| ACT-003 | 2026-12-17, time NR | orchestrator | Edited `PROJECT_DIRECTION.md`: removed "Secondary dataset: DUO" section and both DUO reference links; added "Dataset scope (DEC-001)" section (RUOD only; generalization beyond RUOD cannot be claimed); removed "DUO evaluation" from Week 10 (§14); removed DUO checklist item from §15; recon step now says "RUOD data"; header states execution constraint (DEC-002) and dataset scope (DEC-001). Uncommitted at time of logging. | [DEC-001](decisions.md#dec-001), [DEC-002](decisions.md#dec-002), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md) |
| ACT-004 | 2026-12-17, time NR | orchestrator | Edited `CLAUDE.md`: added scope-decisions line linking DEC-001 and DEC-002 (no DUO mentions existed). | [DEC-001](decisions.md#dec-001), [DEC-002](decisions.md#dec-002), [CLAUDE.md](../../CLAUDE.md) |
| ACT-005 | 2026-12-17, time NR | orchestrator | Edited `.claude/agents/development.md`: recon item "RUOD and DUO present?" → "RUOD present?". | [DEC-001](decisions.md#dec-001), [development.md](../../.claude/agents/development.md) |
| ACT-006 | 2026-12-17, time NR | orchestrator | Edited `.claude/agents/research.md`: cross-dataset generalisation requirement replaced with RUOD-only scope. | [DEC-001](decisions.md#dec-001), [research.md](../../.claude/agents/research.md) |
| ACT-007 | 2026-12-17, time NR | orchestrator | Edited `.claude/agents/testing.md`: description no longer mentions DUO; L6 is now "Ablation" on RUOD only; DUO validation item removed. | [DEC-001](decisions.md#dec-001), [testing.md](../../.claude/agents/testing.md) |
| ACT-008 | 2026-12-17, time NR | orchestrator | Edited `.claude/agents/tracking.md`: G7 now "Ablations and efficiency benchmarks done". | [DEC-001](decisions.md#dec-001), [tracking.md](../../.claude/agents/tracking.md) |
| ACT-009 | 2026-12-17 03:29 | tracking | Created `docs/comms/` (4 inboxes, broadcast, threads/README) and `docs/tracking/` (status, experiments, registry header, decisions, risks, approvals, activity_log, traceability, loops, targets_vs_results, tech_inventory, comms_index, weekly/, reports/). | [status.md](status.md), [comms_index.md](comms_index.md) |
| ACT-010 | 2026-12-17 03:29 | tracking | Logged DEC-001 and DEC-002; cross-referenced in approvals (scope decisions, not action approvals). | [DEC-001](decisions.md#dec-001), [DEC-002](decisions.md#dec-002), [approvals.md](approvals.md) |
| ACT-011 | 2026-12-17 03:29 | tracking | Seeded risk register RISK-001…RISK-004 (agent §6) and RISK-005 (accepted, from DEC-001); linked RISK-003 to DEC-002. | [risks.md](risks.md) |
| ACT-012 | 2026-12-17 03:29 | tracking | Posted MSG-001 (FYI, DEC-001/DEC-002) to broadcast, copied to tracking inbox; opened and closed THR-001. | [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md) |
| ACT-013 | 2026-12-17 03:29 | tracking | Read-only check: `git status` shows the six orchestrator-edited files as modified and uncommitted; last commit `03ac212` "Initial agent setup". | [tech_inventory.md](tech_inventory.md) |
| ACT-014 | 2026-12-17 03:29 | tracking | Read-only check: no remaining "DUO" references in PROJECT_DIRECTION.md, CLAUDE.md or `.claude/agents/*.md`; only RUOD-only / no-cross-dataset wording remains. Consistent with ACT-003…ACT-008. | [DEC-001](decisions.md#dec-001) |

## Links
- Depends on: all inboxes ([tracking](../comms/inbox/tracking.md)), [broadcast.md](../comms/broadcast.md), orchestrator reports
- Used by: [traceability.md](traceability.md), [loops.md](loops.md), [reports/](reports/README.md), [weekly/](weekly/README.md)
