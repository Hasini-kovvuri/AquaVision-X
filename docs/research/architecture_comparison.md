# Architecture Comparison and Overlap Verdicts — AquaVision-X

**Last updated:** 2026-12-16 · **Version:** 0.2 (Cycle 2) · **Change summary:** v0.2 adds [§5 Option C components](#option-c) (LACFM-DC, DC-EP, CABW), with verdicts against UADet, DeCoDet, MIP-YOLO11, LSKNet, SBAM and MCAWIoU. The v0.1 verdicts (§1–§4) are unchanged and still describe the PROJECT_DIRECTION-as-written modules. v0.1: initial overlap analysis of the four proposed components (as specified in [PROJECT_DIRECTION.md §5.2–5.5](../../PROJECT_DIRECTION.md)) against YOLO-CAB (CALSK, SBAM, MCAWIoU), FEAPN (AFRM, DFAM), YOLOv13 (HyperACE, FullPAD, DS blocks) and generic mechanisms (SKNet).

> **Status:** These verdicts are research findings, not decisions. The user decides how to respond, and Tracking logs it as a DEC. Nothing here is approved for implementation.
> **Citation format:** FEAPN and the review are cited with PDF page numbers. YOLOv13 and YOLO-CAB are cited by section, equation and figure only, because their local PDFs could not be read this cycle ([literature_review.md §0](literature_review.md#0-how-the-sources-were-read-access-limitations-important)).
> Verdict scale (agent spec §9.3): `DISTINCT` / `INCREMENTAL` / `SUBSTANTIAL OVERLAP` / `REDUNDANT WITH BASELINE`. Each module receives exactly one verdict.

## Summary

| AVX component | Verdict | One-line reason |
|---|---|---|
| [LACFM](#lacfm) | **SUBSTANTIAL OVERLAP** | As specified (parallel DW 3/5/7 + input-conditioned branch weights + PW + residual), it is an SKNet-style selective-kernel unit. YOLO-CAB's CALSK already puts multi-scale DW 3/5/7 context into YOLOv13n on RUOD, and the baseline already has 7×7 DW kernels and HyperACE global context. |
| [LBAM](#lbam) | **REDUNDANT WITH BASELINE** | YOLOv13n's neck is already bidirectional (PAN top-down + bottom-up) with learnable-gated cross-level distribution (seven FullPAD tunnels, F + γH). The LBAM spec (interpolation + light conv + bounded gates, no deformable alignment) adds no mechanism the baseline lacks. |
| [Boundary-Preserving Attention](#bpa) | **SUBSTANTIAL OVERLAP** | The specification (learned conv branch → spatial attention map → combine with semantics → before the head, no edge supervision) matches SBAM: two learned conv branches, σ(Conv7×7[avg; max]) mask, residual combine at P3–P5 before the head, no edge operator, no supervision. |
| [Category-aware localization loss](#loss) | **SUBSTANTIAL OVERLAP** | The stated purpose (weight localisation by category-level difficulty, bounded, training-only) is exactly MCAWIoU's: per-class EMA-IoU difficulty → bounded weight on the IoU loss. |

---

## Reference mechanisms (verified summaries)

| Mechanism | Source | Function | Insertion | Cost (reported) |
|---|---|---|---|---|
| HyperACE | [lei2025yolov13](literature_review.md#lei2025yolov13), HTML §III-B, Eqs. 1–11; code layer 9 | Global high-order (hypergraph) correlation over B3–B5 fused at P4, plus a low-order DS-C3k branch | Neck entry, consumes backbone layers 4, 6, 8 | Part of the 2.5 M / 6.4 GFLOPs N model (COCO) |
| FullPAD | same, HTML §III-C, Eqs. 12–13; code `FullPAD_Tunnel` | Distributes the HyperACE output to 7 points (backbone–neck, in-neck, neck–head) with **F + γ·H, γ scalar, init 0** | Layers 12, 13, 14, 18, 23, 27, 31 | Negligible beyond 1×1 projections |
| DS-C3k2 / DS-Bottleneck | same, HTML §III-D, Eqs. 14–15; code `block.py` | CSP block with DSConv 3×3 → DSConv k2×k2 (**k2 = 7** default in DSC3k2) | Backbone layers 2, 4; neck 17, 21, 26, 30 | — |
| CALSK | [li2026yolocab](literature_review.md#li2026yolocab), §3.2, Eqs. 1–2, Fig. 3 | **Cascaded** DW3 → DW5 → DW7(d=3), sum, spatial mask σ(Conv7×7[avg; max]) | "Shallow layers of the backbone" (exact layers not given) | Not extractable (tables are images) |
| SBAM | same, §3.3, Eqs. 3–5, Fig. 4 | Two learned branches (Conv1×1→Conv3×3; Conv1×1→DW seq), concat, spatial mask, F_out = Conv1×1(F_in) + α·(M_s ⊗ F_bound) | P3, P4, P5 before the head | Not extractable |
| MCAWIoU | same, §3.4, Eqs. 6–9 | Per-class EMA IoU → difficulty D_c → W_box(c) = 1 + β·σ(D_c/τ) → score-weighted → × R_wiou × L_iou; similar BCE weighting | Loss only | Training-time only |
| AFRM | [tian2026feapn](literature_review.md#tian2026feapn), §3.2, Eqs. 1–10, p.6–9 | Parallel CAB + SAB pre-processing, then frequency-guided **per-pixel adaptive dilation** with adaptive low/high-frequency kernel re-weighting (AKG) | Every neck level P3–P6 | +25.5 M params, +21.2 GFLOPs on TOOD-R50 (Table 3, p.14) |
| DFAM | same, §3.3, Eqs. 11–14, p.9–11 | **SAM**: deformable offset alignment of the upsampled high level, guided by the low level. **SEM**: high-level-guided sigmoid re-weighting of the low level | Between adjacent levels P3–P5 | SAM +5.4 M; SEM +0.1 M (Table 3, p.14) |
| SK unit | [li2019sknet](literature_review.md#li2019sknet) (abstract) | Parallel branches of different kernel sizes, fused by **softmax attention computed from the branches** | Generic | — |

---

<a id="lacfm"></a>
## 1. LACFM — Lightweight Adaptive Context and Frequency Module

**AVX specification (PROJECT_DIRECTION §5.2):** parallel DW branches 3×3 / 5×5 / 7×7 → adaptive branch weights generated from the input → weighted combination → pointwise projection → optional light channel/spatial refinement → residual. **No FFT branch in the first implementation.**

| Closest mechanism | Shared idea | Genuine difference | Insertion (AVX vs existing) | Cost comparison |
|---|---|---|---|---|
| **SK unit (SKNet)** | Multiple kernel-size branches; input-conditioned attention selects/fuses them | AVX uses depthwise kernels and a pointwise projection. Otherwise the **same mechanism** `[INTERPRETATION]` | Generic vs AVX at P3–P5 | AVX lighter by construction (DW) |
| **CALSK (YOLO-CAB)** | DW kernels 3/5/7 for multi-scale context in YOLOv13n on RUOD | CALSK is **cascaded** (growing effective receptive field, last one dilated d=3) and fused by **sum + spatial mask**. LACFM is **parallel**, with **branch-wise (channel) adaptive weights** | CALSK: shallow backbone convs. AVX: P3–P5 outputs | Unknown for CALSK |
| **AFRM (FEAPN)** | Input-adaptive receptive field; context enhancement; optional channel/spatial attention | AFRM adapts **per pixel** via predicted dilation with frequency guidance (Eqs. 8–10) and adaptive kernels (Eq. 7). LACFM selects among 3 fixed kernels per channel/image, with no frequency path | AFRM: each neck level. AVX: backbone outputs | AFRM +25.5 M on R-50 (p.14); LACFM estimated ≈ 0.24 M (see [architecture_research.md](architecture_research.md#rec-001)) |
| **YOLOv13 DS-C3k2 + HyperACE** | Large DW kernels (7×7) and multi-scale/global context already in the baseline | The baseline has fixed kernels (no input-conditioned selection). HyperACE gives global high-order context at P4 | Both act on the same P3–P5 features | — |

**Verdict: SUBSTANTIAL OVERLAP.**
- Evidence: the AVX spec maps one-to-one onto the SK unit's "multiple kernels + attention-based fusion" (SKNet abstract) `[STATED]`/`[INTERPRETATION]`. Multi-scale DW 3/5/7 context has already been inserted into YOLOv13n on RUOD (YOLO-CAB §3.2, Eq. 1) `[STATED]`. Large DW kernels and global context are already in the baseline (code `DSC3k2(k2=7)`, HyperACE) `[STATED]`. The review describes large-/selective-kernel context as a recurring motif in underwater YOLO work (p.20, p.51) `[STATED]`.
- Against CALSK alone the difference (parallel + branch weights vs cascade + spatial mask) would rate **INCREMENTAL**. The verdict is SUBSTANTIAL OVERLAP because the specified mechanism is the known SK mechanism.
- The "Frequency" in the name is **not** in the first-version spec. Frequency-guided receptive-field adaptation is already AFRM's contribution, and its frequency-selection component showed no overall mAP gain on DUO (w/o FS 0.667 vs 0.667, Table 3, p.14) `[STATED]`.

**What would need to change to become distinct** `[INFERRED-OPPORTUNITY]` (each needs its own literature check):
1. **Degradation-conditioned selection:** derive the branch weights from an explicit, cheap degradation cue, such as local contrast or high-frequency energy of the feature (e.g. ‖F − AvgPool(F)‖). Generic GAP descriptors would not do this. Hypothesis: blurred or low-contrast regions prefer larger kernels. **Risk:** this is close to AFRM's frequency-guided dilation (Eqs. 8–10). The difference would be *spatially varying kernel selection without dilation, FFT or deformable sampling* at nano cost. That is at best INCREMENTAL relative to AFRM and needs an explicit comparison.
2. **Complementarity with HyperACE as the research question:** keep LACFM as an SK-style block, but **do not claim it as a novel module**. Frame V1 as an empirical question: *does local input-adaptive multi-scale context add value on top of YOLOv13n's global hypergraph context at the nano scale?* This is defensible as an ablation finding, not as a novelty claim.
3. If option 1 is pursued, the "Frequency" part could be made genuine by using a fixed high-pass response as the selection cue. This must be justified against AFRM's AKG/FS and its weak FS evidence.

<a id="lbam"></a>
## 2. LBAM — Lightweight Bidirectional Alignment Module

**AVX specification (PROJECT_DIRECTION §5.3):** project channels with light convs → top-down fusion (upsample deep, combine with shallow) → bottom-up fusion (downsample, combine) → learned bounded/normalised gates → output at the head's scales. Begin with interpolation + light conv + gated fusion. **No deformable conv or transformer initially.**

| Closest mechanism | Shared idea | Genuine difference | Insertion | Cost |
|---|---|---|---|---|
| **YOLOv13n neck (PAN)** | Top-down (layers 15–21) and bottom-up (layers 24–30) fusion with upsample/strided conv + concat + DSC3k2 | LBAM adds explicit gates on the combine step. The baseline uses concat + conv | **Same location** (neck) | — |
| **FullPAD** | Learnable gating of cross-level contributions: F̃ = F + γ·H (Eq. 13), γ initialised to 0 (code) | FullPAD gates are **scalar** and distribute the HyperACE aggregate rather than adjacent-level features. LBAM gates are "bounded/normalised", granularity unspecified | Seven tunnels across backbone–neck–head | Negligible |
| **DFAM (FEAPN)** | Bidirectional cross-level interaction: SAM low→high, SEM high→low | DFAM's alignment is **deformable offsets** (Eqs. 12–13); SEM is a sigmoid spatial re-weighting (Eq. 14). LBAM's spec **excludes** deformable alignment, so it lacks DFAM's actual alignment mechanism | Between adjacent levels | SAM +5.4 M on R-50 |
| **BiFPN** (cited by FEAPN p.4 as ref [15], not independently verified) | Learnable-weighted bidirectional fusion | — | Neck | — |

**Verdict: REDUNDANT WITH BASELINE.**
- Evidence: the YOLOv13n yaml already implements top-down and bottom-up fusion (layers 15–30) and seven learnable-gated tunnels (`FullPAD_Tunnel`: `x[0] + gate * x[1]`, gate init 0.0) `[STATED]`. The YOLOv13 paper shows each tunnel type contributes +0.2 to +0.4 AP (HTML Table III) `[STATED]`, so cross-level gated distribution is already exploited. "Bidirectional + gated + light conv" with no alignment operator is a re-statement of PAN + FullPAD/BiFPN-style weighting `[INTERPRETATION]`.
- Also note: YOLO-CAB **removed** four FullPAD tunnels for efficiency (§3.1) `[STATED]`. Adding more gated fusion on top of FullPAD goes in the opposite direction, without evidence.

**What would need to change to become distinct** `[INFERRED-OPPORTUNITY]`:
1. **Spatially adaptive FullPAD gates:** replace the scalar γ in FullPAD with a per-pixel bounded gate g = σ(DW-conv([F; H])) (init ≈ 0). This is a *modification of the baseline*, not a new neck. Expected verdict: **INCREMENTAL**, and close to SEM's σ-re-weighting (Eq. 14). It would need an ablation against scalar γ.
2. **Lightweight explicit alignment:** an offset/flow-based alignment of the upsampled level (FaPN/SAM family) at nano cost. **Risk:** this overlaps SAM/FaPN, and SAM reduced APs by 1.3–3.4 on DUO (Table 3, p.14). Small-object recall is critical on RUOD.
3. Otherwise **drop LBAM** (V2) or merge its budget into another component. Recommendation for the user decision when V2 Stage 1 starts: not part of V1.

<a id="bpa"></a>
## 3. Boundary-Preserving Attention (BPA)

**AVX specification (PROJECT_DIRECTION §5.4):** receive intermediate/fused features → lightweight conv branch for edge-sensitive responses → spatial attention map emphasising boundary/detail regions → combine with semantic features → to head. **No auxiliary edge-supervision loss in the first version.**

| Closest mechanism | Shared idea | Genuine difference | Insertion | Cost |
|---|---|---|---|---|
| **SBAM (YOLO-CAB)** | Learned conv branches extract boundary-related responses (Eq. 3). Spatial mask σ(Conv7×7[avg; max]) (Eq. 4). Combined with the input via a learnable-α residual (Eq. 5). No edge operator, no edge supervision (§3.3) | None identified in the AVX spec `[INTERPRETATION]` | **Same**: P3–P5 before the head, in YOLOv13n, on RUOD | Not extractable |
| **SAB / CBAM spatial attention** (in AFRM, Eq. 3, p.7) | σ(conv([avg; max])) spatial mask | Not boundary-specific | AFRM pre-processing | Tiny |
| **AFRM AKG** (Eqs. 6–7, p.7–8) | Explicit low/high-frequency kernel decomposition W = W̄ + Ŵ to emphasise edges/texture | AKG re-weights kernel frequency components, not a spatial attention map | Neck | Part of AFRM |

**Verdict: SUBSTANTIAL OVERLAP.**
- Evidence: every element of the AVX spec appears in SBAM (§3.3, Eqs. 3–5, Fig. 4) in the same baseline, dataset and position `[STATED]`. Being "lightweight" does not differentiate it, because SBAM is also a light conv + spatial-mask block. The review lists edge-aware/attention refinement in fusion necks as common (p.16, Fig. 13 p.24) `[STATED]`.

**What would need to change to become distinct** `[INFERRED-OPPORTUNITY]`:
1. **Explicit, constrained high-pass prior:** compute the boundary response with a **fixed or constrained** difference operator on features (e.g. depthwise Sobel/Laplacian kernels, or F − AvgPool₃(F)) rather than a free learned conv. Then gate it with a spatial mask. Distinct from SBAM's learned branches. **Must be checked** against MAW-YOLOv11's MSEIS edge-selection module and CAR-YOLO's wavelet edge restoration (search leads S7, unread) and against AFRM's AKG high-frequency residual (Eq. 6). Likely **INCREMENTAL**.
2. **Box-derived boundary supervision:** RUOD has box labels only. A pseudo-target such as a box-border band could supervise the attention map. PROJECT_DIRECTION §5.4 forbids edge supervision in the first version, so this would be a separate, later, user-approved experiment.
3. If neither is pursued, V3 can only be framed as a **replication of SBAM-style attention** in our protocol, not as a contribution.

<a id="loss"></a>
## 4. Category-aware localization objective

**AVX specification (PROJECT_DIRECTION §5.5):** reproduce the baseline loss → verify the MCAWIoU formula → candidate category-aware objective behind a flag → bounded, stable weighting → log per-category statistics → compare against the same model with the baseline loss. *"Do not invent the MCAWIoU equation."*

| Closest mechanism | Shared idea | Genuine difference | Cost |
|---|---|---|---|
| **MCAWIoU (YOLO-CAB)** | Per-category difficulty estimated online (EMA of class IoU, Eq. 6) → bounded weight W_box(c) = 1 + β·σ(D_c/τ) (Eq. 7) on the IoU loss (Eq. 9) | None identified in the AVX purpose statement | Training-time only |
| **WIoU v3** ([tong2023wiou](literature_review.md#tong2023wiou), abstract) | Dynamic non-monotonic focusing of the box loss | WIoU is per-sample (outlier degree), not per-category | Training-time only |
| **α-IoU, IoU-balanced, Unified-IoU** (search S6, snippets, `[UNVERIFIED]`) | Re-weight the box loss by sample quality/IoU | Not category-level | — |

**Verdict: SUBSTANTIAL OVERLAP.**
- Evidence: the AVX objective's defining property (category-level difficulty → bounded localisation weight) is MCAWIoU's defining property (YOLO-CAB §3.4, Eqs. 6–9) `[STATED]`. MCAWIoU alone **lowered** mAP50:95 (51.8 vs 52.1 baseline, as reported by YOLO-CAB in the text) `[STATED]`, so the idea is not established as beneficial for strict localisation.
- Implementation caution: the MCAWIoU formula is **only partially verified** (R_wiou undefined in §3.4; γ, β, τ not reported; Eq. 7 rendering ambiguous). Under PROJECT_DIRECTION §5.5, any V4 objective must be **separately named** and must not claim to be MCAWIoU.

**What would need to change to become distinct** `[INFERRED-OPPORTUNITY]`:
1. **Weight on a different difficulty signal:** for example, a per-class **scale-normalised** localisation error, or per-class DFL distribution entropy (box uncertainty), instead of EMA-IoU. Needs a literature check (uncertainty-weighted box losses exist in general detection).
2. **Decouple from WIoU:** apply category weighting to the baseline's own box loss (whatever the Ultralytics loss in the YOLOv13 repo is; not yet verified) to isolate the category effect that YOLO-CAB confounds with R_wiou.
3. Or frame V4 honestly as a **controlled replication** of category-aware weighting, which has value given YOLO-CAB's negative mAP50:95 ablation and absent seed statistics.

---

<a id="overall-assessment"></a>
## Overall assessment `[INTERPRETATION]`

- **[RISK-001](../tracking/risks.md#risk-001) is confirmed by primary evidence.** YOLO-CAB (same baseline, same dataset, published 2 Jun 2026) already covers the LACFM, BPA and loss directions. LBAM duplicates the YOLOv13n neck.
- A defensible contribution is unlikely to come from the modules as currently specified. Realistic options for the user:
  - (a) **Re-scope as a rigorous controlled study:** multi-seed, cost-aware, on the official RUOD test split, of which context/boundary/loss mechanisms actually help YOLOv13n at the nano scale. Include negative results. YOLO-CAB reports single runs, a non-ablated baseline modification and a custom split, so a careful replication has value.
  - (b) **Revise each module** along the "what would need to change" paths above, accepting another research cycle per module.
  - (c) A combination: V1 as (a); later versions revised per (b).
- This is a recommendation for the user to decide. It changes no scope by itself.

<a id="option-c"></a>
## 5. Option C components (Cycle 2, after [DEC-003](../tracking/decisions.md#dec-003))

Sources and access levels: [novelty_option_c.md §3](novelty_option_c.md#candidates). Specs: [REC-003](architecture_research.md#rec-003), [REC-004](architecture_research.md#rec-004), [REC-005](architecture_research.md#rec-005).

| AVX component | Closest existing mechanism(s) | Shared idea | Genuine difference | Insertion (AVX vs existing) | Cost comparison | Overlap verdict |
|---|---|---|---|---|---|---|
| **DE** (degradation estimator) | UADet η(x) (§3.3, Eqs. 8–12) | Parameter-free image statistics: luminance mean/std, colour cast, edge strength | DE is a **spatial map** at stride 8 (5 ch), not a global 4-vector. It uses the Laplacian, not Sobel. It feeds kernel selection and edge gating, not FiLM | UADet: global, before the RT-DETR encoder. AVX: input → consumers at P3–P5 | Both ≈ 0 params | **SUBSTANTIAL OVERLAP** as a standalone idea. Only its *use* (below) can differ |
| **LACFM-DC** | LSKNet spatial selection (Eqs. 5–10); SKNet; CALSK; UADet FiLM; DeCoDet depth-conditioned kernels (Eqs. 3–4); DyAqua-YOLO GAP-conditioned dynamic kernels | Input-adaptive receptive field; cue-conditioned modulation | **Per-pixel softmax selection among parallel DW 3/5/7 branches, driven by an explicit degradation map.** LSK/SK/CALSK/DyAqua use generic features. UADet uses a global vector and a channel affine. DeCoDet uses depth (head, generated kernels) | AVX: backbone P3–P5 before HyperACE. LSK: backbone blocks. DeCoDet: detection head | AVX ≈ 0.15 M est. DeCoDet within 34.6 M (VFNet-R50) | **INCREMENTAL** (defensible only if [H-003](research_questions.md#h-003) holds) |
| **DC-EP** | MIP-YOLO11 MCEA Sobel branch (Eq. 1); SBAM (Eqs. 3–5); CBAM-style SAB | Fixed Sobel edge features; spatial mask σ(conv[avg; max]) at the detection levels | The mask also receives the **degradation embedding**. Edge features come from a fixed operator on the **Detect-input features** with a λ = 0 residual. MIP-YOLO11 is unconditioned; SBAM has learned branches and no fixed operator | AVX: P3/P4 Detect inputs (head-side only). SBAM: P3–P5 before the head. MCEA: inside YOLO11 blocks | AVX ≈ 0.02 M est. MIP-YOLO11 total +1.03 M (reported) | **INCREMENTAL** (defensible only if [H-005](research_questions.md#h-005) holds) |
| **CABW** (V3 loss) | MCAWIoU (YOLO-CAB §3.4, Eqs. 6–9) | Per-class EMA-IoU difficulty → bounded box-loss weight | Decoupled from WIoU. Ratio-to-mean weight clipped to [1−β, 1+β]. Box/DFL only (classification unchanged) | Loss only | Zero inference cost | **SUBSTANTIAL OVERLAP** → replication-labelled |

**Combined option-C claim `[INTERPRETATION]`:** a recombination of published elements (UADet + DeCoDet + LSK + MIP-YOLO11). The only technical difference is a spatially resolved explicit degradation map that drives receptive-field selection and edge gating. The agent spec §9.4 conditions are met for a **proposed INCREMENTAL** contribution: documented search, ≥ 3 closest mechanisms compared, a technical (not naming) difference, and falsifiable ablations (V1-u, V2-u). It is **not** a novel or DISTINCT contribution, and it is unvalidated.

<a id="could-not-verify"></a>
## Could not verify (this document)

- YOLO-CAB internals beyond the HTML text (exact CALSK layers, DWConv_seq kernels, α init, γ/β/τ, R_wiou, BCE weighting). **Page numbers not available** for YOLO-CAB and YOLOv13.
- Cost of CALSK and SBAM (Table 6 is an image).
- LSKNet's internal mechanism (abstract only). LSKNet may be an even closer match to CALSK; not assessed.
- BiFPN details (cited via FEAPN's reference list only).
- Search leads S4–S7 (MAW-YOLOv11 MSEIS, CAR-YOLO, BGLE-YOLO EMC, DyAqua-YOLO, α-IoU, Unified-IoU): not read. Any could move a verdict.
- The novelty search was shallow (one engine plus arXiv). It must be re-run with Scholar, Semantic Scholar and forward citations of YOLO-CAB and FEAPN before any novelty statement.

## Links

- **Depends on:** [literature_review.md](literature_review.md), [PROJECT_DIRECTION.md §5](../../PROJECT_DIRECTION.md), [RISK-001](../tracking/risks.md#risk-001), [DEC-001](../tracking/decisions.md#dec-001)
- **Also depends on (v0.2):** [novelty_option_c.md](novelty_option_c.md), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004)
- **Used by:** [architecture_research.md](architecture_research.md) ([REC-001](architecture_research.md#rec-001) superseded; [REC-003](architecture_research.md#rec-003), [REC-004](architecture_research.md#rec-004), [REC-005](architecture_research.md#rec-005)), [performance_targets.md](performance_targets.md), [research_gap_analysis.md](research_gap_analysis.md), [related_work_matrix.csv](related_work_matrix.csv), Tracking ([traceability.md](../tracking/traceability.md))
