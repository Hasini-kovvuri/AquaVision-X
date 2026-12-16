# Architecture Research — Component Specifications (REC-###)

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** V0 baseline reference notes and [REC-001](#rec-001) (V1, LACFM), both **DRAFT, awaiting user decision**.

> **Nothing in this file is approved for implementation.** Development may not start V1 until the user approves REC-001 **and** [TGT-V1](performance_targets.md#tgt-v1) and Tracking logs the DEC (CLAUDE.md §2, Stage 1 gate). All cost figures are **analytical estimates**, not measurements. All expected benefits are `[HYPOTHESIS]`.

---

<a id="v0-reference"></a>
## V0 — YOLOv13n baseline reference (no module; for Development and Testing)

- **Implementation:** official repo `iMoonLab/yolov13`, branch `main`, HEAD `73289949533efac82bb5f72ec19b746618656bd2` (2025-11-18) as seen on 2026-12-16 via the GitHub API. Licence AGPL-3.0. Config `ultralytics/cfg/models/v13/yolov13.yaml`, scale `n` = `[0.50, 0.25, 1024]` `[STATED]` (code).
- **Feature taps relevant to V1** (yaml indices) `[STATED]`, channel counts `[INTERPRETATION]` (derived, **must be confirmed by a forward pass at G0**):

| Layer | Module | Role | Stride | Derived channels (n) | Spatial @640 |
|---|---|---|---|---|---|
| 4 | DSC3k2 | backbone P3 | 8 | 128 | 80×80 |
| 6 | A2C2f | backbone P4 | 16 | 128 | 40×40 |
| 8 | A2C2f | backbone P5 | 32 | 256 | 20×20 |
| 9 | HyperACE `from [4, 6, 8]` | global context at P4 | 16 | 128 | 40×40 |
| 12 / 13 / 14 | FullPAD_Tunnel `[6,9]` / `[4,10]` / `[8,11]` | backbone→neck gated injection | 16 / 8 / 32 | — | — |
| 23 / 27 / 31 | FullPAD_Tunnel → Detect | head inputs P3/P4/P5 | 8 / 16 / 32 | 64 / 128 / 256 | 80 / 40 / 20 |

- **Compatibility flags for G0** `[INTERPRETATION]`: (1) the README installs **flash-attn 2.7.3 from a Linux x86_64 wheel**, but the host is Windows 11. The A2C2f attention fallback without flash-attn must be confirmed. (2) Paper vs yaml hyperedge count for N (4 vs argument `8`). (3) A possible `FuseModule` channel-adjust mismatch reported by a fetch summary is **unverified**; read `block.py` directly. See [RISK-004](../tracking/risks.md#risk-004).

---

<a id="rec-001"></a>
## REC-001 : LACFM-v1 (selective multi-scale depthwise context) for V1 — **DRAFT**

- **To:** Development (spec), Testing (validation), Tracking (log). **User decision required.**
- **Overlap status:** **SUBSTANTIAL OVERLAP** ([architecture_comparison.md §1](architecture_comparison.md#lacfm)). The mechanism is an SKNet-style selective-kernel unit with depthwise kernels. **It must not be described as a novel module.** If approved as specified, V1 is framed as an **empirical question**: does local input-adaptive multi-scale context help YOLOv13n beyond its existing HyperACE + 7×7 DW kernels on RUOD? See [H-001](research_questions.md#h-001).
- **Alternative (not drafted):** a degradation-conditioned variant (branch weights from a high-frequency/contrast cue). This needs another research cycle and an explicit comparison with FEAPN AFRM. The user may choose it instead (option B in the message to Tracking).

### Research motivation
- Scale variation and blur in underwater images ([PROJECT_DIRECTION §2](../../PROJECT_DIRECTION.md)). Input-adaptive receptive fields are reported helpful: CALSK +1.9 mAP50 on RUOD in YOLOv13n (reported by YOLO-CAB, single run, custom split, text of §4); AFRM +0.8 mAP on DUO with TOOD (reported by FEAPN, Table 3, p.14). Both are `[STATED]`; neither is an AVX result.

### Exact problem addressed
Fixed receptive fields at the backbone outputs P3–P5, which feed both HyperACE and the neck. `[INTERPRETATION]`

### Mechanism (illustrative; notation defined; not code)
For input X ∈ ℝ^{B×C×H×W}:
1. U_k = BN(DWConv_{k×k}(X)), k ∈ {3, 5, 7}, stride 1, "same" padding, groups = C. Parallel, not cascaded (contrast CALSK Eq. 1).
2. s = GAP(U_3 + U_5 + U_7) ∈ ℝ^{B×C}; z = SiLU(W₁ s), W₁: C → C/r, **r = 4**.
3. Branch weights a_k = softmax over k of (W₂^{(k)} z) ∈ ℝ^{B×C}, with Σ_k a_k = 1 per channel (bounded; SK-style).
4. V = Σ_k a_k ⊙ U_k (channel-wise broadcast).
5. Y = X + λ · BN(PWConv_{1×1}(V)), where **λ is a learnable scalar initialised to 0**, so that V1 equals V0 at initialisation. This mirrors the FullPAD gate initialisation in the baseline code.
6. **Excluded from V1:** the optional channel/spatial refinement (PROJECT_DIRECTION §5.2 step 6) and any FFT/frequency branch. Each would be a separate later ablation (anti-complexity rule, agent spec §9.7).

### Insertion point (YOLOv13n yaml)
**Side-branch refinement of the three backbone outputs.** Add three LACFM layers taking layers **4, 6 and 8** as input. Re-point the consumers of those backbone features to the refined outputs: HyperACE (`from [4, 6, 8]`) and the backbone→neck tunnels (layer 12 uses 6, layer 13 uses 4, layer 14 uses 8). **The sequential backbone path (layer 5 ← 4, layer 7 ← 6) is unchanged.** Layer indices will shift. Development must update every `from` reference and assert the Detect inputs are unchanged in number, order and stride. `[INTERPRETATION]`

### Input / output dimensions
Shape-preserving: B×C×H×W → B×C×H×W at each tap. Derived: P3 128×80×80, P4 128×40×40, P5 256×20×20 @640 (to be confirmed).

### Expected computational overhead (ESTIMATE, analytical)
Per module with C channels: DW kernels 83C, BN ≈ 8C, FC W₁+W₂ = C·C/4 + (C/4)·3C = C², PW C² → **≈ 2C² + 91C parameters**. MACs ≈ (83C + C²)·H·W (FC negligible).

| Tap | C | H×W | Params (est.) | MACs (est.) |
|---|---|---|---|---|
| P3 | 128 | 6,400 | 44.4 k | 172.9 M |
| P4 | 128 | 1,600 | 44.4 k | 43.2 M |
| P5 | 256 | 400 | 154.4 k | 34.7 M |
| **Total** | | | **≈ 0.24 M (≈ +9.7% of 2.5 M)** | **≈ 0.25 G MACs ≈ 0.50 GFLOPs (≈ +7.8% of 6.4)** |

Assumptions: (i) the derived channel counts; (ii) GFLOPs ≈ 2 × MACs as in the Ultralytics convention (**not verified in this repo**); (iii) relative percentages are against the COCO-reported YOLOv13-N figures. The binding comparison is against **our measured V0** with nc = 10. Latency cannot be estimated reliably: depthwise convolutions are memory-bound and device-dependent (PROJECT_DIRECTION §5.2).

### Difference from existing methods
See [architecture_comparison.md §1](architecture_comparison.md#lacfm). In brief: parallel and channel-selective (vs CALSK cascaded with a spatial mask), with no per-pixel dilation or frequency guidance (vs AFRM). Same mechanism class as the SK unit.

### Hypothesis
[H-001](research_questions.md#h-001).

### Required ablations
[EXP-002](research_methodology.md#exp-002) (V1 vs V0, 3 seeds). Optional follow-ups, only if TGT-V1 is met: (a) P3 tap removed (the cost-dominant tap); (b) a no-softmax variant (plain sum) to isolate the adaptive weighting.

### Risks and failure modes
- Redundancy with DSC3k2's existing 7×7 DW kernels and HyperACE gives a **null effect** (most likely failure). `[INTERPRETATION]`
- With λ initialised at 0 and a short schedule, the block may stay near-identity. Testing should log the final λ values (implementation-fault check for Loop B).
- Latency overhead at P3 (80×80, 128 ch) may exceed the budget on the local GPU.
- Bias in the conclusion if V0 and V1 recipes differ in any way (seeds, epochs, augmentation).

### Costs (implementation effort)
Low. One new module class, three yaml layers and re-pointed `from` indices.

### Evidence status
**PARTIALLY VERIFIED.** Mechanism lineage is verified (SKNet abstract; CALSK and AFRM equations from the HTML/PDF). The baseline insertion points are verified from the yaml. Channel counts are derived, not measured. Benefit unverified.

### Date / version
2026-12-16, v0.1, DRAFT, not approved.

---

## Superseded
None.

## Could not verify (this document)
- Channel counts and spatial sizes at the taps (derived, not measured).
- Ultralytics GFLOPs convention in this repo (2 × MACs assumed).
- Whether YOLOv13 trains on Windows without flash-attn.
- Exact CALSK structure beyond the HTML text (affects the "difference" claim).

## Links
- **Depends on:** [architecture_comparison.md](architecture_comparison.md), [literature_review.md](literature_review.md), [PROJECT_DIRECTION §5.2, §6, §10](../../PROJECT_DIRECTION.md), [RISK-001](../tracking/risks.md#risk-001), [RISK-004](../tracking/risks.md#risk-004)
- **Used by:** [research_questions.md](research_questions.md) ([H-001](research_questions.md#h-001)), [performance_targets.md](performance_targets.md) ([TGT-V1](performance_targets.md#tgt-v1)), [research_methodology.md](research_methodology.md) ([EXP-002](research_methodology.md#exp-002)), Development inbox ([MSG-002](../comms/inbox/development.md#msg-002)), Tracking ([MSG-003](../comms/inbox/tracking.md#msg-003))
