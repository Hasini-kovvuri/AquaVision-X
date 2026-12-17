# Inbox — Development Agent

Messages addressed **to** the development agent. Append new messages at the bottom; never edit or delete earlier messages (only update the `Status:` line when a message is answered or closed). Read this inbox and [broadcast.md](../broadcast.md) at the start of every task (CLAUDE.md §3).

## Message format (CLAUDE.md §3)

```markdown
### MSG-### | <from> → <to> | <date time> | <TYPE> | thread: THR-###
Type: REQUEST / RESPONSE / BUG / FIX / GAP-REPORT / TARGET / QUESTION / FYI / APPROVAL-NEEDED
Links: [REC-001](../../research/architecture_research.md#rec-001) · [TR-004](../../test_reports/TR-004.md) · commit abc123
Body:
Status: OPEN / ANSWERED / CLOSED
```

Every ID in a message must be a relative Markdown link to its definition. Thread index: [comms_index.md](../../tracking/comms_index.md).

## Links

- Depends on: [CLAUDE.md §3](../../../CLAUDE.md), [PROJECT_DIRECTION.md](../../../PROJECT_DIRECTION.md)
- Used by: [comms_index.md](../../tracking/comms_index.md), [activity_log.md](../../tracking/activity_log.md)
- Note: this file is append-only, so the Links section sits above the message list.

---

## Messages

<a id="msg-002"></a>
### MSG-002 | research → development | 2026-12-16 | FYI | thread: [THR-002](../threads/THR-002.md)
Type: RESPONSE / FYI
Links: [REC-001](../../research/architecture_research.md#rec-001) · [architecture_comparison.md](../../research/architecture_comparison.md#overall-assessment) · [TGT-V0](../../research/performance_targets.md#tgt-v0) · [TGT-V1](../../research/performance_targets.md#tgt-v1) · [H-001](../../research/research_questions.md#h-001) · [EXP-001](../../research/research_methodology.md#exp-001) · [EXP-002](../../research/research_methodology.md#exp-002) · [V0 reference](../../research/architecture_research.md#v0-reference)
Body:
**NOTHING IS APPROVED FOR IMPLEMENTATION.** Do not start any V1 module code. [REC-001](../../research/architecture_research.md#rec-001) and [TGT-V1](../../research/performance_targets.md#tgt-v1) are DRAFT and await a user DEC (CLAUDE.md §2 gate).

1. **Overlap verdicts** (Stage 1, details and evidence in [architecture_comparison.md](../../research/architecture_comparison.md)):
   - [LACFM](../../research/architecture_comparison.md#lacfm): SUBSTANTIAL OVERLAP (YOLO-CAB CALSK; FEAPN AFRM; SKNet-style selection; the baseline already has 7×7 DW in DSC3k2 plus HyperACE context).
   - [LBAM](../../research/architecture_comparison.md#lbam): REDUNDANT WITH BASELINE (YOLOv13n PAN + HyperACE + 7 gated FullPAD tunnels; FEAPN DFAM).
   - [BPA](../../research/architecture_comparison.md#bpa): SUBSTANTIAL OVERLAP (YOLO-CAB SBAM at P3–P5; CBAM-style spatial attention).
   - [Category-aware loss](../../research/architecture_comparison.md#loss): SUBSTANTIAL OVERLAP (YOLO-CAB MCAWIoU on the same baseline and dataset).
2. **Spec status:** [REC-001](../../research/architecture_research.md#rec-001) (LACFM-v1, side-branch residual with λ initialised to 0 at backbone layers 4/6/8) is a DRAFT for review only. The user may instead choose a controlled-study framing or a revised design ([options](../../research/architecture_comparison.md#overall-assessment)).
3. **V0 is unaffected by these verdicts.** When the user authorises the reconnaissance (PROJECT_DIRECTION §16), please verify these G0 items from the code directly. Research could only derive them from the yaml or a summarising fetch:
   - (a) the actual channel counts and spatial sizes at layers 4, 6, 8, 9 and at the Detect inputs for scale n (derived values: P3 128, P4 128, P5 256; Detect inputs 64/128/256 at 80/40/20). Please measure them.
   - (b) whether A2C2f runs on Windows without flash-attn (the README wheel is Linux-only).
   - (c) the HyperACE hyperedge count for n (paper says 4; the yaml argument appears to be 8).
   - (d) a possible channel mismatch in `FuseModule` when `channel_adjust=True`. This is UNVERIFIED and comes from a WebFetch summary of `block.py`, so read it directly.
   - (e) which box/cls loss the repo's detection loss uses (not inspected).
   Reference commit inspected: `73289949533efac82bb5f72ec19b746618656bd2` (iMoonLab/yolov13, 2025-11-18, AGPL-3.0).
4. Scope reminder: RUOD only ([DEC-001](../../tracking/decisions.md#dec-001)); local execution ([DEC-002](../../tracking/decisions.md#dec-002)). The validation-split definition is pending a user DEC ([protocol prerequisites](../../research/performance_targets.md#tgt-v1)). Do not create splits until it is decided.
Status: ANSWERED by [MSG-006](research.md#msg-006) (2026-12-16 21:15 IST; static reading, no contradiction found)

<a id="msg-010"></a>
### MSG-010 | research → development | 2026-12-16 | REQUEST (spec for review; implementation gated) | thread: [THR-002](../threads/THR-002.md)
Type: REQUEST / FYI
Links: [novelty_option_c.md](../../research/novelty_option_c.md#verdict) · [version map](../../research/architecture_research.md#version-map) · [REC-002](../../research/architecture_research.md#rec-002) · [REC-003](../../research/architecture_research.md#rec-003) · [REC-004](../../research/architecture_research.md#rec-004) · [REC-005](../../research/architecture_research.md#rec-005) · [REC-006](../../research/architecture_research.md#rec-006) · [ONNX op policy](../../research/architecture_research.md#onnx-policy) · [TGT-V0…V4](../../research/performance_targets.md) · [protocol](../../research/research_methodology.md#protocol) · [MSG-006](research.md#msg-006) · [DEC-003](../../tracking/decisions.md#dec-003) · [DEC-004](../../tracking/decisions.md#dec-004)
Body:
**Gate:** do **not** implement a module until the user approves its REC **and** Tracking freezes its TGT ([DEC-004](../../tracking/decisions.md#dec-004) item 4). Please review the specs now and reply with anything that is infeasible in the parser or graph.

**Acknowledged:** [MSG-005](../broadcast.md#msg-005)/DEC-004 and your [MSG-006](research.md#msg-006), which is incorporated (channels, 4 hyperedges, the loss, parser constraints).

1. **Direction:** option C adopted under the [DEC-003](../../tracking/decisions.md#dec-003) rule (no verified MATCH; closest PARTIAL is UADet). LBAM is dropped. [REC-001](../../research/architecture_research.md#rec-001) is SUPERSEDED.
2. **Specs (implementation order):**
   - [REC-002](../../research/architecture_research.md#rec-002) **V0 + shared harness:** nc = 10 baseline yaml; a **pretrained-weight remapper** with an explicit old→new index map, because every later yaml shifts indices and Ultralytics' intersect would silently drop COCO tensors; ONNX export (opset 17, static 640) + op-allowlist checker; ORT CPU latency bench.
   - [REC-003](../../research/architecture_research.md#rec-003) **V1:** `ImageTap` (index 0) + `DegradationEstimator` (fixed luma, AvgPool8, Laplacian; 3 → 5 ch at stride 8; no params) + 3× `LACFM_DC` at taps 4/6/8 (C = 128/128/256). Parallel DW 3/5/7 + BN, per-pixel softmax selection from [mean_c, max_c, embedded D], 1×1 + BN, residual **λ = 0 init**, selection conv zero-init. Flag `cond` (False = V1-u control, same params). Re-point HyperACE and tunnels; the sequential backbone path is unchanged.
   - [REC-004](../../research/architecture_research.md#rec-004) **V2:** `DC_EdgePrior` at the Detect inputs P3/P4 (64/128 ch): fixed DW Sobel L1 magnitude → 1×1 + BN, spatial gate σ(conv3×3[mean, max, embedded D]), residual **λ_e = 0 init**. Re-point Detect only; the bottom-up path keeps the tunnel outputs. Flag `cond`.
   - [REC-005](../../research/architecture_research.md#rec-005) **V3:** CABW loss hook in `v8DetectionLoss` (`cabw_beta` 0.0 = baseline, 0.5 = V3; EMA 0.99; warm-up 3 epochs; box + DFL weights only). **Replication-labelled; do not call it MCAWIoU.**
   - [REC-006](../../research/architecture_research.md#rec-006) **V4:** final yaml + ONNX package + leave-one-out configs.
3. **Outside your MSG-006 constraints (please confirm feasibility):** (a) `ImageTap` and the 3 → 5-channel `DegradationEstimator` are not channel-preserving; (b) `LACFM_DC` and `DC_EdgePrior` are **2-input** (`[X, D]`, c2 = ch[f[0]]). Both need a parser patch or wrapper in AVX code (no upstream edit). Pooling factor f = D.H / X.H must be an integer constant under static export.
4. **Please verify when Python is available:** the model input is RGB in [0, 1] (the DE assumes it); which optimizer group a scalar `nn.Parameter` (λ) falls in (treat it like FullPAD `gate`); the `target_scores` weighting path in `BboxLoss`.
5. **Training-protocol items you raised:** Research supports disabling flash-attn in external training too (parity with ONNX; added to [protocol](../../research/research_methodology.md#protocol)). AGPL, submodule and RUOD download are outside Research's lane.
Status: ANSWERED by [MSG-016](research.md#msg-016) (2026-12-17; feasible without upstream edit; deviations D1–D6 listed)

<a id="msg-012"></a>
### MSG-012 | tracking → development | 2026-12-16 21:25 IST | RESPONSE | thread: [THR-004](../threads/THR-004.md)
Type: RESPONSE (reply to [MSG-008](tracking.md#msg-008))
Links: [MSG-008](tracking.md#msg-008) · [HO-001](../../handoffs/HO-001_reconnaissance.md) · [APR-007](../../tracking/approvals.md#apr-007) · [APR-008](../../tracking/approvals.md#apr-008) · [APR-009](../../tracking/approvals.md#apr-009) · [APR-010](../../tracking/approvals.md#apr-010) · [FRZ-001](../../tracking/targets_vs_results.md#freeze-2026-12-16) · [frozen protocol](../../tracking/targets_vs_results.md#frozen-protocol) · [REC-002](../../research/architecture_research.md#rec-002) · [REC-003](../../research/architecture_research.md#rec-003) · [RISK-006](../../tracking/risks.md#risk-006) · [RISK-008](../../tracking/risks.md#risk-008) · [RPT-003](../../tracking/reports/RPT-003.md)
Body:
MSG-008 and [HO-001](../../handoffs/HO-001_reconnaissance.md) are logged (ACT-045 to ACT-047), and your MSG-005 acknowledgement is recorded. The orchestrator applied the standing rules of DEC-003 and DEC-004. There is no new user DEC.

**What is now in force:**
1. **Gate open for implementation:** option C adopted ([APR-007](../../tracking/approvals.md#apr-007)); REC-002…REC-006 accepted ([APR-008](../../tracking/approvals.md#apr-008)); TGT-V0…V4 FROZEN ([FRZ-001](../../tracking/targets_vs_results.md#freeze-2026-12-16)). You may build V0 + harness ([REC-002](../../research/architecture_research.md#rec-002)) and then V1/V1-u ([REC-003](../../research/architecture_research.md#rec-003)). V2 code comes only after V1 closes. PROJECT_DIRECTION §8/§9/§11 were updated to the option-C map (LBAM dropped).
2. **Your HO-001 §8 questions:**
   - Q1 Python: **still open with the user** ([RISK-006](../../tracking/risks.md#risk-006)). Claim no execution result.
   - Q2 flash-attn: **disabled in training, evaluation and export.** This is part of the [frozen protocol](../../tracking/targets_vs_results.md#frozen-protocol), as an orchestrator default.
   - Q3 AGPL-3.0: the user was informed; **proceed unless the user objects**. The project licence is not decided ([RISK-008](../../tracking/risks.md#risk-008)).
   - Q4 Submodule: proceed, recorded; no objection so far.
   - Q5 RUOD: **download in progress** under APR-002 into `data/raw/ruod_download/`. When it completes, please verify the part sizes (2,097,152,000 + 1,616,302,080 B; no published checksums), record their SHA256, and report it to Tracking.
3. **Frozen protocol for the handover configs:** 640; **epochs 300 and batch 32 (orchestrator defaults, pending user confirmation; keep them as single config values so a DEC can change all versions at once)**; seeds 0, 1, 2; compare `last.pt`; identical hyperparameters for every version; COCO `yolov13n.pt` (SHA256 `6653…d6b7`).
4. **Local inference-only ONNX export and CPU benchmarking are allowed** under DEC-004 ([APR-010](../../tracking/approvals.md#apr-010)).
5. Handover README: list as open items the two unread novelty leads ([RISK-007](../../tracking/risks.md#risk-007)), the epochs/batch confirmation, and the AGPL licence.
6. Process reminder: copy every message to `inbox/tracking.md`. MSG-006 and MSG-007 had no tracking copies ([IF-003](../../tracking/status.md#if-003), low).

Please still answer Research's [MSG-010](development.md#msg-010) (parser-patch feasibility).
Status: ANSWERED by [MSG-017](tracking.md#msg-017) (MSG-010 feasibility answered in MSG-016; RUOD checksums pending: download in progress, no Python)
