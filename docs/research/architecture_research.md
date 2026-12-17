# Architecture Research — Component Specifications (REC-###)

**Last updated:** 2026-12-16 · **Version:** 0.2 (Stage 1, Cycle 2) · **Change summary:** Option C adopted under the [DEC-003](../tracking/decisions.md#dec-003) rule ([novelty_option_c.md](novelty_option_c.md#verdict)). New specs [REC-002](#rec-002) (V0), [REC-003](#rec-003) (V1: degradation estimator + LACFM-DC), [REC-004](#rec-004) (V2: DC-EP edge prior), [REC-005](#rec-005) (V3: category-adaptive box weighting, replication-labelled), [REC-006](#rec-006) (V4: consolidation and ONNX deployment package). [REC-001](#rec-001) is **SUPERSEDED** by REC-003 (text kept below). Every module now satisfies the [DEC-004](../tracking/decisions.md#dec-004) ONNX constraint.

> **Nothing in this file is approved for implementation.** Development may start a version only after the user approves its REC **and** its TGT and Tracking logs the DEC (CLAUDE.md §2, Stage 1 gate). Under [DEC-004](../tracking/decisions.md#dec-004), "implementation" means code plus CPU-only tests plus a handover package. **No training runs on this PC.**
> All cost figures are **analytical estimates** from **derived** channel counts. All expected benefits are `[HYPOTHESIS]`. Paper numbers are "reported by <paper>".

---

<a id="version-map"></a>
## Version map (option C) vs PROJECT_DIRECTION §8

| AVX version | Content | REC | PROJECT_DIRECTION §8 origin |
|---|---|---|---|
| **V0** | Unmodified YOLOv13n, nc = 10, COCO-pretrained | [REC-002](#rec-002) | V0 (unchanged) |
| **V1** | V0 + degradation estimator (DE) + **LACFM-DC** at backbone taps P3/P4/P5 | [REC-003](#rec-003) | V1 (LACFM), revised per option C. The "Frequency" in the name is realised as a Laplacian-energy cue (no FFT) |
| — | **LBAM dropped** | — | V2 (LBAM): removed by DEC-003 (REDUNDANT WITH BASELINE, [architecture_comparison.md](architecture_comparison.md#lbam)) |
| **V2** | V1 (or V0 if V1 is rejected) + **DC-EP** at the Detect inputs P3/P4 | [REC-004](#rec-004) | V3 (Boundary-Preserving Attention), moved forward one slot and revised per option C |
| **V3** | Best validated architecture + **CABW** category-adaptive box weighting (training only) | [REC-005](#rec-005) | V4 (category-aware localisation). **Replication-labelled** |
| **V4** | **Consolidation**: final configuration (components that missed their TGT removed by user DEC), leave-one-out ablation, ONNX/CPU deployment package | [REC-006](#rec-006) | PROJECT_DIRECTION §9 ("remove one component from the final model") and §14 weeks 10–11 (ablation, export) |

**Needs user/Tracking action:** this renumbering changes PROJECT_DIRECTION §8 (V2 = LBAM → dropped; V3/V4 shifted; a new V4). DEC-003 authorises dropping LBAM, but the **orchestrator must update PROJECT_DIRECTION §8/§9/§11 after a DEC** (Research does not edit it). The alternative is to keep PROJECT_DIRECTION numbering with "V2 = skipped". Research recommends the map above.

**Unconditioned controls** (`-u`): V1-u and V2-u are the same modules with `cond: false`. The degradation embedding is then replaced by zeros, so parameter counts are identical. They exist **only** to test the option-C claim ([H-003](research_questions.md#h-003), [H-005](research_questions.md#h-005)) and are never shipped.

---

<a id="v0-reference"></a>
## V0 — YOLOv13n baseline reference (no module; for Development and Testing)

- **Implementation:** official repo `iMoonLab/yolov13`, branch `main`, HEAD `73289949533efac82bb5f72ec19b746618656bd2` (2025-11-18) as seen on 2026-12-16 via the GitHub API. Licence AGPL-3.0. Config `ultralytics/cfg/models/v13/yolov13.yaml`, scale `n` = `[0.50, 0.25, 1024]` `[STATED]` (code).
- **Feature taps** (yaml indices) `[STATED]`; channel counts `[INTERPRETATION]` (**derived, must be confirmed by a forward pass**):

| Layer | Module | Role | Stride | Derived channels (n) | Spatial @640 |
|---|---|---|---|---|---|
| 4 | DSC3k2 | backbone P3 | 8 | 128 | 80×80 |
| 6 | A2C2f | backbone P4 | 16 | 128 | 40×40 |
| 8 | A2C2f | backbone P5 | 32 | 256 | 20×20 |
| 9 | HyperACE `from [4, 6, 8]` | global context at P4 | 16 | 128 | 40×40 |
| 12 / 13 / 14 | FullPAD_Tunnel `[6,9]` / `[4,10]` / `[8,11]` | backbone→neck gated injection | 16 / 8 / 32 | — | — |
| 23 / 27 / 31 | FullPAD_Tunnel → Detect | head inputs P3/P4/P5 | 8 / 16 / 32 | 64 / 128 / 256 | 80 / 40 / 20 |

- **Compatibility flags** `[INTERPRETATION]`: (1) the README installs **flash-attn 2.7.3 from a Linux x86_64 wheel**. [DEC-004](../tracking/decisions.md#dec-004) forbids flash-attn, so the A2C2f attention **must run and export through its non-flash path** (verify in `block.py`). (2) Paper vs yaml hyperedge count for N (4 vs argument `8`); the code governs. (3) A possible `FuseModule` channel-adjust mismatch is **unverified**. See [RISK-004](../tracking/risks.md#risk-004).

---

<a id="rec-002"></a>
## REC-002 : V0 — unmodified YOLOv13n baseline and handover harness — **DRAFT**

- **To:** Development (build), Testing (L1–L3, ONNX checks), Tracking (log).
- **Recommendation:** use the repo yaml unchanged except `nc: 10` (RUOD classes in the dataset-yaml order). Load COCO `yolov13n.pt` ([DEC-003](../tracking/decisions.md#dec-003)). Save the config as `configs/baseline_yolov13n.yaml`. Provide the **shared handover harness** that every later version reuses:
  1. A **pretrained-weight remapper** (`models/weight_remap.py`, name indicative). Every later version inserts layers and shifts yaml indices. Ultralytics' default name/shape intersection would then **silently skip** pretrained tensors for shifted layers. The remapper takes an explicit old→new index map and must transfer **every** V0 tensor.
  2. An **ONNX export + parity script** (opset 17, static 1×3×640×640, simplify on) and an **op allowlist checker** ([§ONNX policy](#onnx-policy)).
  3. A **CPU latency bench** (ONNX Runtime CPU EP, FP32, batch 1, 640, fixed threads, 50 warm-up + 200 timed iterations; report mean/median/p90) and an ONNX file-size report.
  4. A **training-run spec file** for the external trainer ([research_methodology.md §1](research_methodology.md#protocol)).
- **Tensor interface:** none added. Detect inputs P3/P4/P5 (derived 64/128/256 ch at 80/40/20 for 640).
- **Acceptance checks (no training):** V0-AC1 forward shapes at 640 and 320. V0-AC2 measured channel counts at layers 4/6/8/9/23/27/31 recorded in `docs/architecture.md`. V0-AC3 `model.info()` params and GFLOPs @640 recorded (the **reference** for every Δ). V0-AC4 ONNX export passes the allowlist with no flash-attn and no custom ops. ORT vs PyTorch raw-output max abs diff ≤ 1e-3. V0-AC5 CPU latency and ONNX size recorded (reference). V0-AC6 remapper self-test: V0→V0 identity map loads 100% of tensors.
- **Evidence status:** VERIFIED for the yaml structure; channel counts UNVERIFIED (derived).

---

<a id="rec-003"></a>
## REC-003 : V1 — Degradation Estimator (DE) + LACFM-DC (degradation-conditioned selective context) — **DRAFT**

- **To:** Development (spec), Testing (acceptance checks), Tracking (log). **User decision required** (REC + [TGT-V1](performance_targets.md#tgt-v1)).
- **Overlap verdict:** **INCREMENTAL** ([architecture_comparison.md §5](architecture_comparison.md#option-c); [novelty_option_c.md](novelty_option_c.md#verdict)). Without the degradation input, the module is an LSK/SK-style selective-kernel unit (SUBSTANTIAL OVERLAP). The only defensible difference is the **spatial degradation map driving the selection**. That difference must be shown by V1 vs V1-u.

### Research motivation
- Underwater degradation is **spatially non-uniform**: haze and blur grow with distance, and illumination is uneven ([PROJECT_DIRECTION §2](../../PROJECT_DIRECTION.md)). `[INTERPRETATION]` A larger local receptive field may help where local contrast and high-frequency energy are low, and a small one where detail is intact.
- Published pieces: global image statistics → bounded FiLM on P3–P5 (UADet §3.3, Eqs. 8–15, `[STATED]`). A spatial cue → position-specific kernels (DeCoDet §4.1, Eqs. 3–4, depth cue, `[STATED]`). Spatial kernel selection from pooled maps (LSKNet §3.3, Eqs. 6–8, `[STATED]`). Static DW multi-scale + Sobel in YOLO11n on RUOD (MIP-YOLO11, Eq. 1, `[STATED]`). Effect sizes: CALSK +1.9 mAP50 over YOLOv13n on RUOD (reported by YOLO-CAB, single run, custom split).

### Exact problem addressed
Fixed and globally selected receptive fields at P3–P5 ignore **where** the image is degraded. `[INTERPRETATION]`

### Mechanism — part A: Degradation Estimator `DegradationEstimator` (no learnable parameters)
Input: the network input I ∈ ℝ^{B×3×H×W}, RGB in [0, 1] after Ultralytics pre-processing (**Development must verify the channel order is RGB at the model input**). H and W are multiples of 32.
1. Luma: Y = 0.299·R + 0.587·G + 0.114·B (fixed 1×1 conv, 3→1, no bias, buffer weights).
2. With AP₈ = AvgPool(kernel 8, stride 8):
   - μ = AP₈(Y)
   - σ = sqrt(ReLU(AP₈(Y²) − μ²) + 1e-6)
   - c₁ = AP₈(R − G)
   - c₂ = AP₈(B − G)
   - h = AP₈(|L ∗ Y|), where L = [[0,1,0],[1,−4,1],[0,1,0]] is a fixed 3×3 conv with zero padding 1.
3. D = concat[μ, σ, c₁, c₂, h] ∈ ℝ^{B×5×H/8×W/8}. **Output of the DE layer.**
4. Each consumer pools D to its own resolution with AvgPool(f, f), f = D.H / X.H ∈ {1, 2, 4} (an integer for any input that is a multiple of 32; constant under static-shape export). It then embeds the result: E = SiLU(BN(Conv1×1_{5→m}(Pool_f(D)))), with **m = 8**.
- **Note:** letterbox and mosaic padding (value 114/255) reads as "σ = 0, h = 0" (maximally hazy). Because the map is local, this affects only the padded cells. That is one reason for a spatial map instead of UADet's global vector. `[INTERPRETATION]`

### Mechanism — part B: `LACFM_DC` at one tap (X ∈ ℝ^{B×C×H×W})
1. U_k = BN_k(DWConv_{k×k}(X)) for k ∈ {3, 5, 7}. Stride 1, "same" padding, groups = C, no bias. Branches are **parallel**.
2. S = U₃ + U₅ + U₇. Q = concat[mean_c(S), max_c(S), E] ∈ ℝ^{B×(2+m)×H×W}. If `cond: false`, E is replaced by **zeros** (same parameters, no degradation information).
3. A = softmax_k(Conv3×3_{(2+m)→3}(Q)) ∈ ℝ^{B×3×H×W}, so Σ_k A_k = 1 per pixel. This is **per-pixel branch selection**, softmax rather than LSK's per-kernel sigmoid.
4. V = Σ_k A_k ⊙ U_k (A_k broadcast over channels).
5. **Y = X + λ · BN_o(Conv1×1_{C→C}(V))**, where λ is a learnable scalar.

### Initialisation (identity at start)
- **λ = 0**, so Y ≡ X and the V1 forward pass equals V0 exactly with the COCO weights. This mirrors the baseline's `FullPAD_Tunnel` gate initialised to 0.0 (code).
- The selection conv's weight and bias are 0 → A_k = 1/3 (uniform) at start.
- Other layers use PyTorch/Ultralytics defaults. At step 0 only λ receives a gradient (∂L/∂W = λ·(…) = 0). This is expected and is how FullPAD's gate works. Testing checks it (AC-4).
- λ is a plain parameter. **Development must record** which Ultralytics optimizer group it falls in (weight decay or not) and treat it exactly like FullPAD's `gate`.

### Parser requirement (flagged per Development [MSG-006](../comms/inbox/research.md#msg-006) constraint 1)
This spec needs **three things the stock `parse_model` does not support** for custom modules. Each needs a parser patch or wrapper, kept in AVX code and not as an upstream edit:
- (a) `ImageTap`: output channels = 3 (the input).
- (b) `DegradationEstimator`: **not channel-preserving** (3 → 5).
- (c) `LACFM_DC` and `DC_EdgePrior`: **two inputs** `[X, D]`, with output channels = channels of X (`c2 = ch[f[0]]`).

Module arguments are passed verbatim (constraint 2), so the n-scale channels (128/128/256; 64/128 for DC-EP) are written explicitly in the yaml. All modules keep the channels of X (constraint 3: FuseModule needs C(P3) = C(P4) and C(P5) = 2·C(P4)).

### Insertion point (YOLOv13n yaml) and tensor interfaces
Illustrative, not code. Final indices are Development's.
- **Index 0:** `ImageTap` (identity; output = input image, 3 ch). All original layers shift by +1. Backbone P3/P4/P5 become layers 5/7/9.
- **After the backbone:** `DegradationEstimator` with `from: 0` → D (5 ch, stride 8).
- **Three `LACFM_DC` layers** with `from: [5, DE]`, `[7, DE]`, `[9, DE]`.
- **HyperACE** re-pointed to the three LACFM_DC outputs. **Tunnels** (orig. 12/13/14) re-pointed: orig. `[6,9]` → `[LACFM_P4, HyperACE]`, `[4,10]` → `[LACFM_P3, …]`, `[8,11]` → `[LACFM_P5, …]`.
- **Unchanged:** the sequential backbone path (orig. 5 ← 4, 7 ← 6) still uses the **unrefined** features, and the Detect inputs (number, order, strides).

| Tap (orig. layer) | X in (derived) | D pooled (f) | Out | Verified? |
|---|---|---|---|---|
| P3 (4) | B×128×80×80 | B×5×80×80 (f = 1) | B×128×80×80 | derived; statically confirmed by Development (MSG-006); forward pass pending |
| P4 (6) | B×128×40×40 | B×5×40×40 (f = 2) | B×128×40×40 | same |
| P5 (8) | B×256×20×20 | B×5×20×20 (f = 4) | B×256×20×20 | same |
| DE | B×3×640×640 | — | B×5×80×80 | by construction |

### Cost (ESTIMATE, analytical; derived C)
Params per tap = 83C (DW) + 6C (3 BN) + 56 (embedding: 40 + BN 16) + 273 (selection conv) + C² (PW) + 2C (BN_o) + 1 (λ) = **C² + 91C + 330**.
MACs per tap ≈ (C² + 94C + 320)·H·W. BN is folded at inference; elementwise operations are counted as one MAC.

| Tap | C | H·W | Params | MACs |
|---|---|---|---|---|
| P3 | 128 | 6,400 | 28,362 | 183.9 M |
| P4 | 128 | 1,600 | 28,362 | 46.0 M |
| P5 | 256 | 400 | 89,162 | 36.0 M |
| DE | — | 409,600 (full res) | 0 | ≈ 8.5 M |
| **Total** | | | **≈ 0.146 M (≈ +5.9% of 2.5 M)** | **≈ 0.274 G MACs ≈ 0.55 GFLOPs (≈ +8.6% of 6.4)** |

Assumptions: derived channels; GFLOPs = 2 × MACs (Ultralytics/thop convention, **not verified in this repo**; thop may not count pooling or elementwise ops, so the measured Δ may be lower). Percentages are against the COCO-reported N figures (2.5 M / 6.4 GFLOPs, reported by YOLOv13). **Binding comparison: measured V0 with nc = 10.** Latency is not estimated: depthwise 7×7 at 80×80 is memory-bound on ARM/x86 CPUs.

### ONNX compatibility (ops used)
DE: Conv (fixed weights), Slice/Split, Sub, Mul, AveragePool, Relu, Sqrt, Abs, Concat. LACFM_DC: Conv (incl. depthwise, group = C), BatchNormalization (folded on export), ReduceMean, ReduceMax, Concat, Softmax, Mul, Add, Sigmoid (SiLU = x·σ(x)). **No FFT/DFT, no DeformConv, no GridSample, no flash-attn, no custom op.** Export needs static spatial shapes (the pooling factor f becomes a constant); dynamic H/W axes are not supported for this module.

### Config flags
Module `LACFM_DC` args: `[c, cond=True, kernels=(3,5,7), m=8, lambda_init=0.0]`. Module `DegradationEstimator` (no args), `ImageTap` (no args). Model yaml files: `configs/aquavision_v1_lacfm_dc.yaml` and `configs/aquavision_v1u_lacfm_dc_uncond.yaml` (identical except `cond=False`).

### Acceptance checks for Testing (no training; CPU)
- **AC-1 Shapes:** unit test on random X at the three tap shapes (B = 2) plus matching D → output shape == input shape. Full model at 640×640 and 320×320 → Detect output shapes identical to V0's.
- **AC-2 Identity at init:** V0 and V1 both loaded with COCO weights (V1 via the remapper), eval mode, same input → raw Detect outputs max abs diff ≤ 1e-5 (FP32). Unit level: Y == X exactly when λ = 0.
- **AC-3 Weight transfer:** the remapper loads into V1 **the same number of tensors** as into V0, and every mapped tensor is bit-identical.
- **AC-4 Gradient flow:** one train-mode forward/backward on a synthetic batch (random images + random boxes) through the repo loss. λ.grad is finite and ≠ 0. With λ temporarily set to 0.1, every trainable LACFM_DC parameter has a finite, non-zero gradient. DE/luma/Laplacian kernels are buffers (no grad) and are unchanged after an optimizer step.
- **AC-5 Conditioning:** with random module weights and λ = 0.1, two different D maps with the same X → different outputs (`cond: true`). With `cond: false` → outputs **exactly equal**.
- **AC-6 Bounds:** Σ_k A_k = 1 ± 1e-6 and A ∈ [0, 1].
- **AC-7 Budget:** module params equal C² + 91C + 330 for the **measured** C (exact). Whole-model Δparams and ΔGFLOPs (`model.info()`, 640) within the [TGT-V1](performance_targets.md#tgt-v1) cost budget. V1 and V1-u have identical parameter counts.
- **AC-8 ONNX:** export (opset 17, static 640) with **non-trivial weights** (λ = 0.1, random selection weights, so the module is not a pass-through). `onnx.checker` passes. Op types ⊆ allowlist. ORT CPU vs PyTorch: module ≤ 1e-4, model ≤ 1e-3 max abs diff.
- **AC-9 DE analytics:** for a uniform grey image: σ ≈ 0, h = 0 (interior cells), c₁ = c₂ = 0, μ = value. For a vertical step edge: h > 0 only in cells touching the edge. For an all-zeros or all-ones image: no NaN/Inf anywhere in the model.
- **AC-10 CPU latency and size:** ONNX Runtime CPU bench (harness from REC-002) on this PC for V0 and V1; ONNX file size. Compare with the budget. **This is allowed under DEC-004** (inference only, no training).

### Hypotheses / experiments / targets
[H-002](research_questions.md#h-002) (V1 vs V0), [H-003](research_questions.md#h-003) (V1 vs V1-u) · [EXP-002](research_methodology.md#exp-002), [EXP-003](research_methodology.md#exp-003) · [TGT-V1](performance_targets.md#tgt-v1).

### Risks and failure modes
- **Statistics confound content with degradation** (sand has low h, dark animals have low μ). The selection may learn content cues and not degradation cues, so V1 ≈ V1-u. This is the most likely failure of the claim. `[INTERPRETATION]`
- Redundancy with DSC3k2's 7×7 DW kernels and HyperACE → **null effect** vs V0.
- λ stays ≈ 0 (block unused). Log λ and the A_k statistics per tap (RCA check).
- P3 cost dominates (PW 128² at 80×80). If over budget, the documented fallback is to drop the P3 tap. That is a **revision needing a DEC**, not a silent change.
- Weight-remap error → V1 starts from partly random weights → unfair comparison (caught by AC-3).
- ARM CPU latency of DW 7×7 (Raspberry Pi not measurable now; "not measured").

### Evidence status
**PARTIALLY VERIFIED.** Mechanism lineage verified (LSKNet Eqs. 5–10 from v2 HTML; UADet Eqs. 8–15 and DeCoDet Eqs. 2–5 from full-text HTML; MIP-YOLO11 Eq. 1). Insertion points verified from the yaml. Channels derived. Benefit unverified.

### Date / version
2026-12-16, v0.2, DRAFT, not approved.

---

<a id="rec-004"></a>
## REC-004 : V2 — DC-EP (degradation-conditioned fixed-Sobel edge prior) — **DRAFT**

- **To:** Development, Testing, Tracking. **User decision required** (REC + [TGT-V2](performance_targets.md#tgt-v2)). Starts only after V1 closes.
- **Overlap verdict:** **INCREMENTAL** ([architecture_comparison.md §5](architecture_comparison.md#option-c)). The fixed Sobel branch exists in MIP-YOLO11 (Eq. 1). Spatial-mask boundary attention at P3–P5 exists in SBAM (YOLO-CAB §3.3). The distinct element is the **degradation-map-conditioned gate**, tested by V2 vs V2-u.
- **Base:** V1 if [TGT-V1](performance_targets.md#tgt-v1) is met. Otherwise V0 + DE (the DE is required by DC-EP and is kept even if LACFM_DC is rejected; this is a documented dependency).

### Research motivation
Blur and scattering weaken object contours ([PROJECT_DIRECTION §2, §5.4](../../PROJECT_DIRECTION.md)). A **fixed** gradient operator gives a stable, parameter-free edge response (MIP-YOLO11 uses Sobel for "stable prior responses", `[STATED]`). `[HYPOTHESIS]` How much of that response helps depends on local degradation: edges may be worth amplifying where they are weak but present, and are noise where contrast is very low.

### Mechanism (`DC_EdgePrior`, at one level, X ∈ ℝ^{B×C×H×W})
1. G = |S_x ∗ X| + |S_y ∗ X|, where S_x = [[−1,0,1],[−2,0,2],[−1,0,1]] and S_y = S_xᵀ are **fixed depthwise** kernels (groups = C, buffers, padding 1). The L1 magnitude avoids sqrt at 0.
2. P = BN(Conv1×1_{C→C}(G)).
3. E = SiLU(BN(Conv1×1_{5→8}(Pool_f(D)))), as in REC-003 (own embedding, m = 8). With `cond: false`, E = 0.
4. M = σ(Conv3×3_{(2+m)→1}(concat[mean_c(G), max_c(G), E])) ∈ ℝ^{B×1×H×W}.
5. **Y = X + λ_e · (M ⊙ P)**, with λ_e a learnable scalar.
- **Excluded:** edge supervision (PROJECT_DIRECTION §5.4), learned edge kernels, a P5 level (20×20 contours are coarse; anti-complexity). A P5 flag exists but defaults to off and needs a DEC to enable.

### Initialisation
λ_e = **0** → identity (V2 ≡ base version at start). Gate and projection use defaults. Sobel kernels are fixed buffers.

### Insertion point and interfaces
The outputs of the FullPAD tunnels that feed Detect (V0 layers **23** (P3) and **27** (P4); shifted in V1/V2). A new layer `DC_EdgePrior` with `from: [tunnel_P3, DE]` and `[tunnel_P4, DE]`. **Detect is re-pointed** to `[EP_P3, EP_P4, tunnel_P5]`. The tunnel outputs keep feeding the bottom-up path unchanged (layer 24 ← 23 etc.), so DC-EP is a **head-side refinement only**.

| Level | X in (derived) | D pooled (f) | Out | Verified? |
|---|---|---|---|---|
| P3 | B×64×80×80 | B×5×80×80 (1) | B×64×80×80 | statically confirmed (MSG-006); forward pass pending |
| P4 | B×128×40×40 | B×5×40×40 (2) | B×128×40×40 | same |

DC_EdgePrior is a two-input module and needs the same parser patch as REC-003 (c).

### Cost (ESTIMATE)
Params per level = C² + 2C (BN) + 56 (embedding) + 91 (gate) + 1 = **C² + 2C + 148**. MACs ≈ (C² + 26C + 130)·H·W.
P3: 4,372 params, 37.7 M MACs. P4: 16,788 params, 31.7 M MACs. **Total ≈ 21.2 k params (≈ +0.9%), ≈ 69 M MACs ≈ 0.14 GFLOPs (≈ +2.2%)** vs the COCO-reported N figures.

### ONNX ops
Conv (depthwise fixed + 1×1 + 3×3), Abs, Add, ReduceMean, ReduceMax, Concat, Sigmoid, Mul, AveragePool, BatchNormalization (folded). Allowlist-compliant.

### Config flags
`DC_EdgePrior` args `[c, cond=True, m=8, lambda_init=0.0]`. Yaml files `configs/aquavision_v2_dcep.yaml` and `configs/aquavision_v2u_dcep_uncond.yaml`. P5 is not inserted unless a DEC says so.

### Acceptance checks (no training)
AC-1 to AC-10 as in REC-003, applied to `DC_EdgePrior`: shapes; identity at init vs the **base version** (≤ 1e-5); weight transfer from the base checkpoint layout; gradient flow (λ_e.grad ≠ 0; with λ_e = 0.1 all trainable params get gradients; the Sobel buffers get none); `cond` on/off behaviour; M ∈ (0, 1); params exactly C² + 2C + 148 per level; ONNX allowlist and parity; CPU latency and size. **Plus AC-11 Sobel sanity:** on a feature map with a vertical step, G > 0 only at the step columns.

### Hypotheses / experiments / targets
[H-004](research_questions.md#h-004), [H-005](research_questions.md#h-005) · [EXP-004](research_methodology.md#exp-004), [EXP-005](research_methodology.md#exp-005) · [TGT-V2](performance_targets.md#tgt-v2).

### Risks
Edge amplification of seabed texture (coral, sand) → more false positives (watch precision). Redundancy with the DS blocks' 7×7 kernels. Small effect size within seed noise. M saturating at 0 or 1 (log its mean and std).

### Evidence status
PARTIALLY VERIFIED (operators verified in MIP-YOLO11, SBAM, UADet; benefit unverified). 2026-12-16, v0.2, DRAFT.

---

<a id="rec-005"></a>
## REC-005 : V3 — CABW (Category-Adaptive Box Weighting), training-only, **replication-labelled** — **DRAFT**

- **To:** Development, Testing, Tracking. **User decision required** (REC + [TGT-V3](performance_targets.md#tgt-v3)).
- **Overlap verdict:** **SUBSTANTIAL OVERLAP** with MCAWIoU (YOLO-CAB §3.4, Eqs. 6–9) ([architecture_comparison.md §4](architecture_comparison.md#loss)). Framed as a **controlled replication of the category-aware weighting concept**, **separately named, not MCAWIoU** (PROJECT_DIRECTION §5.5). It decouples the category weight from WIoU, which YOLO-CAB confounds with it.
- **Value of the replication `[INTERPRETATION]`:** YOLO-CAB reported MCAWIoU alone **lowered** mAP50:95 (52.1 → 51.8, single run). A 3-seed controlled test on the same baseline family answers whether category weighting helps hard classes without hurting strict localisation.

### Mechanism (our own design; not YOLO-CAB's equation)
Applies to the repo's existing detection loss. Development statically confirmed it ([MSG-006](../comms/inbox/research.md#msg-006)): `v8DetectionLoss` with BCE classification, **CIoU** box and DFL (reg_max 16), TAL assigner (topk 10, α 0.5, β 6.0), gains box 7.5 / cls 0.5 / dfl 1.5. The `target_scores` weighting inside `BboxLoss` still needs to be read in code before implementation.
1. For each training batch, for each foreground anchor i with assigned class c_i and IoU_i (prediction vs target, already computed by the loss): ū_c = mean IoU_i over i with c_i = c (only classes present in the batch).
2. EMA (training-state buffer, saved in the checkpoint): m_c ← γ·m_c + (1 − γ)·ū_c, with **γ = 0.99** and m_c initialised from the first observation. γ is **our choice**; YOLO-CAB's γ is not reported.
3. Difficulty d_c = 1 − m_c. Weight **w_c = clip(d_c / mean_{c'} d_{c'}, 1 − β, 1 + β)**, with **β = 0.5**. The mean is over classes with an EMA value.
4. The per-anchor box and DFL weights become `target_scores.sum(-1)[fg] × w_{c_i}`. The **classification loss is unchanged** (one variable at a time).
5. **Warm-up:** w ≡ 1 for the first 3 epochs (the EMA still updates). With **β = 0, the loss is exactly the baseline loss.**
- **No inference change:** the parameter count, graph and ONNX file are identical to the base architecture.

### Config flags
Training hyperparameters (added to the train cfg with defaults that reproduce the baseline): `cabw_beta: 0.0` (off) / `0.5` (V3), `cabw_ema: 0.99`, `cabw_warmup_epochs: 3`. Per-epoch logging of w_c and m_c per class.

### Acceptance checks (no training)
L-1: with β = 0, the loss equals the baseline loss on the same batch (≤ 1e-7 relative). L-2: w_c ∈ [1 − β, 1 + β]. L-3: classes absent from a batch keep their EMA. A batch with no foreground gives no NaN. L-4: the exported ONNX graph is identical (same op list, same param count) with and without CABW. L-5: EMA buffers survive checkpoint save/resume. L-6: the per-class log file is written.

### Hypotheses / experiments / targets
[H-006](research_questions.md#h-006) · [EXP-006](research_methodology.md#exp-006) · [TGT-V3](performance_targets.md#tgt-v3).

### Risks
Up-weighting low-IoU classes may raise mAP50 but lower mAP50:95, as reported for MCAWIoU. EMA noise with rare classes. Interaction with the TAL assigner (weights are applied after assignment). Evidence status: PARTIALLY VERIFIED (concept verified in YOLO-CAB; repo loss unverified). 2026-12-16, v0.2, DRAFT.

---

<a id="rec-006"></a>
## REC-006 : V4 — Consolidation, leave-one-out ablation and ONNX/CPU deployment package — **DRAFT**

- **To:** Development (final config, export package), Testing (parity and latency), Tracking.
- **No new module.** The final configuration is V3's architecture and loss **minus every component whose TGT was missed and that the user decided to drop** (each recorded as a DEC at version close).
- **Deliverables:**
  1. `configs/aquavision_v4_final.yaml`.
  2. A **leave-one-out** ablation design for the external trainer ([EXP-007](research_methodology.md#exp-007)).
  3. An ONNX package: opset 17, static 1×3×640×640, an op-allowlist report, ORT CPU parity on **20 fixed validation images** (trained weights from the trainer), CPU latency and ONNX size against V0 on the **same PC**, and a pre/post-processing script that matches Ultralytics.
  4. A README for the Raspberry Pi handover. It states that **Pi latency was not measured** and gives the exact ORT command to run there.
- **Acceptance checks:** V4-AC1 allowlist (no DFT/STFT/DeformConv/GridSample/custom/flash-attn ops). V4-AC2 raw-output parity ≤ 1e-3 on the 20 images. V4-AC3 ORT-based val mAP50:95 within 0.1 of PyTorch (trainer runs it). V4-AC4 budgets in [TGT-V4](performance_targets.md#tgt-v4).
- Optional, **not** in scope without a DEC: INT8 quantisation, a smaller input size for the Pi.
- 2026-12-16, v0.2, DRAFT.

---

<a id="onnx-policy"></a>
## ONNX op policy (DEC-004), shared by REC-002 to REC-006

- **Allowlist (expected sufficient):** Conv, BatchNormalization, Relu, Sigmoid, Mul, Add, Sub, Div, Abs, Sqrt, Pow, AveragePool, MaxPool, GlobalAveragePool, ReduceMean, ReduceMax, Softmax, Concat, Split, Slice, Gather, Reshape, Transpose, Resize (nearest), MatMul, Constant, Shape, Unsqueeze, Squeeze, Cast, Expand, Where, Equal, ConstantOfShape, Range, Clip, plus anything the **unmodified V0 graph** already uses (recorded at V0-AC4).
- **Forbidden:** DFT, STFT, DeformConv (and torchvision deform_conv2d), GridSample, any custom or non-default domain op, flash-attn kernels.
- Any op that is not in the allowlist and not in V0's graph needs a Research review before it is accepted.

---

## Superseded

<a id="rec-001"></a>
### REC-001 : LACFM-v1 (selective multi-scale depthwise context) for V1 — **SUPERSEDED 2026-12-16 by [REC-003](#rec-003)**
**Reason:** [DEC-003](../tracking/decisions.md#dec-003) rule → option C adopted ([novelty_option_c.md](novelty_option_c.md#verdict)). REC-001 is the **unconditioned** form of REC-003's context block (generic GAP channel selection). V1-u in REC-003 now plays its role as a control. Original text (v0.1) kept below, unchanged except for heading level.

- **To:** Development (spec), Testing (validation), Tracking (log). **User decision required.**
- **Overlap status:** **SUBSTANTIAL OVERLAP** ([architecture_comparison.md §1](architecture_comparison.md#lacfm)). The mechanism is an SKNet-style selective-kernel unit with depthwise kernels. **It must not be described as a novel module.** If approved as specified, V1 is framed as an **empirical question**: does local input-adaptive multi-scale context help YOLOv13n beyond its existing HyperACE + 7×7 DW kernels on RUOD? See [H-001](research_questions.md#h-001).
- **Alternative (not drafted):** a degradation-conditioned variant (branch weights from a high-frequency/contrast cue). This needs another research cycle and an explicit comparison with FEAPN AFRM. The user may choose it instead (option B in the message to Tracking).
- **Research motivation:** scale variation and blur in underwater images ([PROJECT_DIRECTION §2](../../PROJECT_DIRECTION.md)). Input-adaptive receptive fields are reported helpful: CALSK +1.9 mAP50 on RUOD in YOLOv13n (reported by YOLO-CAB, single run, custom split, text of §4); AFRM +0.8 mAP on DUO with TOOD (reported by FEAPN, Table 3, p.14). Both are `[STATED]`; neither is an AVX result.
- **Exact problem addressed:** fixed receptive fields at the backbone outputs P3–P5, which feed both HyperACE and the neck. `[INTERPRETATION]`
- **Mechanism (illustrative; notation defined; not code).** For input X ∈ ℝ^{B×C×H×W}:
  1. U_k = BN(DWConv_{k×k}(X)), k ∈ {3, 5, 7}, stride 1, "same" padding, groups = C. Parallel, not cascaded (contrast CALSK Eq. 1).
  2. s = GAP(U_3 + U_5 + U_7) ∈ ℝ^{B×C}; z = SiLU(W₁ s), W₁: C → C/r, **r = 4**.
  3. Branch weights a_k = softmax over k of (W₂^{(k)} z) ∈ ℝ^{B×C}, with Σ_k a_k = 1 per channel (bounded; SK-style).
  4. V = Σ_k a_k ⊙ U_k (channel-wise broadcast).
  5. Y = X + λ · BN(PWConv_{1×1}(V)), where **λ is a learnable scalar initialised to 0**, so that V1 equals V0 at initialisation. This mirrors the FullPAD gate initialisation in the baseline code.
  6. **Excluded from V1:** the optional channel/spatial refinement (PROJECT_DIRECTION §5.2 step 6) and any FFT/frequency branch. Each would be a separate later ablation (anti-complexity rule, agent spec §9.7).
- **Insertion point (YOLOv13n yaml):** side-branch refinement of the three backbone outputs. Add three LACFM layers taking layers **4, 6 and 8** as input. Re-point the consumers of those backbone features to the refined outputs: HyperACE (`from [4, 6, 8]`) and the backbone→neck tunnels (layer 12 uses 6, layer 13 uses 4, layer 14 uses 8). **The sequential backbone path (layer 5 ← 4, layer 7 ← 6) is unchanged.** Layer indices will shift. Development must update every `from` reference and assert the Detect inputs are unchanged in number, order and stride. `[INTERPRETATION]`
- **Input / output dimensions:** shape-preserving, B×C×H×W → B×C×H×W at each tap. Derived: P3 128×80×80, P4 128×40×40, P5 256×20×20 @640 (to be confirmed).
- **Expected computational overhead (ESTIMATE, analytical):** per module with C channels: DW kernels 83C, BN ≈ 8C, FC W₁+W₂ = C·C/4 + (C/4)·3C = C², PW C² → **≈ 2C² + 91C parameters**. MACs ≈ (83C + C²)·H·W (FC negligible).

  | Tap | C | H×W | Params (est.) | MACs (est.) |
  |---|---|---|---|---|
  | P3 | 128 | 6,400 | 44.4 k | 172.9 M |
  | P4 | 128 | 1,600 | 44.4 k | 43.2 M |
  | P5 | 256 | 400 | 154.4 k | 34.7 M |
  | **Total** | | | **≈ 0.24 M (≈ +9.7% of 2.5 M)** | **≈ 0.25 G MACs ≈ 0.50 GFLOPs (≈ +7.8% of 6.4)** |

  Assumptions: (i) the derived channel counts; (ii) GFLOPs ≈ 2 × MACs as in the Ultralytics convention (**not verified in this repo**); (iii) relative percentages are against the COCO-reported YOLOv13-N figures. The binding comparison is against **our measured V0** with nc = 10. Latency cannot be estimated reliably: depthwise convolutions are memory-bound and device-dependent (PROJECT_DIRECTION §5.2).
- **Difference from existing methods:** see [architecture_comparison.md §1](architecture_comparison.md#lacfm). In brief: parallel and channel-selective (vs CALSK cascaded with a spatial mask), with no per-pixel dilation or frequency guidance (vs AFRM). Same mechanism class as the SK unit.
- **Hypothesis:** [H-001](research_questions.md#h-001) (superseded).
- **Required ablations:** [EXP-002](research_methodology.md#exp-002) (V1 vs V0, 3 seeds). Optional follow-ups, only if TGT-V1 is met: (a) P3 tap removed (the cost-dominant tap); (b) a no-softmax variant (plain sum) to isolate the adaptive weighting.
- **Risks and failure modes:**
  - Redundancy with DSC3k2's existing 7×7 DW kernels and HyperACE gives a **null effect** (most likely failure). `[INTERPRETATION]`
  - With λ initialised at 0 and a short schedule, the block may stay near-identity. Testing should log the final λ values (implementation-fault check for Loop B).
  - Latency overhead at P3 (80×80, 128 ch) may exceed the budget on the local GPU.
  - Bias in the conclusion if V0 and V1 recipes differ in any way (seeds, epochs, augmentation).
- **Costs (implementation effort):** Low. One new module class, three yaml layers and re-pointed `from` indices.
- **Evidence status:** **PARTIALLY VERIFIED.** Mechanism lineage is verified (SKNet abstract; CALSK and AFRM equations from the HTML/PDF). The baseline insertion points are verified from the yaml. Channel counts are derived, not measured. Benefit unverified.
- **Date / version:** 2026-12-16, v0.1, DRAFT, not approved → SUPERSEDED v0.2.

## Could not verify (this document)
- Channel counts and spatial sizes at the taps: statically confirmed by Development (MSG-006), not yet measured by a forward pass (no Python, RISK-006).
- The Ultralytics GFLOPs convention in this repo (2 × MACs assumed; thop may skip pooling and elementwise ops).
- Whether A2C2f exports to ONNX without flash-attn (DEC-004 requires it). Development reports a manual-softmax fallback (`USE_FLASH_ATTN` can be forced False), so no blocker is expected, but this is unexecuted.
- The model-input channel order (RGB assumed for DE).
- The exact `target_scores` weighting path in `BboxLoss` (loss type confirmed statically).
- How Ultralytics' optimizer groups a scalar `nn.Parameter` (weight decay or not) in this repo.
- Unresolved novelty leads #14 and #15 ([novelty_option_c.md §6](novelty_option_c.md#could-not-verify)).

## Links
- **Depends on:** [novelty_option_c.md](novelty_option_c.md), [architecture_comparison.md](architecture_comparison.md), [literature_review.md](literature_review.md), [PROJECT_DIRECTION §5, §8, §9](../../PROJECT_DIRECTION.md), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004), [RISK-001](../tracking/risks.md#risk-001), [RISK-004](../tracking/risks.md#risk-004)
- **Also depends on:** Development [MSG-006](../comms/inbox/research.md#msg-006) (static G0 answers and parser constraints), [architecture.md](../architecture.md), [HO-001](../handoffs/HO-001_reconnaissance.md)
- **Used by:** [research_questions.md](research_questions.md) (H-002 to H-007), [performance_targets.md](performance_targets.md) (TGT-V0 to TGT-V4), [research_methodology.md](research_methodology.md) (EXP-001 to EXP-008), Development ([MSG-010](../comms/inbox/development.md#msg-010)), Testing ([MSG-011](../comms/inbox/testing.md#msg-011)), Tracking ([MSG-009](../comms/inbox/tracking.md#msg-009), [traceability.md](../tracking/traceability.md))
