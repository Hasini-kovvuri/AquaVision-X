# Targets vs Results

Per version: the frozen TGT (set by Research, frozen by Tracking), then each attempt's validation result, then the final tally. A FROZEN target changes only through a new user DEC made before further results are seen. Any other change is an integrity flag.

<a id="freeze-2026-12-16"></a>
## Freeze record — 2026-12-16 (FRZ-001)

| Field | Value |
|---|---|
| Frozen | [TGT-V0](../research/performance_targets.md#tgt-v0), [TGT-V1](../research/performance_targets.md#tgt-v1) (Parts A + B), [TGT-V2](../research/performance_targets.md#tgt-v2) (Parts A + B), [TGT-V3](../research/performance_targets.md#tgt-v3), [TGT-V4](../research/performance_targets.md#tgt-v4), and the [common comparison rule](../research/performance_targets.md#comparison-rule) |
| Frozen by | Tracking, 2026-12-16 (about 21:25 IST) |
| Basis | Orchestrator application of [DEC-004](decisions.md#dec-004) ("Tracking freezes the targets before handover") and the [DEC-003](decisions.md#dec-003) direction rule (option C adopted). **No new user decision** and no new DEC. Recorded as [APR-009](approvals.md#apr-009). |
| Pre-condition check (no results exist) | Read-only checks by Tracking at freeze time: no `runs/`, `evaluation/`, `tests/` or `docs/test_reports/` directory exists. No `results.csv`, metrics JSON or `.onnx` file exists outside `third_party/`. The only `.pt` file is the COCO `weights/yolov13n.pt`, which is downloaded, not trained. A grep of `docs/` for `[AVX-RESULT]` finds only the statement that none exists. **No AquaVision-X measured metric exists anywhere.** |
| File frozen | `docs/research/performance_targets.md` (v0.2). The only freeze edits: the banner and five `Status:` lines changed from "DRAFT — awaiting Tracking freeze (DEC-003/DEC-004)" to "FROZEN 2026-12-16 by Tracking (DEC-004), before any training". The pre-freeze banner text is quoted in the file. |
| **SHA256 (after freeze)** | **`d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59`** (17,352 bytes, UTF-8, LF line endings, working-tree bytes) |
| Git blob SHA-1 (after freeze) | `b1881f7dd71f9d2a05580d3d4cb2c8a1b5ce0c36` (`git hash-object`; independent of checkout line endings) |
| Pre-freeze SHA256 (Research's v0.2 draft) | `14fef95bbb4a4dce7d21e49005c9f5b3d8ab5d0424754b75d3719a347189b08b` |
| How to verify later | `git show <commit>:docs/research/performance_targets.md \| sha256sum` must give the SHA256 above, or `git hash-object docs/research/performance_targets.md` must give the blob hash. `core.autocrlf=true` on this PC, so a fresh Windows checkout has CRLF bytes and a different raw SHA256. Use the blob hash or the committed LF content. Any mismatch without a new DEC is an integrity flag. |
| Known caveats | (1) Research stated that two unread novelty leads must be read **before** the TGT-V1 freeze ([MSG-009](../comms/inbox/tracking.md#msg-009) §1). The freeze went ahead under the orchestrator's application of DEC-004, and the leads are an open risk ([RISK-007](risks.md#risk-007)). If either lead turns out to be a MATCH, V1–V2 revert to option A, and TGT-V1/TGT-V2 must be re-derived and re-frozen by a **new user DEC before any V1/V2 training**. That is not a post-hoc change, because no results exist. See [IF-002](status.md#if-002). (2) The TGT-V3 hard-class set H₃ is procedural. It is computed from the β = 0 runs and recorded **in this file** ([V3 pre-step](#v3-h3)) before any β = 0.5 run. The TGT text says "freeze DEC"; this freeze record stands in for it. |

<a id="frozen-protocol"></a>
## Frozen training protocol (comparisons depend on it)

Source: [research_methodology.md §1](../research/research_methodology.md#protocol) and the [comparison rule](../research/performance_targets.md#comparison-rule). The orchestrator sets defaults for the external trainer. The **same values apply to every version and every run**. If the user changes a value before training starts, that is a new DEC and it applies to all versions equally.

| Item | Frozen value | Status |
|---|---|---|
| Dataset / split | RUOD only ([DEC-001](decisions.md#dec-001)). Val = 15% of the official train set, fixed split seed, split files committed. The official test set (4,200 images, to be confirmed) is used **once per version** at close ([DEC-003](decisions.md#dec-003)) | Decided |
| Initialisation | COCO `yolov13n.pt`, SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7`, loaded via the REC-002 remapper | Decided ([DEC-003](decisions.md#dec-003)) |
| Input size | 640 × 640 | Frozen (research protocol) |
| **Epochs** | **300** | **Orchestrator default, pending user confirmation** |
| **Batch** | **32**. If memory forces a smaller batch, it is reduced for **all** runs | **Orchestrator default, pending user confirmation** |
| Hyperparameters | Repo defaults of YOLOv13 at `7328994` (record the `default.yaml` hash): SGD, lr0 0.01, close_mosaic 10, AMP on, `deterministic=True`. **Identical for every version** | Frozen (research protocol) |
| Seeds | **0, 1, 2** for every configuration (paired) | Frozen ([research_methodology.md](../research/research_methodology.md#protocol)) |
| Checkpoint compared | **Final epoch (`last.pt`)**. `best.pt` is secondary only | Frozen (comparison rule) |
| Attention path | **flash-attn DISABLED** in training, evaluation and export (`USE_FLASH_ATTN = False` via the AVX shim), so that training matches the ONNX graph ([HO-001](../handoffs/HO-001_reconnaissance.md), [MSG-008](../comms/inbox/tracking.md#msg-008), [MSG-006](../comms/inbox/research.md#msg-006)) | Orchestrator default (Development and Research both recommend it) |
| YOLOv13 code | Submodule `third_party/yolov13` pinned at `73289949533efac82bb5f72ec19b746618656bd2` (AGPL-3.0) | Recorded |
| Efficiency | Measured on this PC (inference only): `model.info()` @640; ORT CPU EP FP32 batch 1, fixed threads, 50 warm-up + 200 timed iterations, median; ONNX size | Frozen (comparison rule); allowed under DEC-004 ([APR-010](approvals.md#apr-010)) |
| Tally | MET iff mean Δ ≥ target **and** mean Δ > 1 × max(std_new, std_base) **and** all cost limits hold | Frozen |

## Per-version targets and results

Result columns are empty until the external trainer returns results and Testing files a TR. Metrics are entered only from a TR with a log path.

| Version | TGT (frozen 2026-12-16) | Primary target (summary; frozen text governs) | Cost limits (summary) | Freeze basis | Attempt | Validation result (TR / EXP) | Met? | Final tally |
|---|---|---|---|---|---|---|---|---|
| V0 | [TGT-V0](../research/performance_targets.md#tgt-v0) | Sanity band: val mAP50:95 0.45–0.63; mAP50 0.70–0.89; every class AP50 > 0; P, R > 0.5; ONNX allowlist + parity ≤ 1e-3 | Recorded as reference | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-001](experiments.md#exp-001)) | — | — |
| V1 | [TGT-V1](../research/performance_targets.md#tgt-v1) | A: Δ mAP50:95 ≥ +0.5 vs V0. B: Δ ≥ +0.3 vs V1-u | Δparams ≤ +8%, ΔGFLOPs ≤ +10%, ΔCPU latency ≤ +15%, ΔONNX size ≤ +8% | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-002](experiments.md#exp-002), [EXP-003](experiments.md#exp-003)) | — | — |
| V2 | [TGT-V2](../research/performance_targets.md#tgt-v2) | A: Δ mAP50:95 ≥ +0.3 vs base. B: Δ ≥ +0.2 vs V2-u | Δparams ≤ +2%, ΔGFLOPs ≤ +4%, Δlatency ≤ +8%, ΔONNX ≤ +2% | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-004](experiments.md#exp-004), [EXP-005](experiments.md#exp-005)) | — | — |
| V3 | [TGT-V3](../research/performance_targets.md#tgt-v3) | H₃-mean AP50:95 Δ ≥ +1.0; overall mAP50:95 Δ ≥ −0.1 | Δparams = 0, ΔGFLOPs = 0, identical ONNX; wall-time ≤ +5% | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-006](experiments.md#exp-006)) | — | — |
| V4 | [TGT-V4](../research/performance_targets.md#tgt-v4) | Non-inferiority ≥ best closed − 0.2; leave-one-out descriptive; deployment checks | CPU latency ≤ 1.25 × V0; ONNX size ≤ 1.10 × V0 | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-007](experiments.md#exp-007), [EXP-008](experiments.md#exp-008)) | — | — |

<a id="v3-h3"></a>
### V3 pre-step: hard-class set H₃
Not yet determined. It will be recorded here from the β = 0 runs' per-class val AP@0.50:0.95 (TR link required) **before** any β = 0.5 run.

## Links
- Depends on: [performance_targets.md](../research/performance_targets.md), [research_methodology.md](../research/research_methodology.md), [decisions.md](decisions.md) ([DEC-003](decisions.md#dec-003), [DEC-004](decisions.md#dec-004)), [approvals.md](approvals.md), [HO-001](../handoffs/HO-001_reconnaissance.md), Testing reports (none yet)
- Used by: [traceability.md](traceability.md), [status.md](status.md), [experiments.md](experiments.md), [RPT-003](reports/RPT-003.md), handover package (Development), Testing (L4 comparison, later)
