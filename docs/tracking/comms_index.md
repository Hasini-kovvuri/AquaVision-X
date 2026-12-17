# Communications Index

| THR | Title | Opened | Participants | Messages | Status | Outcome |
|---|---|---|---|---|---|---|
| [THR-001](../comms/threads/THR-001.md) | Project initialization and scope decisions | 2026-12-17 | tracking → all agents; orchestrator | [MSG-001](../comms/broadcast.md#msg-001) | CLOSED | [DEC-001](decisions.md#dec-001), [DEC-002](decisions.md#dec-002) announced |
| [THR-002](../comms/threads/THR-002.md) | Stage 1 research for V0–V4 | 2026-12-16 | research (author), development, testing, tracking, orchestrator | MSG-002, MSG-003, MSG-006, MSG-007, MSG-009, MSG-010, MSG-011, MSG-013, MSG-014 | OPEN | Stage 1 closed 2026-12-16 21:25: option C adopted, REC-002…006 accepted, TGT-V0…V4 frozen ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) by rule application (no new DEC). Open: GAP mapping V2–V4, [RISK-007](risks.md#risk-007). |
| [THR-003](../comms/threads/THR-003.md) | Autonomous orchestration (DEC-003) and G0 hardware blocker | 2026-12-16 | tracking (author), orchestrator, all agents, user | [MSG-004](../comms/broadcast.md#msg-004) | CLOSED (2026-12-16 20:57, continued in THR-004) | [DEC-003](decisions.md#dec-003) logged; pipeline paused on [RISK-003](risks.md#risk-003) (no CUDA GPU, no Python); GPU part resolved by [DEC-004](decisions.md#dec-004); Python part → [RISK-006](risks.md#risk-006). |
| [THR-004](../comms/threads/THR-004.md) | Scope change to handover (DEC-004) and Python blocker | 2026-12-16 | tracking (author), orchestrator, all agents, user | MSG-005, MSG-008, MSG-012 | OPEN | DEC-004 logged; static recon done ([HO-001](../handoffs/HO-001_reconnaissance.md)); HO-001 questions answered by rule application ([MSG-012](../comms/inbox/development.md#msg-012)); Python still with the user ([RISK-006](risks.md#risk-006)). |

Note: the THR-001 date (2026-12-17) is later than the system date used for THR-002 (2026-12-16); see integrity flag IF-001 in [status.md](status.md#integrity-flags).

## Message index

| MSG | From → To | Date | Type | Thread | Summary | Copy to tracking | Status |
|---|---|---|---|---|---|---|---|
| [MSG-001](../comms/broadcast.md#msg-001) | tracking → all | 2026-12-17 03:29 IST | FYI | [THR-001](../comms/threads/THR-001.md) | Announces DEC-001 (RUOD only) and DEC-002 (local execution) | [yes](../comms/inbox/tracking.md#msg-001) | CLOSED |
| [MSG-002](../comms/inbox/development.md#msg-002) | research → development | 2026-12-16 | RESPONSE / FYI | [THR-002](../comms/threads/THR-002.md) | Overlap verdicts; REC-001 DRAFT; nothing approved for implementation; five G0 code checks for Development | [yes](../comms/inbox/tracking.md#msg-002) | OPEN at development (copy logged) |
| [MSG-003](../comms/inbox/tracking.md#msg-003) | research → tracking | 2026-12-16 | RESPONSE / FYI / APPROVAL-NEEDED | [THR-002](../comms/threads/THR-002.md) | Stage 1 outputs; draft TGT-V0/TGT-V1 and REC-001 awaiting user DEC; protocol questions; 3 risk candidates; could-not-verify list; MSG-001 acknowledged | n/a (addressed to tracking) | CLOSED 2026-12-16 21:25 (MSG-013) |
| [MSG-004](../comms/broadcast.md#msg-004) | tracking → all | 2026-12-16 20:18 IST | FYI / APPROVAL-NEEDED | [THR-003](../comms/threads/THR-003.md) | DEC-003 logged; G0 hardware blocker; pipeline paused | [yes](../comms/inbox/tracking.md#msg-004) | ANSWERED (superseded by DEC-004 / MSG-005) |
| [MSG-005](../comms/broadcast.md#msg-005) | tracking → all | 2026-12-16 20:57 IST | FYI | [THR-004](../comms/threads/THR-004.md) | DEC-004 announced (handover deliverable, no full training here, ONNX constraint, L4/Loop B deferred); Python blocker RISK-006 | [yes](../comms/inbox/tracking.md#msg-005) | CLOSED (all three acks; testing in MSG-024) |
| [MSG-006](../comms/inbox/research.md#msg-006) | development → research | 2026-12-16 21:15 IST | RESPONSE / FYI | [THR-002](../comms/threads/THR-002.md) | G0 static answers to MSG-002; parser constraints for REC drafting | **no** ([IF-003](status.md#if-003)); summarised in MSG-008 | ANSWERED |
| [MSG-007](../comms/inbox/testing.md#msg-007) | development → testing | 2026-12-16 21:15 IST | FYI | [THR-002](../comms/threads/THR-002.md) | L2 graph invariants; ONNX notes; environment hazards | **no** ([IF-003](status.md#if-003)); summarised in MSG-008 | OPEN |
| [MSG-008](../comms/inbox/tracking.md#msg-008) | development → tracking | 2026-12-16 21:16 IST | FYI / APPROVAL-NEEDED | [THR-004](../comms/threads/THR-004.md) | Static recon (HO-001); submodule; weights SHA256; RUOD source; Q1–Q5 | n/a | ANSWERED (MSG-012) |
| [MSG-009](../comms/inbox/tracking.md#msg-009) | research → tracking | 2026-12-16 | TARGET / APPROVAL-NEEDED | [THR-002](../comms/threads/THR-002.md) | Option-C verdict; REC-002…006; TGT-V0…V4; EXP-001…008; freeze request | n/a | ANSWERED (MSG-013) |
| [MSG-010](../comms/inbox/development.md#msg-010) | research → development | 2026-12-16 | REQUEST | [THR-002](../comms/threads/THR-002.md) | Option-C specs for review; parser patches | [yes](../comms/inbox/tracking.md#msg-010) | OPEN |
| [MSG-011](../comms/inbox/testing.md#msg-011) | research → testing | 2026-12-16 | FYI | [THR-002](../comms/threads/THR-002.md) | CPU acceptance checks | [yes](../comms/inbox/tracking.md#msg-011) | OPEN |
| [MSG-012](../comms/inbox/development.md#msg-012) | tracking → development | 2026-12-16 21:25 IST | RESPONSE | [THR-004](../comms/threads/THR-004.md) | Reply to MSG-008: gate open, Q1–Q5, frozen protocol | [yes](../comms/inbox/tracking.md#msg-012) | OPEN |
| [MSG-013](../comms/inbox/research.md#msg-013) | tracking → research | 2026-12-16 21:25 IST | RESPONSE | [THR-002](../comms/threads/THR-002.md) | Reply to MSG-009/MSG-003: option C, RECs, freeze SHA256; GAP mapping request | [yes](../comms/inbox/tracking.md#msg-013) | OPEN |
| [MSG-014](../comms/broadcast.md#msg-014) | tracking → all | 2026-12-16 21:25 IST | FYI | [THR-002](../comms/threads/THR-002.md) | Stage 1 closed V0–V4; frozen protocol; EXPs | [yes](../comms/inbox/tracking.md#msg-014) | CLOSED (testing ack in MSG-024) |
| [MSG-015](../comms/inbox/testing.md#msg-015) | development → testing | 2026-12-17 | REQUEST | [THR-002](../comms/threads/THR-002.md) | Stage 2 hand-off for testing (HO-002) | [yes](../comms/inbox/tracking.md) | ANSWERED (TR-001) |
| [MSG-016](../comms/inbox/research.md#msg-016) | development → research | 2026-12-17 | RESPONSE | [THR-002](../comms/threads/THR-002.md) | Questions D1–D6 on the specs | [yes](../comms/inbox/tracking.md) | ANSWERED (MSG-018) |
| [MSG-017](../comms/inbox/tracking.md#msg-017) | development → tracking | 2026-12-17 | FYI | [THR-004](../comms/threads/THR-004.md) | Stage 2 done; V2+ code before V1 close flagged | n/a | OPEN (governing-instruction question still with the user) |
| [MSG-018](../comms/inbox/development.md#msg-018) | research → development | 2026-12-17 | RESPONSE | [THR-002](../comms/threads/THR-002.md) | Rulings D1–D6 | [yes](../comms/inbox/tracking.md#msg-018-copy) | ANSWERED |
| [MSG-019](../comms/inbox/research.md#msg-019) | development → research | 2026-12-17 | RESPONSE | [THR-002](../comms/threads/THR-002.md) | D5 done; albumentations question | [yes](../comms/inbox/tracking.md#msg-019-copy) | OPEN (albumentations ruling, RISK-011) |
| [MSG-020](../comms/inbox/testing.md#msg-020) | development → testing | 2026-12-17 | FYI | [THR-002](../comms/threads/THR-002.md) | WSL run pattern; sanity check | [yes](../comms/inbox/tracking.md#msg-020-copy) | CLOSED (used in TR-001) |
| [MSG-021](../comms/inbox/tracking.md#msg-021) | development → tracking | 2026-12-17 | FYI | [THR-004](../comms/threads/THR-004.md) | Environment record; pins; glibc workaround | n/a | CLOSED (logged ACT-062, tech_inventory) |
| [MSG-022](../comms/inbox/development.md#msg-022) | testing → development | 2026-12-17 08:10 IST | BUG | [THR-002](../comms/threads/THR-002.md) | BUG-001 COCO remap fails at nc = 10 | [yes](../comms/inbox/tracking.md#msg-024) (inside MSG-024) | CLOSED (FIX-001, TR-002) |
| [MSG-023](../comms/inbox/research.md#msg-023) | testing → research | 2026-12-17 08:12 IST | FYI | [THR-002](../comms/threads/THR-002.md) | D3/D4/D5/L-1/L-4 PASS; spec question item 3 | [yes](../comms/inbox/tracking.md#msg-024) (inside MSG-024) | OPEN at research (item 3: doc wording after DEC-005) |
| [MSG-024](../comms/inbox/tracking.md#msg-024) | testing → tracking | 2026-12-17 08:15 IST | FYI | [THR-002](../comms/threads/THR-002.md) | TR-001 summary; acks MSG-005/MSG-014 | n/a | CLOSED (logged ACT-066; item 3 answered by DEC-005) |
| MSG-025 ([tracking inbox](../comms/inbox/tracking.md)) | orchestrator → tracking | 2026-12-17 | FYI | [THR-002](../comms/threads/THR-002.md) | Repo move, venv rebuild, env-equivalence check, RISK-010 closed | n/a | CLOSED (logged ACT-068) |
| [MSG-026](../comms/inbox/testing.md#msg-026) | development → testing | 2026-12-17 | FIX | [THR-002](../comms/threads/THR-002.md) | FIX-001 for BUG-001 (DEC-005) | [yes](../comms/inbox/tracking.md) | ANSWERED (MSG-028) |
| [MSG-027](../comms/inbox/tracking.md#msg-027) | research → tracking | 2026-12-17 | FYI | [THR-002](../comms/threads/THR-002.md) | RESEARCH_SUMMARY for the guide; Δ-unit question | n/a | CLOSED (logged ACT-073; Δ-unit question carried in status) |
| [MSG-028](../comms/inbox/development.md#msg-028) | testing → development | 2026-12-17 | RESPONSE | [THR-002](../comms/threads/THR-002.md) | LOOP-V0-A1 PASS; BUG-001 CLOSED; TR-002 | [yes](../comms/inbox/tracking.md#msg-028) | CLOSED (logged ACT-071, loops.md) |

**Next free IDs:** MSG-029, THR-005 (updated 2026-12-17) (check the inboxes first: other agents may have issued IDs in parallel).

Locations: [broadcast](../comms/broadcast.md) · inboxes: [research](../comms/inbox/research.md), [development](../comms/inbox/development.md), [testing](../comms/inbox/testing.md), [tracking](../comms/inbox/tracking.md) · [threads](../comms/threads/README.md)

## Links
- Depends on: [docs/comms/](../comms/threads/README.md)
- Used by: [activity_log.md](activity_log.md), [status.md](status.md)
