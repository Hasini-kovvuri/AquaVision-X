# Loop Records

- **LOOP-V#-A#** — Defect loop (Loop A): BUG → FIX → full L1–L3 retest. **Cap: 5 cycles on the same bug**, then APPROVAL-NEEDED to the orchestrator.
- **LOOP-V#-B#** — Performance loop (Loop B): GAPR → RCA → action → result, validation split only. **Cap: 3 iterations per version**, then the user chooses: accept negative result / revise design / drop module.

## Loop A
| Loop ID | Bug | Fix (commit) | Retest TR | Result | Count vs cap |
|---|---|---|---|---|---|

None yet.

## Loop B
| Loop ID | GAPR | RCA | Classification | Action | Result | Count vs cap |
|---|---|---|---|---|---|---|

None yet.

## Links
- Depends on: [CLAUDE.md §2](../../CLAUDE.md), Testing BUG/GAPR reports, Research RCA, Development FIX messages (none yet)
- Used by: [traceability.md](traceability.md), [status.md](status.md), [reports/](reports/README.md)
