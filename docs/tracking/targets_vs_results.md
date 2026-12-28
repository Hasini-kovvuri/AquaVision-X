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

<a id="frz-001-a1"></a>
### FRZ-001-A1 — Authorised wording-only edit to the frozen targets file (2026-12-18)
| Field | Value |
|---|---|
| Authority | User decision [DEC-015](decisions.md#dec-015) (pre-approved in the AUTONOMOUS RUN instruction of 2026-12-18): "Δ targets are in mAP percentage points (wording fix only; values unchanged)" |
| Edit | `docs/research/performance_targets.md` v0.2 → v0.2.1 by Research ([MSG-044](../comms/inbox/tracking.md#msg-044)): dated [unit clarification note](../research/performance_targets.md#unit-clarification-2026-12-18) in the frozen banner; " pp" appended to every accuracy Δ in TGT-V1…V4, to the Δ/std definition in the comparison rule and to the V4 margins; "(0–1 scale; = … points)" beside the TGT-V0 band; cost "%" limits stated as relative. Superseded section verbatim |
| SHA256 before (HEAD `ab16f66`) | `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59` (git blob `b1881f7dd71f9d2a05580d3d4cb2c8a1b5ce0c36`) |
| **SHA256 after (working copy)** | **`c1552efc4d254befef7f9a590dbb59fc6dca7dab0fbdc13d514d06a3009eb6f6`** (git blob `2f26b595804b6cbee3a30c245dcae732e111b74c`, 19,307 bytes). Computed by the orchestrator and recomputed by Tracking 2026-12-18 ~07:10 IST. **Not yet committed** |
| Content check | Word-diff (orchestrator; repeated by Tracking with `git diff --word-diff=porcelain`): every removed token is a target value that reappears identical with " pp" appended (+0.5, +0.8, 0.0 ×2, +0.3 ×2, (+0.3), +0.2, +1.0, −0.1, 0.2, 0.5); other changes are the header, the unit note and the 0–1/points annotations. **No numeric value, comparison, seed rule or decision rule changed.** |
| Watch value from now | `c1552efc…eb6f6` (committed in `422bc2d`). Any later change to the file without a DEC is an integrity flag. **Superseded as the watch value by [FRZ-001-A2](#frz-001-a2) (2026-12-18)** |

<a id="frz-001-a2"></a>
### FRZ-001-A2 — Authorised link/wording-only edit to the frozen targets file (2026-12-18)
| Field | Value |
|---|---|
| Authority | Completes the [DEC-015](decisions.md#dec-015) edit recorded in [FRZ-001-A1](#frz-001-a1): the unit note said the decision was "to be logged by Tracking in decisions.md"; it now links DEC-015. Requested in [MSG-044](../comms/inbox/tracking.md#msg-044) (work-queue step 5) and reported in [MSG-052](../comms/inbox/tracking.md#msg-052) item 4. No new DEC needed: no target content changes |
| Edit | `docs/research/performance_targets.md` v0.2.1 → **v0.2.2** by Research (commit `79cf54d`): (1) header version string "0.2.1 (unit wording only)" → "0.2.2 (link only)" plus a 0.2.2 change-summary sentence; (2) in the [unit note](../research/performance_targets.md#unit-clarification-2026-12-18), "to be logged by Tracking in [decisions.md](…)" → "as [DEC-015](…)". Nothing else |
| SHA256 before (`58cf7e0`, = FRZ-001-A1 value) | `c1552efc4d254befef7f9a590dbb59fc6dca7dab0fbdc13d514d06a3009eb6f6` (git blob `2f26b595804b6cbee3a30c245dcae732e111b74c`) |
| **SHA256 after (`79cf54d`)** | **`da0a42f3eca1f5459df6d7c6396ab8c991204aeab8330614fb39091d23256969`** (git blob `3f38ef0a995c72ab74c7e156de031bfd83f360a8`, 19,592 bytes, LF). Computed by the orchestrator; recomputed by Tracking 2026-12-18 from the working copy at `79cf54d` (clean tree) |
| Content check | Word-diff `git diff --word-diff=plain 58cf7e0 79cf54d -- docs/research/performance_targets.md` (orchestrator; re-run by Tracking): exactly two changed lines (header, unit note), changes as listed under Edit. **No numeric value, comparison, seed rule or decision rule changed** |
| Watch value from now | `da0a42f3…69`. Any later change to the file without a DEC is an integrity flag ([IF-015](status.md#if-015)) |

<a id="frozen-protocol"></a>
## Frozen training protocol (comparisons depend on it)

Source: [research_methodology.md §1](../research/research_methodology.md#protocol) and the [comparison rule](../research/performance_targets.md#comparison-rule). The orchestrator sets defaults for the external trainer. The **same values apply to every version and every run**. If the user changes a value before training starts, that is a new DEC and it applies to all versions equally.

| Item | Frozen value | Status |
|---|---|---|
| Dataset / split | RUOD only ([DEC-001](decisions.md#dec-001)). Val = 15% of the official train set, fixed split seed, split files committed. The official test set (4,200 images, to be confirmed) is used **once per version** at close ([DEC-003](decisions.md#dec-003)) | Decided |
| Initialisation | COCO `yolov13n.pt`, SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7`, loaded via the REC-002 remapper | Decided ([DEC-003](decisions.md#dec-003)) |
| Input size | 640 × 640 | Frozen (research protocol) |
| **Epochs** | **100** ([DEC-024](decisions.md#dec-024), 2026-12-28, before any training; was 300) | **Before DEC-024: orchestrator default, placeholder only — DEFERRED until the campus GPU is known ([DEC-017](decisions.md#dec-017), 2026-12-18)** |
| **Batch** | **32**. If memory forces a smaller batch, it is reduced for **all** runs | **Orchestrator default, placeholder only — DEFERRED until the campus GPU is known ([DEC-017](decisions.md#dec-017))** |
| Hyperparameters | Repo defaults of YOLOv13 at `7328994` (record the `default.yaml` hash): SGD, lr0 0.01, close_mosaic 10, AMP on, `deterministic=True`. **Identical for every version** | Frozen (research protocol) |
| Seeds | **0, 1, 2** for every configuration (paired) | Frozen ([research_methodology.md](../research/research_methodology.md#protocol)) |
| Checkpoint compared | **Final epoch (`last.pt`)**. `best.pt` is secondary only | Frozen (comparison rule) |
| Attention path | **flash-attn DISABLED** in training, evaluation and export (`USE_FLASH_ATTN = False` via the AVX shim), so that training matches the ONNX graph ([HO-001](../handoffs/HO-001_reconnaissance.md), [MSG-008](../comms/inbox/tracking.md#msg-008), [MSG-006](../comms/inbox/research.md#msg-006)) | Orchestrator default (Development and Research both recommend it) |
| YOLOv13 code | Submodule `third_party/yolov13` pinned at `73289949533efac82bb5f72ec19b746618656bd2` (AGPL-3.0) | Recorded |
| Efficiency | Measured on this PC (inference only): `model.info()` @640; ORT CPU EP FP32 batch 1, fixed threads, 50 warm-up + 200 timed iterations, median; ONNX size | Frozen (comparison rule); allowed under DEC-004 ([APR-010](approvals.md#apr-010)) |
| Augmentation | Ultralytics defaults; **albumentations EXCLUDED** from every environment ([DEC-014](decisions.md#dec-014), 2026-12-18) | Decided |
| Δ unit | mAP percentage points (pp) ([DEC-015](decisions.md#dec-015), [FRZ-001-A1](#frz-001-a1); DEC-015 link added in [FRZ-001-A2](#frz-001-a2)) | Decided (wording only) |
| Tally | MET iff mean Δ ≥ target **and** mean Δ > 1 × max(std_new, std_base) **and** all cost limits hold | Frozen |

## Per-version targets and results

Result columns are empty until the external trainer returns results and Testing files a TR. Metrics are entered only from a TR with a log path.

| Version | TGT (frozen 2026-12-16) | Primary target (summary; frozen text governs) | Cost limits (summary) | Freeze basis | Attempt | Validation result (TR / EXP) | Met? | Final tally |
|---|---|---|---|---|---|---|---|---|
| V0 | [TGT-V0](../research/performance_targets.md#tgt-v0) | Sanity band: val mAP50:95 0.45–0.63; mAP50 0.70–0.89; every class AP50 > 0; P, R > 0.5; ONNX allowlist + parity ≤ 1e-3 | Recorded as reference | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-001](experiments.md#exp-001)) | — | — |
| V1 | [TGT-V1](../research/performance_targets.md#tgt-v1) | A: Δ mAP50:95 ≥ +0.5 vs V0. B: Δ ≥ +0.3 vs V1-u | Δparams ≤ +8%, ΔGFLOPs ≤ +10%, ΔCPU latency ≤ +15%, ΔONNX size ≤ +8% | [FRZ-001](#freeze-2026-12-16) | 1 (seed 0 training) | Cost: **CPU latency +16.8% / +16.5% (laptop), MISSED**; params +5.9%, GFLOPs +8.5%, ONNX size +5.9%, all within limits. Accuracy: not measured yet ([TR-012](../test_reports/TR-012.md), [EXP-002](experiments.md#exp-002), [EXP-003](experiments.md#exp-003)) | Part A cannot be met (cost limit) | Open: Loop B |
| V2 | [TGT-V2](../research/performance_targets.md#tgt-v2) | A: Δ mAP50:95 ≥ +0.3 vs base. B: Δ ≥ +0.2 vs V2-u | Δparams ≤ +2%, ΔGFLOPs ≤ +4%, Δlatency ≤ +8%, ΔONNX ≤ +2% | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-004](experiments.md#exp-004), [EXP-005](experiments.md#exp-005)) | — | — |
| V3 | [TGT-V3](../research/performance_targets.md#tgt-v3) | H₃-mean AP50:95 Δ ≥ +1.0; overall mAP50:95 Δ ≥ −0.1 | Δparams = 0, ΔGFLOPs = 0, identical ONNX; wall-time ≤ +5% | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-006](experiments.md#exp-006)) | — | — |
| V4 | [TGT-V4](../research/performance_targets.md#tgt-v4) | Non-inferiority ≥ best closed − 0.2; leave-one-out descriptive; deployment checks | CPU latency ≤ 1.25 × V0; ONNX size ≤ 1.10 × V0 | [FRZ-001](#freeze-2026-12-16) | — | — ([EXP-007](experiments.md#exp-007), [EXP-008](experiments.md#exp-008)) | — | — |


<a id="v3-h3"></a>
### V3 pre-step: hard-class set H₃
Not yet determined. It will be recorded here from the β = 0 runs' per-class val AP@0.50:0.95 (TR link required) **before** any β = 0.5 run.

## Links
- Depends on: [performance_targets.md](../research/performance_targets.md), [research_methodology.md](../research/research_methodology.md), [decisions.md](decisions.md) ([DEC-003](decisions.md#dec-003), [DEC-004](decisions.md#dec-004)), [approvals.md](approvals.md), [HO-001](../handoffs/HO-001_reconnaissance.md), Testing reports (none yet)
- Used by: [traceability.md](traceability.md), [status.md](status.md), [experiments.md](experiments.md), [RPT-003](reports/RPT-003.md), handover package (Development), Testing (L4 comparison, later)
