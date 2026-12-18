# Literature Review — AquaVision-X

**Last updated:** 2026-12-18 · **Version:** 0.3 (Cycle 3) · **Change summary (0.3):** searches S25–S31 (RUOD citation verification; brief search for prior RUOD leakage/duplicate analyses) and the [Cycle 3 report](#cycle3-report). · **Change summary (0.2, 2026-12-16):** Cycle 2 adds the option-C novelty search (searches S9–S24, 15 candidates). Its records live in [novelty_option_c.md §3](novelty_option_c.md#candidates). Short records are added in §1b, the LSKNet mechanism is now verified, and the Cycle 2 report is in Appendix C. v0.1: initial creation; per-paper records for the four supplied papers plus the official YOLOv13 code; search log; Cycle 1 report; Could-not-verify list.

> **Evidence tags** follow the research agent spec §3: `[STATED]`, `[INTERPRETATION]`, `[INFERRED-OPPORTUNITY]`, `[HYPOTHESIS]`, `[UNVERIFIED]`, `[CONTRADICTED]`. No `[AVX-RESULT]` exists yet: no AquaVision-X experiment has been run. Every number below is **reported by the cited paper**, never an AquaVision-X result.
>
> **Scope reminder ([DEC-001](../tracking/decisions.md#dec-001)):** AquaVision-X uses RUOD only. DUO numbers that appear below are quoted only because they are the published evidence for a mechanism. No DUO experiment is designed or proposed, and no generalisation beyond RUOD is claimed ([RISK-005](../tracking/risks.md#risk-005)).

## 0. How the sources were read (access limitations, important)

| Source | Local file | How it was read in this cycle | Page refs usable? |
|---|---|---|---|
| FEAPN (JMSE 2026) | `sources/papers/2026_FEAPN_JMSE.pdf` | **Full PDF read**, all 23 pages | Yes (`p.N` = printed page "N of 23") |
| UOD YOLOv8–v12 review (Discover Computing 2026) | `sources/papers/2026_UOD_YOLOv8-v12_Survey.pdf` | **Full PDF read**, all 63 pages | Yes (`p.N` = printed "Page N of 63") |
| YOLOv13 (arXiv) | `sources/papers/2025_YOLOv13_arXiv.pdf` | The local PDF **could not be held in context**: page-wise reads failed because `pdftoppm` (poppler) is not installed, and whole-file reads were dropped by the request size limit. The paper was read from the **arXiv HTML of v2** (arxiv.org/html/2506.17733v2) and the arXiv abstract page instead. | **No.** Section, equation and table numbers only |
| YOLO-CAB (Mathematics 2026) | `sources/papers/2026_YOLO-CAB_Mathematics.pdf` | Same problem as YOLOv13. Read from the **MDPI full-text HTML** (mdpi.com/2227-7390/14/11/1927). Tables 1, 2, 4 and 6 are **images** on that page, so only numbers quoted in the running text could be extracted. | **No.** Section, equation and figure numbers only |
| Official YOLOv13 code | — (not cloned) | Read-only WebFetch of raw files on branch `main`. On 2026-12-16 the GitHub API reported HEAD = `73289949533efac82bb5f72ec19b746618656bd2` (2025-11-18, "Update README.md"). | File and class names |

The HTML pages were read through an automated fetch-and-summarise tool. Equations and numbers from YOLOv13 and YOLO-CAB are therefore transcriptions **of a summary of the HTML**, not of the PDF. They are tagged `[STATED]` with the note *(HTML)*. Anything load-bearing for implementation (especially the YOLO-CAB equations) must be re-checked against the PDF before use. See the [Could-not-verify list](#could-not-verify).

---

## 1. Per-paper records

<a id="lei2025yolov13"></a>
### [lei2025yolov13] YOLOv13: Real-Time Object Detection with Hypergraph-Enhanced Adaptive Visual Perception

**Bibliographic:** Mengqi Lei, Siqi Li, Yihong Wu, Han Hu, You Zhou, Xinhu Zheng, Guiguang Ding, Shaoyi Du, Zongze Wu, Yue Gao · arXiv preprint · 2025 · arXiv:2506.17733 (v1 21 Jun 2025; **v2 5 Sep 2025**, current) · Code: github.com/iMoonLab/yolov13 @ `7328994` (main, 2025-11-18) · Licence AGPL-3.0 (repo page).
**Verification status:** arXiv record verified (abs page). Full text read from **v2 HTML**. The local PDF was **not** readable in this session, and it is unverified whether it is v1 or v2. Code inspected (yaml, `block.py`, `conv.py`). No DOI (preprint).

#### 1. Problem and motivation `[STATED]` (HTML, Abstract, §I)
Earlier YOLO models (YOLO11 convolutions, YOLOv12 area self-attention) aggregate only locally or model pairwise correlations. They do not capture global multi-to-multi (high-order) correlations.
#### 2. Limitations of prior work addressed `[STATED]`
Pairwise-only correlation modelling, and local information flow through the backbone→neck→head pipeline.
#### 3. Methodology overview `[STATED]` (HTML, §III)
- **HyperACE**, *Hypergraph-based Adaptive Correlation Enhancement*.
- **FullPAD**, *Full-Pipeline Aggregation-and-Distribution* paradigm.
- **Depthwise-separable blocks** (DSConv, DS-Bottleneck, DS-C3k, DS-C3k2) replace large-kernel convolutions.
#### 4. Architecture and component-level design
- **Backbone** `[STATED]` (code `yolov13.yaml`): Conv(P1/2) → Conv(P2/4) → DSC3k2 → Conv(P3/8) → **DSC3k2 [layer 4, P3]** → DSConv(P4/16) → **A2C2f [layer 6, P4]** → DSConv(P5/32) → **A2C2f [layer 8, P5]**.
- **HyperACE** `[STATED]` (HTML §III-B3; code layer 9, `from [4, 6, 8]`): B3, B4 and B5 are brought to the B4 resolution and fused by a 1×1 conv. In code, `FuseModule` average-pools B3 by 2, upsamples B5 by 2 (nearest) and concatenates. The result is split channel-wise into a high-order branch (parallel **C3AH** blocks: adaptive hypergraph computation), a low-order branch (stacked **DS-C3k**) and a shortcut, then concatenated and fused by a 1×1 conv (HTML Eq. 11).
- **Adaptive hypergraph** `[STATED]` (HTML Eqs. 1–5): global context f_ctx = [avg; max] pooled. Hyperedge prototypes P = P₀ + ΔP(f_ctx). Multi-head vertex–hyperedge similarity gives a softmax participation matrix A (Eq. 4). Hypergraph conv: f_m = σ(W_e Σ_i A_{i,m} x_i), x̃_i = σ(W_v Σ_m A_{i,m} f_m) (Eq. 5). Number of hyperedges M = 4 for N (HTML). Note: the yaml passes `8` as the HyperACE `num_hyperedges` argument for all scales. **Paper–code discrepancy, unresolved** (§4.1 of the agent spec: code governs for compatibility).
- **FullPAD** `[STATED]` (HTML §III-C, Eqs. 12–13; code): HyperACE output Y is resized and projected to each level (H_i = Conv1×1(Resize(Y))), then fused by **F̃_i = F_i + γ·H_i with a learnable scalar γ**. In code, `FullPAD_Tunnel.forward` is `x[0] + self.gate * x[1]`, with `gate` initialised to **0.0**. The paper names three tunnel *types* (backbone–neck, in-neck, neck–head). The yaml instantiates **seven** `FullPAD_Tunnel` layers (indices 12, 13, 14, 18, 23, 27, 31), which matches the paper's "seven destinations" (HTML).
- **Neck** `[STATED]` (code): a PAN-style top-down path (Upsample → Concat → DSC3k2, layers 15–21) and bottom-up path (Conv s2 → Concat → DSC3k2, layers 24–30), with FullPAD tunnels injected at each stage.
- **Head** `[STATED]` (code): `Detect` on layers [23, 27, 31] (P3, P4, P5).
- **DS blocks** `[STATED]` (code): `DSConv` = depthwise k×k (groups=c_in) → pointwise 1×1 → BN → SiLU (`conv.py`). `DSBottleneck(k1=3, k2=5)` = DSConv 3×3 → DSConv k2×k2 (+residual). `DSC3k2` defaults to `k2=7`. So **7×7 depthwise kernels already exist throughout the baseline**.
- **Tensor shapes at the nano scale** `[INTERPRETATION]` (derived, not measured): yaml `scales.n = [0.50, 0.25, 1024]`. Under the standard Ultralytics channel rule (c_out × width, capped by max_channels), the channel counts would be: layer 4 (P3, stride 8) **128 ch**; layer 6 (P4, stride 16) **128 ch**; layer 8 (P5, stride 32) **256 ch**; HyperACE output **128 ch** at P4 resolution; Detect inputs P3 **64 ch**, P4 **128 ch**, P5 **256 ch**. At 640×640 input: 80×80, 40×40, 20×20. **Development must confirm these by a forward pass** (listed in Could-not-verify).
#### 5. Mathematical formulation
Eqs. 1–5 (adaptive hypergraph), 6–7 (C3AH), 8–11 (HyperACE), 12–13 (FullPAD), 14–15 (DSConv, DS-Bottleneck), all `[STATED]` (HTML). Exact symbols were not transcribed from the PDF.
#### 6. Loss and optimisation `[STATED]` (HTML §IV)
600 epochs, batch 256, 640×640, SGD, initial LR 0.01, linear decay, 3-epoch warm-up, Mosaic and Mixup. The loss formulation was **not extracted**: the paper does not appear to change the Ultralytics loss. `[UNVERIFIED]`. The loss code was not inspected in this cycle.
#### 7. Datasets `[STATED]`
MS COCO only (train2017 / val2017). **No underwater data.**
#### 8. Metrics `[STATED]`
AP50:95, AP50, AP75, FLOPs, params, latency (Tesla T4, TensorRT FP16).
#### 9. Results `[STATED]` (HTML Table I; also README)
YOLOv13-N: **6.4 GFLOPs, 2.5 M params, AP50:95 41.6, AP50 57.8, AP75 45.1, 1.97 ms**. YOLO11-N: 6.5 / 2.6 / 38.6 / 54.2 / 41.6 / 1.53 ms. YOLOv12-N: 6.5 / 2.6 / 40.1 / 56.0 / 43.4 / 1.83 ms. *Reported by YOLOv13 on COCO. Not comparable to RUOD.*
Ablation (HTML Table III, YOLOv13-S): no tunnels 47.1 / 64.1; all three tunnel types 48.0 / 65.2. Removing HyperACE costs −0.9 AP50:95 (text).
#### 10. Efficiency `[STATED]`
Training on 4× RTX 4090. Latency on a T4 with TensorRT FP16. The README installs flash-attn 2.7.3 from a Linux/CUDA wheel (see compatibility note below).
#### 11. Limitations acknowledged `[STATED]`
No limitations or future-work section in the HTML. There is a remark that more epochs cause overfitting.
#### 12. Future directions `[STATED]`
None stated.
#### 13. Agent interpretation `[INTERPRETATION]`
- The YOLOv13n baseline **already** contains (a) a bidirectional PAN neck, (b) learnable-gated cross-level feature distribution (FullPAD), (c) global context aggregation across P3–P5 (HyperACE), and (d) large depthwise kernels (DS-C3k2, k2 = 7). Every proposed AquaVision-X module must be judged against these built-in mechanisms, not only against the published underwater modules.
- **Deployment and compatibility risk:** the README installs flash-attn from a **Linux x86_64** wheel, and this PC runs **Windows 11** ([DEC-002](../tracking/decisions.md#dec-002)). Whether A2C2f falls back to standard attention without flash-attn was not verified → [RISK-004](../tracking/risks.md#risk-004) and the Development G0 recon.
#### 14. Opportunities for AquaVision-X `[INFERRED-OPPORTUNITY]`
FullPAD uses a single **scalar** gate per tunnel (code). A spatially varying gate is a possible, narrow, incremental variation (see [architecture_comparison.md](architecture_comparison.md#lbam)).
#### 15. Missing or unclear
Number of hyperedges for N (paper says 4, yaml passes 8). Loss details. Local PDF version. No underwater evaluation.

---

<a id="li2026yolocab"></a>
### [li2026yolocab] YOLO-CAB: An Efficient Deep Learning-Based Underwater Object Detection Method for Autonomous Underwater Vehicles

**Bibliographic:** Runze Li, Changdong Yu (corr.), Shuaiyu Bao, Zijian Li, Jinyi Yao · *Mathematics* (MDPI) 14(11):1927 · 2026 (published 2 Jun 2026) · DOI 10.3390/math14111927 · Code: **not stated** (only the RUOD dataset link is given).
**Verification status:** DOI and publisher page verified (MDPI HTML). Full text read **from HTML via a summarising fetch**. The local PDF was not readable in this session. **Tables 1, 2, 4 and 6 are images**, so their contents were not seen. Numbers below come from the running text only. No code.

#### 1. Problem `[STATED]` (HTML, Abstract, §1)
Low recall and poor localisation of blurred, low-contrast or ambiguous underwater targets.
#### 3. Methodology `[STATED]` (HTML §3)
Built on **YOLOv13** (§3.1). Three additions: **CALSK** (*Context-Aware Large Selective Kernel*), **SBAM** (*Spatial Boundary Attention Module*) and **MCAWIoU** (*Momentum-based Category-Aware Weighted IoU*). Expansions are as given in the HTML.
#### 4. Architecture `[STATED]` (HTML §3.1–3.3, Figs. 2–4)
- **Baseline modification (§3.1):** **four FullPAD tunnels removed**, and the DSC3k2 modules on the detection path replaced by standard C3k2, "to reduce computational redundancy". **This change is not ablated** (the ablation adds only CALSK, SBAM and MCAWIoU).
- **CALSK (§3.2, Fig. 3):** replaces standard convolutions in "the shallow layers of the backbone". Exact layers are not given. **Cascaded** depthwise convolutions U₁ = DWConv3×3(X), U₂ = DWConv5×5(U₁), U₃ = DWConv7×7,d=3(U₂) (Eq. 1). The three are fused by element-wise addition into U_fused (no explicit equation). Spatial mask M_s = σ(Conv7×7([AvgPool(U_fused); MaxPool(U_fused)])) (Eq. 2), "applied directly to the fused features". **No channel-wise or branch-wise adaptive weights** and no residual are described. LSKNet/SKNet are not cited in §3.2; SKNet is mentioned only in §4.4.
- **SBAM (§3.3, Fig. 4):** at the P3, P4 and P5 outputs before the head. F_b1 = Conv3×3(Conv1×1(F_in)), F_b2 = DWConv_seq(Conv1×1(F_in)) (Eq. 3). F_bound = [F_b1; F_b2]. M_s = σ(Conv7×7([AvgPool; MaxPool](F_bound))) (Eq. 4). **F_out = Conv1×1(F_in) + α·(M_s ⊗ F_bound)** (Eq. 5), where α is a learnable factor initialised to "a small constant" (value not reported). **No fixed edge operator** (no Sobel/Laplacian) and **no edge supervision**. The DWConv_seq kernel sizes are not reported.
- **MCAWIoU (§3.4):** per-class EMA of IoU, IoU_c^EMA(t) = γ·IoU_c^EMA(t−1) + (1−γ)·IoU_c(t) (Eq. 6). Difficulty D_c = 1 − IoU_c^EMA. W_box(c) = 1 + β·σ(D_c/τ) (Eq. 7; rendering ambiguous). W_final = Σ_c Score_c·W_box(c), where Score_c is the predicted probability for class c (Eq. 8). **L_MCAWIoU = W_final · R_wiou · L_iou** (Eq. 9), with R_wiou the WIoU non-monotonic focusing factor (**not defined in §3.4**; WIoU v3 is cited in §2.3). A "similar mechanism" weights the classification BCE (no equation). **γ, β and τ values are not reported.**
#### 6. Training `[STATED]` (HTML §4)
RTX 4090 (24 GB), PyTorch 2.1.2, 300 epochs (5 warm-up), batch 64, 640×640, SGD, LR 0.01 cosine, Mosaic 1.0, Mixup 0.1, Mosaic off for the last 10 epochs. Pretrained weights: not stated.
#### 7. Dataset `[STATED]`
**RUOD**, 14,000 images, 10 classes, **7:2:1 split (9,800 / 2,800 / 1,400)**. Whether this follows the official RUOD split is not stated. **It differs from the official 9,800 train / 4,200 test reported by FEAPN (p.11).** `[CONTRADICTED]` as a protocol: YOLO-CAB's "test" set is not the official RUOD test set. See [RISK-002](../tracking/risks.md#risk-002).
#### 9. Results `[STATED]` (HTML text; tables not seen)
- YOLOv13n baseline: **mAP50 76.3, mAP50:95 52.1**. YOLO-CAB: **mAP50 81.0, mAP50:95 55.1**. Gains +4.67 mAP50 (text), +3.0 mAP50:95, +3.7 F1. Which split (validation or test) these come from was **not determined** from the text.
- Ablation (text): +CALSK mAP50 78.2. +SBAM mAP50 78.1 / mAP50:95 53.9. **+MCAWIoU alone mAP50 78.0 / mAP50:95 51.8 (below the 52.1 baseline)**. Full model 81.0 mAP50.
- Per-class (text only): Jellyfish is the weakest class. The hard classes are sea cucumber, scallop, fish and coral. Mean EMA difficulty over epochs 250–300: holothurian 0.2831, scallop 0.2826, turtle 0.0648.
#### 10. Efficiency `[STATED]` (HTML text citing Table 6)
Baseline **6.13 GFLOPs, 4.41 ms**. YOLO-CAB **8.85 GFLOPs (+44%), 5.21 ms** on the authors' hardware. Parameter counts are not extractable from the text.
#### 11. Limitations `[STATED]`
Extreme degradation is "not fully" solved (poor visibility, camouflage, tiny objects).
#### 12. Future work `[STATED]`
Multi-object tracking, sonar fusion, sea trials, cross-domain adaptation.
#### 13. Agent interpretation `[INTERPRETATION]`
- This paper is the **closest prior work to AquaVision-X**: same baseline (YOLOv13n), same dataset (RUOD) and the same three ideas (multi-scale context, boundary attention, category-aware loss). It directly threatens the novelty of LACFM, BPA and the category-aware loss ([RISK-001](../tracking/risks.md#risk-001)).
- The confound in its baseline modification (removing FullPAD tunnels and swapping DSC3k2 → C3k2, not ablated) means its module-level gains cannot be cleanly attributed.
- MCAWIoU alone **reduced** mAP50:95 in the authors' own ablation. Category-aware weighting may help recall/mAP50 while hurting strict localisation. This should be pre-registered as a risk for V4.
- Single run, no seed variance reported (as far as the text shows). Significance unknown.
#### 15. Missing or unclear
Table contents. Exact CALSK insertion layers. DWConv_seq kernels. α, γ, β, τ values. Score_c normalisation. R_wiou formula. Classification weighting formula. Parameter counts. Split used for the reported numbers. Code.

---

<a id="tian2026feapn"></a>
### [tian2026feapn] FEAPN: Feature Enhancement and Alignment Pyramid Network for Underwater Object Detection

**Bibliographic:** Wei Tian, Guojun Wu (corr.) · *J. Mar. Sci. Eng.* 2026, 14, 671 · DOI 10.3390/jmse14070671 · Received 12 Feb 2026, accepted 1 Apr 2026, published 3 Apr 2026 · CC BY (p.1) · Code: not stated.
**Verification status:** Full PDF read (23 pp.). DOI printed on every page; DOI resolution not separately tested. No code.

#### 1. Problem `[STATED]` (p.1–2, §1)
Blur, uneven illumination and noise. FPN variants have fixed receptive fields and fuse by simple addition/concatenation, which causes noise accumulation and misalignment.
#### 3. Methodology `[STATED]` (p.5–6, §3.1, Fig. 2)
ResNet-50 (ImageNet-pretrained) → neck with **AFRM** (*Adaptive Feature Refinement Module*) on each level (P3–P6) → **DFAM** (*Dual-path Feature Alignment Module*) between adjacent levels → 1×1 conv → TOOD task-aligned head.
#### 4–5. Architecture and equations `[STATED]`
- **AFRM (§3.2, p.6–9, Figs. 3–4):** a parallel **CAB** (Eq. 1–2: σ(f¹ˣ¹(GAP)+f¹ˣ¹(GMP)) ⊗ F) and **SAB** (Eq. 3–4: σ(f⁵ˣ⁵([AvgPool; MaxPool])) ⊗ F), summed with the input, F_pre = F_in ⊕ F_c ⊕ F_s (Eq. 5). This feeds **FADC** (frequency-adaptive dilated conv, after ref. [16] Chen et al. CVPR 2024). **Adaptive Kernel Generation**: W = W̄ + Ŵ (Eq. 6), W_ada = α·W̄ + β·Ŵ, with α and β learned by an FC net (Eq. 7). DFT of F_pre (Eq. 8), B = 3 octave bands [0,1/4], [1/4,1/2], [1/2,1] (p.9), selection maps S_b (Eq. 9) → dense dilation map D̂ → adaptive dilated conv on F_pre (Eq. 10). The difference from [16] is that dilation is applied to the **original** features, with frequency selection used **only as guidance** (p.9).
- **DFAM (§3.3, p.9–11, Fig. 5):** **SAM** (low→high): P^u = Upsample(f¹ˣ¹(P_{i+1})) (Eq. 11), offsets Δ = f([P^u; C_i]) (Eq. 12), deformable conv (Eq. 13), "similar to FaPN [31]". **SEM** (high→low): F_out = C_i ⊗ σ(f¹ˣ¹(f_dw³ˣ³(P′) ⊕ f_dw³ˣ³(C_i))) (Eq. 14).
#### 6. Training `[STATED]` (§4.3, p.12)
MMDetection 3.3.0, input 1333×800, 12 epochs, batch 2, SGD LR 2×10⁻³ (×0.1 at epochs 8 and 11), single RTX 4090. **All compared methods were re-trained** with their official code at 12 epochs in MMDetection 3.3.0.
#### 7. Datasets `[STATED]` (§4.1, p.11)
DUO (6,671 / 1,111). **RUOD: 14,000 images, 9,800 train / 4,200 test, 10 classes** (holothurian, echinus, scallop, starfish, diver, coral, fish, jellyfish, cuttlefish, turtle).
#### 8. Metrics `[STATED]` (§4.2, p.11–12)
COCO mAP, mAP50, mAP75, mAP_S/M/L (MMDetection area thresholds), params, GFLOPs. No latency.
#### 9. Results `[STATED]`
- **RUOD (Table 2, p.13):** TOOD (R-50) **0.572 / 0.837 / 0.627**, APs 0.188. **FEAPN 0.591 / 0.856 / 0.649**, APs 0.173, APm 0.454, APl 0.646. UDMDet 0.578 / 0.847.
- **Ablation (Table 3, p.14; DUO only):** TOOD 0.659. +SEM 0.667. +SAM 0.669 (APs −1.3). +AFRM 0.667 (+0.8; params 36.2 → 61.7 M, GFLOPs 207.9 → 229.1). +AFRM w/o AKG 0.665. +AFRM w/o FS 0.667. +AFRM+SAM 0.672 (APs 0.491, −3.4 vs AFRM). +AFRM+SEM 0.675. FEAPN 0.683 (67.1 M, 238.6 GFLOPs).
- **Neck comparison (Table 6, p.16; DUO):** +PAFPN 0.666. +NAS-FPN 0.645. +DyHead 0.662. +FaPN 0.654. FEAPN 0.683.
#### 10. Efficiency `[STATED]`
**FEAPN 67.1 M params, 238.6 GFLOPs** (Table 1, p.12). AFRM alone adds **+25.5 M params** to TOOD (Table 3). This is orders of magnitude above the nano-scale budget.
#### 11. Limitations `[STATED]` (§5, p.20)
(1) Extra parameters and compute versus lightweight one-stage detectors, which hinders real-time AUV use. (2) **Manually specified frequency-band boundaries** in AFRM. (3) No cross-dataset testing.
#### 12. Future work `[STATED]` (p.20–21)
Model compression / lightweight design. Extending frequency-adaptive mechanisms to other underwater perception tasks.
#### 13. Agent interpretation `[INTERPRETATION]`
- FEAPN's RUOD numbers come from a two-stage-scale framework (MMDetection, 1333×800, 12 epochs) and are **not comparable** to YOLOv13n at 640 ([RISK-002](../tracking/risks.md#risk-002)).
- Its module ablation is on **DUO only**. The RUOD effect of each module is not reported. Effect sizes are TOOD/ResNet-50 effects and may not transfer to a 2.5 M-parameter detector.
- The SAM small-object penalty (APs −1.3 / −3.4, Table 3) is direct evidence that deformable alignment can **hurt** small objects. This is relevant to any LBAM alignment design.
- AFRM's "frequency" component is guidance-only. Removing it (w/o FS) does not change overall mAP (0.667 vs 0.667, Table 3), so the published evidence for a frequency benefit is weak on DUO.
#### 14. Opportunities `[INFERRED-OPPORTUNITY]`
FEAPN's own stated gap is a **lightweight** realisation of adaptive refinement and alignment (§5 limitations 1 and 2). That is the gap AquaVision-X's "lightweight" framing targets. It is only defensible if the lightweight modules are not equivalent to CALSK/SBAM (see [architecture_comparison.md](architecture_comparison.md)).
#### 15. Missing or unclear
RUOD ablation. Latency. Seeds/variance. Code.

---

<a id="tiwari2026review"></a>
### [tiwari2026review] Recent advancements in underwater object detection with YOLOv8–YOLOv12: a structured review

**Bibliographic:** Akanksha Tiwari, Pradeep Kumar Singh, Palak Mahajan (corr.) · *Discover Computing* (2026) 29:460 · DOI 10.1007/s10791-026-10271-1 · Received 3 Dec 2025, accepted 11 Jun 2026, published online 23 Jul 2026 (p.61) · CC BY 4.0.
**Verification status:** Full PDF read (63 pp.). Secondary source: used for discovery and context only, **never as primary evidence for a module claim**.

- **Scope `[STATED]`** (p.1, §2): PRISMA-guided review of YOLOv8–v12 underwater detectors (optical and side-scan sonar), searching 2020–2025. **YOLOv13 is not covered.**
- **Internal inconsistencies `[CONTRADICTED]`** (reduce reliability):
  - Study counts: the text (p.13) says 104 records + 12 additional → 88 unique → 34 included. Fig. 6 (p.13) says 9 other sources and 99 after de-duplication. The contributions list (p.8) says "eighty-eight primary studies".
  - Table 11 (DUO, p.37) and Table 12 (RUOD, p.38) list Liu et al. [1] with **identical mAP50 and mAP50:95** (69.2/69.2 and 66.8/66.8), which is implausible.
  - Ding et al. [12] is listed as RUOD 86.1 / 60.8 in Table 5 (p.28) but under DUO in Table 11 (p.37).
  - RUOD is expanded as "Robotic Underwater Object Detection" in Table 15 (p.50) and "Real-world Underwater Object Detection" in Appendix 1 (p.57).
- **RUOD numbers relevant to V0 sanity `[STATED]`** (reported by the review, which quotes primary papers under heterogeneous protocols): Table 12 (p.38): FasterNet-YOLOv8 mAP50 86.8; YOLOv8-DGF 87.7; RCF-YOLO 84.9; YOLOv8 + RFCA + DCNv3 DyHead "+1.9% / +2.9% over baseline". Table 5 (p.28): Ding et al. [12] (lightweight enhanced YOLOv8n with Pro-MSRCR input enhancement) RUOD mAP50 86.1, mAP50:95 60.8. The review itself warns (p.36) that cross-study comparison is unreliable because of differing splits, preprocessing, hardware and protocols.
- **Gaps stated `[STATED]`** (§7, p.41; §13, p.56): limited cross-domain validation, sparse embedded/deployment metrics, extreme turbidity, inconsistent splits and reproducibility.
- **Agent interpretation `[INTERPRETATION]`:** useful for its catalogue of context, attention and loss variants (LSKA, DyHead, WIoU v3, NWD, MPDIoU). Edge-aware fusion is listed as a YOLOv11 deployment focus (Fig. 13, p.24). Multi-scale large-kernel or selective-kernel context is a **common** motif in underwater YOLO work (p.20, p.51), which weakens any novelty claim for LACFM.

---

### Generic mechanisms consulted for the overlap analysis (abstract-level verification only)

| Key | What was verified | Where |
|---|---|---|
| <a id="li2019sknet"></a>`li2019sknet` | Selective Kernel Networks, X. Li, W. Wang, X. Hu, J. Yang. arXiv:1903.06586 v2. Comments field: CVPR 2019. Mechanism (abstract): **multiple branches with different kernel sizes fused by softmax attention computed from the branches**, so the receptive field adapts to the input. | arXiv abs page |
| <a id="li2023lsknet"></a>`li2023lsknet` | Large Selective Kernel Network for Remote Sensing Object Detection, Y. Li et al. arXiv:2303.09030 v2. "Dynamically adjust its large spatial receptive field" (abstract). **Cycle 2: mechanism verified from v2 HTML.** A sequential DW kernel decomposition with growing kernel and dilation (Eqs. 1–3). 1×1 conv per branch (Eq. 4). Channel-avg and channel-max pooling (Eq. 6) → conv F^{2→N} → sigmoid gives one spatial mask per kernel (Eqs. 7–8). Masked sum → conv → S, and Y = X ⊙ S (Eqs. 9–10). | arXiv abs page; v2 HTML (Cycle 2) |
| <a id="tong2023wiou"></a>`tong2023wiou` | Wise-IoU, Z. Tong et al. arXiv:2301.10051 v3. Dynamic non-monotonic focusing based on an "outlier degree" (abstract). **Formula NOT verified.** | arXiv abs page |

---

<a id="cycle2-records"></a>
### 1b. Cycle 2 sources (degradation-conditioned detection; option-C search)

Short records. The full match analysis (E1–E4 criteria, access level, what matches and what differs) is in [novelty_option_c.md §3](novelty_option_c.md#candidates). All numbers are "reported by <paper>".

| Key | Venue / ID | Access | Key verified content |
|---|---|---|---|
| <a id="wang2026uadet"></a>`wang2026uadet` | JMSE 14(16):1532, 2026 | MDPI full-text HTML | **UDFM** (§3.3, Eqs. 8–15): raw-RGB statistics η = [1−μ_Y, σ_Y, κ_C, 1−μ_E] (Sobel edge strength), min–max normalised. Per-scale MLP → bounded γ, β (tanh, 0.2/0.1) → FiLM on P3–P5 (Eq. 15 printed ambiguously). VBDR boundary refinement is training-only (Eqs. 17–22). RT-DETR-L; TrashCan, J-Litter; params/GFLOPs not reported; no code |
| <a id="zeng2026aquayolo26"></a>`zeng2026aquayolo26` | Symmetry 18(9):1442, 2026 | MDPI full-text HTML | Turbidity scalar τ (GAP → MLP → sigmoid, weak R/B-ratio proxy loss), used **only in training label assignment**. UWBN backbone normalisation. YOLO26n 2.46 M / 6.2 GFLOPs; Jetson Orin NX TensorRT FP16 45.1 FPS; code on GitHub |
| <a id="qu2026mipyolo11"></a>`qu2026mipyolo11` | JMSE 14(6):572, 2026 | MDPI full-text HTML | MCEA: DW 3×3/5×5 multi-scale branch + **fixed Sobel** branch (Eq. 1) in YOLO11n. DUO main; RUOD generalisation. 3.61 M / 10.7 GFLOPs vs YOLO11n 2.58 M / 6.3. No degradation conditioning |
| <a id="li2025dyaquayolo"></a>`li2025dyaquayolo` | Front. Mar. Sci. 12, 2025 | Frontiers full-text HTML | Dynamic kernel weighting (GAP → 2-layer MLP → softmax over expert kernels). DUO only; no explicit degradation estimate |
| <a id="feng2024hazydet"></a>`feng2024hazydet` | arXiv 2409.19833 v2 | arXiv HTML | DeCoDet: predicted depth (Metric3D pseudo-labels, SIRLoss) → Depth-Conditioned Kernel, position-specific K×K×G kernels modulating head features (§4.1, Eqs. 2–4). No haze estimate. VFNet-R50, 34.6 M / 225 GFLOPs |
| <a id="liu2022iayolo"></a>`liu2022iayolo` | AAAI 2022 (arXiv comments), arXiv 2112.08088 v3 | arXiv abs | CNN-PP predicts DIP filter parameters from the downsampled image (input enhancement), trained jointly with YOLOv3 |
| <a id="fu2023hdp"></a>`fu2023hdp` | arXiv 2308.12738 v1 | arXiv abs | Heavily-degraded prior learned with a residual feature transference module. Plug-in to CNN feature extractors |
| <a id="zhang2025unidetd"></a>`zhang2025unidetd` | arXiv 2506.12324 v2 | arXiv HTML | Degradation-representation encoder assists detection via a "degradation-guided fuse" (mechanism not specified). YOLOX-S; VOC-derived weather sets |
| <a id="becker2026degradationmanifolds"></a>`becker2026degradationmanifolds` | arXiv 2602.18394 v2 (ACCV 2026 per arXiv) | arXiv abs | Contrastive degradation embedding head used for self-awareness scoring, not for modulation |

---

## 2. Thematic synthesis (Cycle 1) `[INTERPRETATION]`

1. **Multi-scale context:** three verified mechanisms already cover input-adaptive receptive fields: SKNet (parallel kernels + softmax branch attention), CALSK (cascaded DW 3/5/7-d3 + spatial mask, inside YOLOv13n on RUOD) and AFRM (per-pixel adaptive dilation + CAB/SAB). The YOLOv13n baseline itself already has 7×7 DW kernels (DSC3k2) and global high-order context (HyperACE).
2. **Cross-scale fusion:** the baseline is already bidirectional (PAN) with gated distribution (FullPAD, scalar gate initialised at 0). DFAM adds explicit alignment (deformable SAM) and semantic re-weighting (SEM). SAM hurts APs on DUO.
3. **Boundary/spatial attention:** SBAM and CBAM-style SAB both use σ(conv([avg; max])) spatial masks. SBAM is applied at P3–P5 before the head, with no edge operator and no edge supervision.
4. **Category-aware localisation:** MCAWIoU uses per-class EMA-IoU difficulty weighting on top of WIoU. Alone, it reduced mAP50:95 in its own ablation (reported by YOLO-CAB).
5. **Comparability:** published RUOD numbers use at least three incompatible protocols: official 9,800/4,200 split in MMDetection (FEAPN), a 7:2:1 custom split (YOLO-CAB), and heterogeneous protocols (review). → [RISK-002](../tracking/risks.md#risk-002).

---

## Appendix A — Search log

| # | Date | Engine / DB | Query | Filters | Relevant hits | Notes |
|---|---|---|---|---|---|---|
| S1 | 2026-12-16 | WebSearch (general) | `YOLO-CAB underwater object detection autonomous underwater vehicles Mathematics MDPI 2026 CALSK SBAM MCAWIoU` | none | 1 | Located the MDPI record for YOLO-CAB |
| S2 | 2026-12-16 | WebSearch | `FEAPN Feature Enhancement and Alignment Pyramid Network underwater object detection JMSE AFRM DFAM` | none | 1 (aggregator) | Superseded by the local PDF |
| S3 | 2026-12-16 | WebSearch | `underwater object detection survey YOLOv8 to YOLOv12 2026` | none | 0 direct | Local PDF used instead |
| S4 | 2026-12-16 | WebSearch | `underwater object detection YOLO multi-scale depthwise convolution 3x3 5x5 7x7 adaptive branch weights context module` | none | 4 leads `[UNVERIFIED]` | BGLE-YOLO (EMC module), DyAqua-YOLO, MAS-YOLOv11, SPMamba-YOLO. Not read; to be checked in Cycle 2 |
| S5 | 2026-12-16 | WebSearch | `YOLOv13 underwater object detection improved RUOD 2026` | none | 2 | YOLO-CAB (RUOD). IFEM-YOLOv13 (J-EDI dataset, not RUOD) `[UNVERIFIED]` lead |
| S6 | 2026-12-16 | WebSearch | `class-aware adaptive IoU loss category difficulty weighting bounding box regression object detection` | none | 5 leads | α-IoU, IoU-balanced loss, Unified-IoU, AIoU, HCRAL: all **sample-quality** weighting, none per-category (snippet level, `[UNVERIFIED]`) |
| S7 | 2026-12-16 | WebSearch | `edge-aware boundary attention module lightweight YOLO underwater detection spatial attention` | none | 3 leads | MAW-YOLOv11 (MSEIS edge-selection module), CAR-YOLO (wavelet edge restoration), DPSA (YOLOv10) `[UNVERIFIED]` |
| S8 | 2026-12-16 | arXiv abs | 1903.06586, 2303.09030, 2301.10051, 2506.17733 | — | 4 | Metadata verified |

| <a id="s25"></a>S25 | 2026-12-18 | WebSearch | `Rethinking general underwater object detection: Datasets, challenges, and solutions Neurocomputing` | none | 1 | RUOD dataset paper located; metadata then checked at the Crossref API (S26) |
| S26 | 2026-12-18 | Crossref API; Semantic Scholar API; GitHub | `api.crossref.org/works/10.1016/j.neucom.2022.10.039`; S2 `DOI:10.1016/j.neucom.2022.10.039`; `github.com/xiaoDetection/RUOD` | — | 1 | **RUOD citation VERIFIED** (title, 8 authors, Neurocomputing 517:243–256, Jan 2023, Elsevier). S2 lists year 2022 (online date) and DBLP key journals/ijon/FuLFCFYZL23; the RUOD repo BibTeX matches title/authors/journal. Full text not read |
| <a id="s27"></a>S27 | 2026-12-18 | WebSearch | `RUOD dataset duplicate images train test overlap leakage underwater object detection` | none | 0 RUOD-specific | Only generic leakage work (e.g. Ramos et al., arXiv 2508.17416, which names no underwater dataset on its abstract page) |
| S28 | 2026-12-18 | WebSearch | `"RUOD" near-duplicate OR "data leakage" OR "duplicated images" test set underwater benchmark` | none | 0 RUOD duplicate audits; 2 related | **RUOD-R** (Awad et al., IEEE Access 14, 2026, DOI 10.1109/ACCESS.2026.3685121, Crossref-verified): a re-annotation of RUOD (annotation quality, not duplicates, per its landing page). Wille et al., arXiv 2607.10575 v2 (domain-aware benchmarking, annotation quality; abstract page does not mention RUOD or duplicates). Snippet-level: the DUO paper (arXiv 2106.05681) reports many near-duplicates in URPC; an AQUA20 duplicate audit (snippet only, `[UNVERIFIED]`) |
| S29 | 2026-12-18 | WebSearch | `underwater object detection datasets audit duplicates annotation errors DUO URPC RUOD label noise analysis` | none | 0 RUOD duplicate audits | Confirms URPC/DUO dedup history (snippet level); no RUOD audit found |
| S30 | 2026-12-18 | WebSearch; Crossref; MTU repository; arXiv abs | `"RUOD-R" re-annotated benchmark underwater object detection arXiv`; RUOD-R landing page; arXiv 2607.10575 | — | 1 | RUOD-R landing page/abstract mention no duplicates, overlap or leakage. **RUOD-R full text not read** |
| S31 | 2026-12-18 | GitHub issues | `github.com/xiaoDetection/RUOD/issues` | all issues | 0 | One issue ("Data format issues", closed 2023); no duplicate or leakage report visible from the titles |

**Step-5 search limitations (S25–S31):** a brief search only (general engine, Crossref, Semantic Scholar metadata, arXiv abstract pages, GitHub). **Not done:** Google Scholar, a forward-citation scan of the RUOD paper (Semantic Scholar lists 349 citing works), IEEE Xplore full text, and the RUOD-R full text. Recorded as [GAP-005](research_gap_analysis.md#gap-005) with status UNCERTAIN.

**Search limitations:** single general-purpose engine plus arXiv. Google Scholar, Semantic Scholar, IEEE Xplore and forward citation search were **not** run in this cycle. The novelty searches S4–S7 are **shallow**. No gap is declared OPEN on their basis (see [research_gap_analysis.md](research_gap_analysis.md)). Re-run before any submission milestone.

---

## Appendix B — Cycle 1 report (2026-12-16)

- **New sources:** 4 supplied papers, official YOLOv13 code @ `7328994`, 3 generic mechanisms (abstract level).
- **Conclusions:** all four proposed AquaVision-X components have close published equivalents. Three have equivalents inside YOLO-CAB, which uses the same baseline and dataset. LBAM is largely redundant with the YOLOv13n neck (verdicts in [architecture_comparison.md](architecture_comparison.md)).
- **New risks:** [RISK-001](../tracking/risks.md#risk-001) confirmed by evidence. Additional technical risk: flash-attn Linux wheel vs a Windows host. Protocol risk: RUOD has no official validation split.
- **Open questions:** see [Could-not-verify](#could-not-verify) and [performance_targets.md](performance_targets.md).

<a id="cycle2-report"></a>
## Appendix C — Cycle 2 report (2026-12-16)

- **Trigger:** the [DEC-003](../tracking/decisions.md#dec-003) direction rule (option-C novelty search) and the [DEC-004](../tracking/decisions.md#dec-004) constraints (no local training; ONNX-only ops; no flash-attn, FFT or deformable conv).
- **Searches:** S9–S24, logged in [novelty_option_c.md §5](novelty_option_c.md#search-log) (this review's search log continues there).
- **New sources:** 9 verified entries added to [references.bib](references.bib). 2 unresolved leads (Multimedia Systems "degradation adaptive transformer"; TriMARF-Net). 1 unread lead (EDFF-YOLO).
- **Changed conclusions:**
  - **Degradation-statistics → feature conditioning is already published** (UADet, Aug 2026, with nearly the same statistics). Option C is therefore at most **INCREMENTAL**.
  - No verified work conditions **receptive-field selection** or a **fixed edge prior** on an explicit degradation estimate, so the DEC-003 verdict is NO VERIFIED MATCH → option C adopted, with framing conditions.
  - AFRM-style FFT frequency guidance is excluded by DEC-004.
- **New risks:** the novelty window is closing fast (two degradation-aware underwater detectors were published in Aug 2026). The DE statistics may confound content with degradation. Remapping pretrained weights is required whenever yaml indices shift.
- **Open questions:** the unresolved leads; UADet's ablation size; whether the YOLOv13 A2C2f attention exports to ONNX without flash-attn.

<a id="cycle3-report"></a>
## Appendix D — Cycle 3 report (2026-12-18, autonomous-run step 5)

- **Trigger:** [TR-005](../test_reports/TR-005.md) leakage audit ([MSG-051](../comms/inbox/research.md#msg-051)); [IF-010](../tracking/status.md#if-010) (RUOD citation).
- **New sources:** `fu2023ruod` (RUOD dataset paper, Crossref-verified) and `awad2026ruodr` (RUOD-R re-annotation, Crossref-verified, landing page/abstract only) added to [references.bib](references.bib). Searches S25–S31 above.
- **Findings `[INTERPRETATION]`:**
  - No published train/test duplicate or leakage analysis of RUOD was found in a brief search ([GAP-005](research_gap_analysis.md#gap-005), UNCERTAIN). Calling the audit a contribution needs a fuller search first.
  - RUOD annotation quality **is** already studied: RUOD-R reports many missed instances and imprecise boxes in the original labels (`[STATED]`, landing page). Our TR-005 finding (224/405 byte-identical cross-split pairs carry different labels) is consistent with that, but it is a different measurement; whether RUOD-R reports it was not checked (full text not read).
- **Consequences:** clean-subset test results ([DEC-016](../tracking/decisions.md#dec-016)) are a **secondary analysis**; the official test split stays primary. The label inconsistency on duplicated images limits how far any mAP gap between duplicated and clean test images can be interpreted.
- **Open questions:** fuller search (Scholar, forward citations of the RUOD paper, RUOD-R full text) before any contribution claim.

<a id="could-not-verify"></a>
## Could not verify (this document)

1. **Local PDFs of YOLOv13 and YOLO-CAB were not read** (poppler missing; whole-file reads exceeded the context limit). All YOLOv13/YOLO-CAB content comes from publisher/arXiv HTML via a summarising fetch tool. **No page numbers** are given for these two papers.
2. Which arXiv version (v1 or v2) the local `2025_YOLOv13_arXiv.pdf` is.
3. YOLO-CAB **Tables 1, 2, 4 and 6** (images): full baseline/variant rows, precision/recall/F1, parameter counts, per-class AP.
4. Exact YOLO-CAB equation forms (Eqs. 5 and 7 flagged ambiguous in the HTML). The values of α, γ, β and τ. The R_wiou formula. The classification-weight formula. Which split the reported numbers come from.
5. YOLO-CAB CALSK insertion layers and SBAM DWConv_seq kernel sizes (not reported).
6. YOLOv13 hyperedge count for N (paper: 4; yaml argument: 8). YOLOv13 loss implementation (not inspected).
7. YOLOv13n channel counts and spatial sizes at each layer: derived from the yaml, **not measured**.
8. A WebFetch summary of `block.py` suggested a possible channel mismatch in `FuseModule` when `channel_adjust=True`. **Unverified**; Development should read the code directly.
9. Whether YOLOv13 runs on Windows without flash-attn (A2C2f attention fallback).
10. The WIoU formula (abstract-level check only). *(Cycle 2: the LSKNet mechanism is now verified from v2 HTML.)*
13. *(Cycle 2)* The unresolved/unread novelty leads and the UADet details listed in [novelty_option_c.md §6](novelty_option_c.md#could-not-verify).
11. Search-result leads S4–S7 (BGLE-YOLO, DyAqua-YOLO, MAS-YOLOv11, MAW-YOLOv11, CAR-YOLO, IFEM-YOLOv13, α-IoU, Unified-IoU): not read.
12. DOI resolution for FEAPN, YOLO-CAB and the review was not separately tested (FEAPN and the review DOIs are printed in the PDFs; the YOLO-CAB DOI is shown on the publisher page).

## Links

- **Depends on:** [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md), [research agent spec](../../.claude/agents/research.md), [DEC-001](../tracking/decisions.md#dec-001), [DEC-002](../tracking/decisions.md#dec-002), [RISK-002](../tracking/risks.md#risk-002), sources in `sources/papers/`
- **Used by:** [architecture_comparison.md](architecture_comparison.md), [performance_targets.md](performance_targets.md), [architecture_research.md](architecture_research.md), [research_gap_analysis.md](research_gap_analysis.md), [related_work_matrix.csv](related_work_matrix.csv), [references.bib](references.bib)
