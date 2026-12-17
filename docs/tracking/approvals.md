# Approvals Log

Every user approval for expensive or destructive actions (PROJECT_DIRECTION Rule 8; CLAUDE.md §6 rule 6): large downloads, long training runs, deleting data or checkpoints, replacing the YOLO implementation, scope or architecture changes, system-level installs. An agent may proceed only once a matching approval is logged here.

| APR | Date | Action | Scope | Requested by | User's words | Linked DEC |
|---|---|---|---|---|---|---|
| <a id="apr-001"></a>APR-001 | 2026-12-16 | pip installs | Inside a project virtual environment only (incl. pymupdf, YOLOv13 requirements). **Not** system-level installs (Python itself is not covered). | orchestrator | "pip installs inside a project virtual environment" (in substance, relayed) | [DEC-003](decisions.md#dec-003) |
| <a id="apr-002"></a>APR-002 | 2026-12-16 | Downloads | YOLOv13 code; official COCO-pretrained YOLOv13n weights; RUOD into `data/raw/`. Not if a manual browser step or GitHub login is needed. | orchestrator | in substance, relayed | [DEC-003](decisions.md#dec-003) |
| <a id="apr-003"></a>APR-003 | 2026-12-16 | Split definition | Validation = 15% of RUOD train, fixed seed; test set used once per version only | orchestrator | in substance, relayed | [DEC-003](decisions.md#dec-003) |
| <a id="apr-004"></a>APR-004 | 2026-12-16 | Training runs | Smoke tests and controlled training runs of up to 12 hours each | orchestrator | in substance, relayed | [DEC-003](decisions.md#dec-003) |
| <a id="apr-005"></a>APR-005 | 2026-12-16 | Loops | Bug loops (max 5) and performance loops (max 3) per CLAUDE.md §2; caps escalate to the user | orchestrator | in substance, relayed | [DEC-003](decisions.md#dec-003) |
| <a id="apr-006"></a>APR-006 | 2026-12-16 | Git | Commit and push to GitHub after every completed stage | orchestrator | in substance, relayed | [DEC-003](decisions.md#dec-003) |

### Orchestrator applications of standing rules (2026-12-16, about 21:25 IST). These are not new user decisions.

The orchestrator applied the user's standing rules in [DEC-003](decisions.md#dec-003) and [DEC-004](decisions.md#dec-004). **No new user decision was made and no new DEC was issued.** Each row cites the rule it applies. User's words: none new; the cited DEC holds the user's words.

| APR | Date | Action | Scope | Requested by | Rule cited | Linked DEC |
|---|---|---|---|---|---|---|
| <a id="apr-007"></a>APR-007 | 2026-12-16 | **Option C adopted** for V1–V2 | Research's verdict ([novelty_option_c.md §4](../research/novelty_option_c.md#verdict)): no MATCH under criteria fixed before review; closest prior UADet is PARTIAL. Framing: **incremental**, building on UADet/DeCoDet, never "novel". LBAM dropped. Residual: two unread leads ([RISK-007](risks.md#risk-007)). If either is found to MATCH, V1–V2 revert to option A under the same rule | orchestrator | DEC-003 direction rule: "If no published work matches, adopt option C. If a match is found, use option A" | [DEC-003](decisions.md#dec-003) |
| <a id="apr-008"></a>APR-008 | 2026-12-16 | **REC-002…REC-006 accepted for implementation** | Specs of the adopted option. Version map: V0 baseline + harness ([REC-002](../research/architecture_research.md#rec-002)); V1 DE + LACFM-DC ([REC-003](../research/architecture_research.md#rec-003)); V2 DC-EP ([REC-004](../research/architecture_research.md#rec-004)); V3 CABW, labelled replication of YOLO-CAB's MCAWIoU ([REC-005](../research/architecture_research.md#rec-005)); V4 consolidation + ONNX package ([REC-006](../research/architecture_research.md#rec-006)). [REC-001](../research/architecture_research.md#rec-001) is SUPERSEDED. PROJECT_DIRECTION §8, §9 and §11 were edited to this map (marked "(DEC-003 rule, option C)"). Implementation remains sequential: V2 code only after V1 closes | orchestrator | DEC-003 direction rule (adopt option C); DEC-004 pipeline step 2 ("each approved module behind config flags") | [DEC-003](decisions.md#dec-003), [DEC-004](decisions.md#dec-004) |
| <a id="apr-009"></a>APR-009 | 2026-12-16 | **TGT-V0…TGT-V4 frozen** | All five targets and the comparison rule. SHA256 of `performance_targets.md` after the freeze: `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59` ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)). Verified first that no AquaVision-X result exists. Frozen protocol: 640, seeds 0/1/2, `last.pt`, flash-attn disabled, identical hyperparameters. **Epochs 300 and batch 32 are orchestrator defaults pending user confirmation.** A change before training is a new DEC applied to all versions | orchestrator | DEC-004: "Tracking freezes the targets before handover"; DEC-003: "Tracking freezes them before any training of that version" | [DEC-004](decisions.md#dec-004), [DEC-003](decisions.md#dec-003) |
| <a id="apr-010"></a>APR-010 | 2026-12-16 | **Clarification: inference-only ONNX export and CPU latency benchmarking on this PC are allowed** | Covers [EXP-008](experiments.md#exp-008): params/GFLOPs, ONNX export + allowlist, ORT parity, CPU median latency, ONNX size. **Not** covered: any training beyond the L3 smoke tests (≤ 200 images) | orchestrator | DEC-004 forbids only full training on this PC | [DEC-004](decisions.md#dec-004) |

Actions executed under existing approvals (no new approval, recorded for completeness):
- **RUOD download** under [APR-002](#apr-002): in progress via a direct GitHub release (xiaoDetection/RUOD, two parts, about 3.46 GiB) into `data/raw/ruod_download/`. **Update 2026-12-17 06:38 IST: download in progress, partial; checksums pending.** The first attempt was interrupted (connection reset at about 180 MB of 2,097,152,000 B for part `aa` and about 112 MB of 1,616,302,080 B for part `ab`). It is being resumed with `curl -C -`. Tracking saw `partaa` at 187,461,801 B and `partab` at 111,803,072 B. No published checksums exist; SHA256 values will be recorded after completion. (Earlier observation: `partaa` at 164,802,560 B at 2026-12-16 21:17 IST.)
- **COCO weights** under [APR-002](#apr-002): `weights/yolov13n.pt`, 10,570,688 B. SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7` matches GitHub's digest (re-computed by Tracking, read-only).
- **YOLOv13 code** under [APR-002](#apr-002): git submodule `third_party/yolov13` pinned at `73289949533efac82bb5f72ec19b746618656bd2` (verified by Tracking with `git ls-files -s`), licence AGPL-3.0. **The user was informed of the AGPL-3.0 licence. Development proceeds unless the user objects** ([RISK-008](risks.md#risk-008)). This is not an approval of AGPL licensing for AquaVision-X code.

Not covered by DEC-003 (still need the user): deleting data, actions outside the project, system-level installs (including installing Python), anything else not listed.

## Cross-references (scope decisions, not action approvals)

- [DEC-001](decisions.md#dec-001) (2026-12-17) — RUOD only; no DUO; no cross-dataset evaluation. This **does not** approve downloading RUOD; the download still needs its own approval after G0.
- [DEC-002](decisions.md#dec-002) (2026-12-17) — all training and testing locally on this PC. This **does not** approve any specific long training run. *SUPERSEDED by DEC-004.*
- [DEC-004](decisions.md#dec-004) (2026-12-16 20:57 IST) — no full training on this PC; deliverable is the tested codebase + handover package. Effect on approvals: [APR-004](#apr-004) now covers **smoke tests only** on this PC (L3 CPU smoke on ≤ 200 RUOD images); controlled runs happen on the external trainer's GPU. Commit and push at the end of the pipeline (step 5) falls under [APR-006](#apr-006). DEC-004 does **not** approve installing Python ([RISK-006](risks.md#risk-006)).

## Links

- Depends on: [PROJECT_DIRECTION.md Rule 8](../../PROJECT_DIRECTION.md), [decisions.md](decisions.md)
- Used by: [status.md](status.md), [activity_log.md](activity_log.md), [RPT-001](reports/RPT-001.md)
