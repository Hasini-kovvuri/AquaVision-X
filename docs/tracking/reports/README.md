# Tracking Reports (RPT-###)

Files named `RPT-###-<kind>.md`. Kinds: `stage-*` (end of each stage per version), `version-V#` (version close), `weekly-NN`, `process` (methodology appendix), `final` (project end). Every number links to the EXP and TR it came from; missing data is marked "not measured".

| RPT | Date | Kind | Summary |
|---|---|---|---|
| [RPT-001](RPT-001.md) | 2026-12-16 | stage progress (pre-G0) | Autonomous mode started under DEC-003; stopped at step 0: no Python, no CUDA GPU; awaiting user decision. (File named `RPT-001.md` as instructed by the orchestrator, without a `-<kind>` suffix.) |
| [RPT-002](RPT-002.md) | 2026-12-16 | stage progress (handover mode) | DEC-004 logged (handover deliverable, no full training here, ONNX constraint; replaces DEC-002); research novelty search and development static recon running; Python blocker (RISK-006). (Named without a `-<kind>` suffix, as instructed.) |
| [RPT-003](RPT-003.md) | 2026-12-16 | stage-1 close (V0–V4) | Option C adopted under the DEC-003 rule; REC-002…REC-006 accepted; TGT-V0…V4 frozen (SHA256 d8cdd563…7a59); EXP-001…EXP-008 registered as PLANNED; open items: Python (RISK-006), unread leads (RISK-007), epochs/batch (RISK-009), AGPL (RISK-008). |
| [RPT-004](FINAL_PHASE1_REPORT.md) | 2026-12-18 | phase report (Phase 1 final) | Final Phase 1 report for the user and the guide: what was built (V0–V4, 11 configs), workflow, test evidence TR-001…TR-006 (TR-003 = final full L3, TR-006 = final regression, DEC-019 Case A), BUG-001…008, DEC-001…020 (DEC-018/020 flagged for review), RUOD leakage findings, not-done list, next steps. File named `FINAL_PHASE1_REPORT.md` as instructed by the orchestrator. |

## Links
- Depends on: all files in [docs/tracking/](../status.md)
- Used by: thesis / final submission
