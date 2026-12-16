# Technology Inventory

What the project uses. Values not yet inspected are "to be verified at G0" (Development recon, PROJECT_DIRECTION §16). Updated whenever anything changes.

## Hardware and OS (execution is local only — [DEC-002](decisions.md#dec-002), [RISK-003](risks.md#risk-003))
| Item | Value | Source |
|---|---|---|
| OS | Windows 11 Home | Orchestrator / session environment, 2026-12-17 |
| CPU | to be verified at G0 | — |
| RAM | to be verified at G0 | — |
| GPU | to be verified at G0 | — |
| VRAM | to be verified at G0 | — |
| Free disk | to be verified at G0 | — |

## Software
| Item | Value | Source |
|---|---|---|
| Git | 2.56.1 for Windows | Orchestrator, 2026-12-17 |
| Python | to be verified at G0 | — |
| PyTorch | to be verified at G0 | — |
| CUDA / cuDNN | to be verified at G0 | — |
| Other packages | to be verified at G0 | — |
| Profilers / loggers | not chosen yet | — |

## Code
| Item | Value |
|---|---|
| Project repository | https://github.com/Hasini-kovvuri/AquaVision-X (public); branch `main`; latest commit at initialization `03ac212` "Initial agent setup" |
| YOLOv13 implementation (repo, commit, license) | to be verified at G0 ([RISK-004](risks.md#risk-004)) |

## Data ([DEC-001](decisions.md#dec-001))
| Item | Value |
|---|---|
| Dataset | RUOD (only dataset; no DUO, no cross-dataset evaluation) |
| Version / source / license | to be verified at G0 |
| Present locally? | to be verified at G0 |
| Splits | to be verified at G0 (any change requires a DEC) |
| Class mapping | to be verified at G0 (any change requires a DEC) |

## Agents
| Agent | Role | Writes to |
|---|---|---|
| orchestrator (main session) | Runs the pipeline, delivers messages, relays questions and approvals to the user | — |
| research | Literature, overlap analysis, performance targets, hypotheses, experiment design, root-cause analysis | `docs/research/` |
| development | Recon, baseline, approved modules, bug fixes, configs, inference, demo | `models/`, `configs/`, `training/`, `datasets/`, `inference/`, `app/`, `docs/architecture.md` |
| testing | Data validation, tests, controlled runs, evaluation, comparison against targets, bug trace-back | `tests/`, `evaluation/`, `runs/`, `docs/test_reports/` |
| tracking | Records activity, messages, loops, decisions, tools, environment, traceability, reports | `docs/tracking/` |

## Links
- Depends on: [CLAUDE.md §1](../../CLAUDE.md), [decisions.md](decisions.md), Development recon report (not yet produced)
- Used by: [experiment_registry.csv](experiment_registry.csv), [risks.md](risks.md), RPT-process in [reports/](reports/README.md)
