# Novelty Search — Option C (degradation-estimate-conditioned context and edge prior)

**Last updated:** 2026-12-16 · **Version:** 1.0 (Stage 1, Cycle 2) · **Change summary:** New document. It defines option C, fixes the match criteria, logs the search, records 14 candidates and gives the DEC-003 verdict.

> **Origin:** [DEC-003](../tracking/decisions.md#dec-003) direction rule: *"run a novelty search on option C (degradation-estimate-conditioned context and edge prior; LBAM dropped). If no published work matches it, adopt option C. If a match is found, use option A (controlled replication) and label it as such."* [DEC-004](../tracking/decisions.md#dec-004) adds a hard constraint: every module must export to ONNX for a future Raspberry Pi, so no flash-attn, no FFT and no deformable convolution.
> **Evidence tags** follow agent spec §3. Every number below is "reported by <paper>". None is an AquaVision-X result.

---

<a id="definition"></a>
## 1. Option C, defined precisely (fixed before the search)

Option C has four parts (exact specs: [REC-003](architecture_research.md#rec-003) and [REC-004](architecture_research.md#rec-004)).

| Part | What it is |
|---|---|
| **C-1 Degradation estimator (DE)** | A **parameter-free, explicit, spatially resolved** descriptor computed from the **network input image** with fixed ONNX-friendly operators. At stride 8 it gives D ∈ ℝ^{B×5×H/8×W/8}, with five channels: local luminance mean μ, local luminance contrast σ (a haze/contrast cue), two local chroma offsets R−G and B−G (colour-cast cues), and local Laplacian energy h (a blur/high-frequency cue; the only "frequency" content, with no FFT). The map is average-pooled to strides 16 and 32. Each consumer embeds it with its own 1×1 conv (5→8). |
| **C-2 Conditioned context (LACFM-DC)** | At the YOLOv13n backbone taps P3/P4/P5, parallel depthwise 3/5/7 branches are combined by a **per-pixel softmax selection**. The selection is computed from the channel-pooled branch response **plus the embedded degradation map**. Residual gate λ starts at 0. |
| **C-3 Conditioned edge prior (DC-EP)** | At the Detect inputs P3/P4: **fixed depthwise Sobel** gradients of the feature, a learned 1×1 projection, and a **spatial gate computed from edge statistics plus the embedded degradation map**. Residual gate λ starts at 0. |
| **C-4 Plug-in points** | DE reads the input image through an identity tap at index 0. LACFM-DC refines backbone layers 4/6/8 before HyperACE and the FullPAD tunnels. DC-EP refines the FullPAD→Detect outputs (V0 layers 23/27). LBAM is **dropped**. |

The **defining claim** of option C is that an **explicit, interpretable degradation estimate** chooses, **per location**, (i) the receptive field of a context branch and (ii) how strongly a fixed-operator edge prior is injected. That is the property tested for novelty.

<a id="criteria"></a>
## 2. Match criteria (fixed before candidates were reviewed)

Elements:
- **E1:** the detector computes an **explicit degradation estimate**. This means an interpretable statistic or map (contrast/haze, colour cast, blur, transmission) or an explicitly trained degradation embedding, computed inside the detection pipeline at inference.
- **E2:** the estimate **conditions internal detector feature modules** at inference (FiLM, gating, kernel/branch selection, dynamic kernels). It does not only enhance the input image, assign labels or weight the loss.
- **E3:** the conditioned module is **(i) a multi-scale context / receptive-field selection** or **(ii) an edge/boundary prior on features**.
- **E4:** the task is object detection (bounding boxes) under underwater or comparable degradation.

Verdicts:
- **MATCH:** one published work satisfies **E1 + E2 + E3 (i or ii) + E4**. The core mechanism of option C would then be published, and combining the two parts would add only incrementally.
- **PARTIAL:** a work satisfies some elements but not all of E1–E3. Examples: an E1 estimate that drives only input enhancement or label assignment; E1+E2 that modulate generic features; or E2+E3 driven by generic features or a non-degradation cue.
- **NO MATCH:** no element of the defining claim.
- **UNRESOLVED:** the work could not be read well enough to decide.

**Mapping to DEC-003, stated in advance:** only **MATCH** triggers option A. PARTIAL does **not**. However, every PARTIAL becomes a mandatory comparison row, and option C may then be framed as an **INCREMENTAL** contribution at most (agent spec §9.3). It must never be called "first" or "novel" without qualification.

---

<a id="candidates"></a>
## 3. Candidates (verified citation, match analysis)

Access level: **F** = publisher or arXiv full-text HTML read through a summarising fetch. **A** = abstract or abs page only. **S** = search snippet only (not verified).

| # | Work (key) | Access | E1 | E2 | E3 | E4 | Verdict | What matches / what differs |
|---|---|---|---|---|---|---|---|---|
| 1 | **UADet**, Wang, Liu, Zhang & Zhang, *JMSE* 14(16):1532, 18 Aug 2026, DOI [10.3390/jmse14161532](https://www.mdpi.com/2077-1312/14/16/1532) (`wang2026uadet`) | F | **yes** | **yes** | **no** | yes | **PARTIAL (closest)** | **Matches** `[STATED]` (§3.3, Eqs. 8–15): a degradation vector η(x) = [1−μ_Y, σ_Y, κ_C, 1−μ_E] built from **raw-RGB image statistics**: mean luminance, luminance std, colour-cast strength, and mean **Sobel** edge strength. It is min–max normalised from training-set statistics (§4.2). A per-scale MLP gives γ_ℓ and β_ℓ, bounded by α·tanh with (α_γ, α_β) = (0.2, 0.1) (Eq. 14). These apply **FiLM-style channel-wise modulation to P3–P5** (Eq. 15). Its descriptor is almost the same as our DE statistics. **Differs:** (a) η is **one global vector per image**, broadcast spatially, whereas option C uses a **per-location map**. (b) The conditioned operation is a generic channel affine transform, **not receptive-field selection and not an edge prior**. (c) Its boundary component (VBDR, Eqs. 17–22) is a **training-time** distribution-label refinement and is **not conditioned on η**. (d) RT-DETR-L backbone; TrashCan and J-Litter data; no RUOD; params and GFLOPs not reported; no code. |
| 2 | **DeCoDet / HazyDet**, Feng et al., arXiv [2409.19833](https://arxiv.org/abs/2409.19833) v2 (May 2025) (`feng2024hazydet`) | F | no (depth, not a degradation estimate) | **yes** | partly (i) | yes (haze) | **PARTIAL** | **Matches:** a **spatially varying, position-specific kernel** generated from a predicted per-pixel cue modulates detection features (§4.1, Eqs. 2–4) `[STATED]`. **Differs:** the cue is **depth** (supervised by Metric3D pseudo-depth, SIRLoss, Eq. 5). The paper states that it does **not** estimate haze or transmission. The ASM is used only to synthesise training data (§3.1). Head-level, no edge prior, VFNet-R50 (34.6 M, 225 GFLOPs, Table 3), drone haze. `[INTERPRETATION]` Depth is a physical driver of haze (t = e^{−βd}), so this is the closest prior for "spatial degradation-related cue → local kernel". It is not an explicit degradation estimate. |
| 3 | **AquaYOLO26**, Zeng et al., *Symmetry* 18(9):1442, 27 Aug 2026, DOI [10.3390/sym18091442](https://www.mdpi.com/2073-8994/18/9/1442) (`zeng2026aquayolo26`) | F | **yes** | no | no | yes | **PARTIAL** | **Matches:** an explicit **turbidity scalar τ ∈ [0,1]** per image. It is computed by GAP of last-stage features, an MLP and a sigmoid, and weakly supervised by a red/blue-ratio proxy loss with weight 0.01 `[STATED]`. **Differs:** τ conditions **only label assignment (Turb-STAL), during training only**. The estimator is excluded from the deployed graph (Table 10). UWBN compensation uses local feature statistics, not τ. No edge or context module. YOLO26n, 2.46 M / 6.2 GFLOPs (reported). Code on GitHub (commit 89e71e6). |
| 4 | **MIP-YOLO11**, Qu, Shao, Wang & Chang, *JMSE* 14(6):572, 19 Mar 2026, DOI [10.3390/jmse14060572](https://www.mdpi.com/2077-1312/14/6/572) (`qu2026mipyolo11`) | F | no | no | **yes (i)+(ii), unconditioned** | yes | **PARTIAL** | **Matches:** the MCEA module combines a **multi-scale DW 3×3/5×5 branch** and a **fixed Sobel edge branch** (Eq. 1) in YOLO11n, and it reports **RUOD** experiments `[STATED]`. **Differs:** **no degradation estimate and no conditioning**. Branches are static, and IMCA fusion weights are learned parameters. Cost 3.61 M / 10.7 GFLOPs vs YOLO11n 2.58 M / 6.3 (reported). This is the **closest prior for the operators of C-2/C-3 without C-1**. |
| 5 | **LSKNet**, Li et al., arXiv [2303.09030](https://arxiv.org/abs/2303.09030) v2 (`li2023lsknet`) | F | no | no (generic) | **yes (i), generic** | no (remote sensing) | **PARTIAL** | **Matches:** **spatial** selection among large DW kernels. Channel-avg and channel-max pooled maps go through a conv F^{2→N}, a sigmoid gives one mask per kernel, and the masked branches are summed (§3.3, Eqs. 5–10) `[STATED]`. **Differs:** kernels are **sequential/dilated** (Eq. 3) and masks are sigmoid. **No degradation input.** The unconditioned ablation of LACFM-DC (V1-u) is deliberately LSK-like, so it isolates the effect of the degradation map. |
| 6 | **SKNet**, Li et al., arXiv [1903.06586](https://arxiv.org/abs/1903.06586) (`li2019sknet`) | A | no | no | (i) generic, channel-wise | no | **PARTIAL** | Softmax branch attention from the branches themselves. No degradation input. |
| 7 | **CALSK / SBAM (YOLO-CAB)**, `li2026yolocab` | F (HTML) | no | no | (i) and (ii), generic | yes (RUOD, YOLOv13n) | **PARTIAL** | Same baseline and dataset. Context and boundary attention are **driven by the features themselves**. No degradation estimate. SBAM uses no fixed edge operator ([architecture_comparison.md](architecture_comparison.md#bpa)). |
| 8 | **AFRM (FEAPN)**, `tian2026feapn` | F (PDF) | no (feature spectrum) | yes | (i) | yes | **PARTIAL** | Per-pixel dilation is chosen by **DFT frequency selection of the feature** (Eqs. 8–10, p.8–9) `[STATED]`. That is a property of the feature spectrum, not an explicit degradation estimate. It uses FFT, so it is **not ONNX-compatible under DEC-004**. Its frequency selection gave no DUO gain (Table 3, p.14). |
| 9 | **DyAqua-YOLO**, Li & Peng, *Front. Mar. Sci.* 12, 29 Oct 2025, DOI [10.3389/fmars.2025.1678417](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1678417/full) (`li2025dyaquayolo`) | F | no | yes (generic) | (i), generic | yes (DUO) | **PARTIAL** | Dynamic kernel weighting from **GAP → MLP → softmax** over expert kernels. The paper calls it a "dynamic coefficient generator based on the characteristics of the input samples" `[STATED]`. No explicit degradation estimate. |
| 10 | **IA-YOLO**, Liu et al., AAAI 2022 (per arXiv comments), arXiv [2112.08088](https://arxiv.org/abs/2112.08088) v3 (`liu2022iayolo`) | A | yes (implicit: CNN-PP predicts filter parameters from the downsampled image) | **no**, input image only | no | yes (fog, low light) | **PARTIAL** | Degradation-adaptive **input enhancement** (DIP filters) learned end-to-end. It does not condition feature modules. |
| 11 | **Learning Heavily-Degraded Prior (HDP)**, Fu et al., arXiv [2308.12738](https://arxiv.org/abs/2308.12738) v1 (`fu2023hdp`) | A + repo README (snippet) | partly (heavy/light-degradation regions from transmission estimates; per the repo, UDCP labels) | partly (residual feature transference) | no | yes | **PARTIAL / UNRESOLVED detail** | Uses a degradation prior to transform features. Per the abstract, it is not a context or edge module. Integration details are unverified. |
| 12 | **UniDet-D**, Zhang et al., arXiv [2506.12324](https://arxiv.org/abs/2506.12324) v2 (`zhang2025unidetd`) | F (HTML) | yes (learned degradation-representation encoder) | yes ("degradation-guided fuse", §III-A) | not stated | yes (weather, low light; no underwater) | **PARTIAL** (E3 unknown) | The paper does **not specify** the conditioning mechanism or any context or edge module. YOLOX-S. |
| 13 | **Self-aware detection via degradation manifolds**, Becker et al., arXiv [2602.18394](https://arxiv.org/abs/2602.18394) v2, ACCV 2026 per arXiv (`becker2026degradationmanifolds`) | A | yes (contrastive degradation embedding) | **no** (monitoring/self-awareness scoring) | no | yes (general) | **PARTIAL** | The embedding scores degradation. Per the abstract, it does not modulate the detector. |
| 14 | "A lightweight and degradation adaptive transformer for real-time underwater object detection", *Multimedia Systems* (Springer), URL [10.1007/s00530-026-02778-w](https://link.springer.com/article/10.1007/s00530-026-02778-w) | **S** | ? | ? | ? | yes | **UNRESOLVED** | The title and URL appeared in two search result lists. The page needs Springer authentication, and an exact-title search found no other record. **Existence and content unverified.** It could be a MATCH. |
| 15 | "TriMARF-Net … turbidity-aware fusion …", ScienceDirect PII S2590123026030136 | **S** | ? (snippet: "turbidity-aware fusion module", "input conditioning") | ? | ? | yes | **UNRESOLVED** | HTTP 403. An exact-name search returned **no record**. **Existence unverified.** Not cited in references.bib. |

Also checked and **not** relevant to E1–E3: YOLA (arXiv 2410.18398, illumination-invariant features from fixed-structure kernels; no conditioning; snippet only); ADAM-Dehaze (arXiv 2506.15837, density-routed *dehazing* before YOLOv8; snippet only); GDIP (arXiv 2209.14922, gated image-processing before YOLO; snippet only); UW-D-FINE (Springer JRTIP, channel attention for backscatter; snippet only). Snippet-only items are leads, not evidence.

---

<a id="verdict"></a>
## 4. Verdict

**NO VERIFIED MATCH. Closest: PARTIAL (UADet). Two UNRESOLVED leads (#14, #15).**

- No **verified** work satisfies E1 + E2 + E3. The three properties exist **separately** in published work:
  - E1 + E2 on generic channels: **UADet**. Same idea of image statistics → bounded FiLM, and nearly the same statistics.
  - E2 + E3(i) driven by a spatial non-degradation cue: **DeCoDet** (depth-conditioned dynamic kernels).
  - E3(i) + E3(ii) unconditioned, in a nano YOLO on RUOD: **MIP-YOLO11** (DW multi-scale + fixed Sobel).
  - Spatial kernel selection: **LSKNet**.
- **Honest assessment `[INTERPRETATION]`:** option C is a **recombination** of published pieces. Its only defensible technical difference is that a **spatially resolved, explicit degradation map** (not a global vector, not depth, not generic features) **selects the local receptive field and gates a fixed edge prior**, at nano cost with ONNX-only operators. Under agent spec §9.3 this rates **INCREMENTAL**, not DISTINCT. The claim is defensible **only if** the conditioned-vs-unconditioned ablations (V1 vs V1-u, V2 vs V2-u) show an effect. Those ablations are therefore **mandatory**, not optional ([EXP-003](research_methodology.md#exp-003), [EXP-005](research_methodology.md#exp-005)).

**DEC-003 rule applied literally:** the stated criteria (§2) require a MATCH to trigger option A, and none was found among verified works. → **Option C is ADOPTED**, with three binding conditions:
1. **Framing:** AquaVision-X must describe the conditioning idea as *building on* UADet (global degradation statistics → FiLM) and DeCoDet (cue-conditioned spatial kernels). The words "first" and "novel degradation conditioning" are forbidden. The claim is limited to "spatially resolved degradation-map conditioning of receptive-field selection and of a fixed edge prior, evaluated with matched unconditioned ablations".
2. **Unresolved leads:** #14 and #15 must be read in full (institutional access or the authors' PDF) **before the V1 targets are frozen**. If either is a MATCH under §2, Research will notify Tracking, and the DEC-003 rule then switches V1–V2 to option A.
3. **User override available:** the user may judge UADet close enough to count as a match. In that case option A applies. This is flagged as a user decision in [MSG-009](../comms/inbox/tracking.md#msg-009).

**Category-aware loss (V3)** is outside option C. Its verdict is unchanged: SUBSTANTIAL OVERLAP with MCAWIoU. V3 is therefore labelled a **controlled replication of the category-aware weighting concept** ([REC-005](architecture_research.md#rec-005)).

---

<a id="search-log"></a>
## 5. Search log (2026-12-16)

| # | Engine | Query (abridged) | Relevant hits | Outcome |
|---|---|---|---|---|
| S9 | WebSearch (extended) | degradation-aware underwater object detection degradation estimation conditioning feature modulation | 5 | UADet, UW-D-FINE, DCGNet (salient detection, out of scope), #14 |
| S10 | WebSearch | underwater object detection transmission map guided feature attention detector | 3 | HDP, UnitModule (enhancement), BG-YOLO (enhancement-guided) |
| S11 | WebSearch | degradation embedding FiLM modulation object detection adverse weather haze | 4 | IA-YOLO, GDIP, D-YOLO, weather-aware DETR report |
| S12 | WebSearch | "degradation adaptive transformer" real-time underwater Multimedia Systems 2026 | 0 direct | #14 not found outside Springer |
| S13 | WebSearch (extended) | degradation-aware dynamic kernel selection, turbidity estimate, YOLO | 2 | AquaYOLO26; future-work mention in an O-YOLOv8s-DC paper (lead) |
| S14 | WebSearch (extended) | degradation-guided edge enhancement, blur estimate, Sobel prior, YOLO | 3 | MIP-YOLO11, EDFF-YOLO (DSP, ScienceDirect 403, snippet: "degradation-aware regularizer" + Sobel block; **unverified lead**), SCS-Mamba (lead) |
| S15 | WebSearch | haze density estimation conditions detector features dynamic convolution | 3 | ADAM-Dehaze, DeCoDet/HazyDet, UDnD (ACCV 2020, density-aware detector branch selection; snippet) |
| S16 | WebSearch (extended) | arXiv degradation-aware detection, degradation representation, conditioning backbone | 3 | UniDet-D, degradation-manifold self-awareness, a preprints.org "Lightweight Degradation-Aware …" PDF (binary, **unreadable**: no pdftoppm) |
| S17 | WebSearch (extended) | underwater detection colour cast / turbidity estimation guided attention YOLO RUOD 2026 | 0 direct | none matched |
| S18 | WebSearch (extended) | degradation-aware dynamic convolution / FiLM underwater YOLO 2025–2026 | 1 | DyAqua-YOLO; Dynamic YOLO (DCNv3, excluded by DEC-004 anyway) |
| S19 | WebSearch (extended) | scattering-/visibility-/turbidity-aware module, conditioned fusion, 2026 | 1 | #15 (snippet only) |
| S20 | WebSearch (github.com) | underwater degradation estimator conditional modulation YOLO edge prior | 2 | AquaYOLO26 repo; HDP repo (UDCP-based labels); WEC-UOD (edge-guided YOLOv11, lead) |
| S21 | WebSearch | exact titles of #14 and #15 | 0 | both unverified |
| S22 | WebSearch | low-light detection illumination estimate conditions features, edge prior | 1 | YOLA (lead) |
| S23 | arXiv abs/HTML | 2409.19833, 2506.12324, 2602.18394, 2308.12738, 2112.08088, 2303.09030 | 6 | metadata and mechanisms as in §3 |
| S24 | Publisher HTML | MDPI jmse14161532, sym18091442, jmse14060572; Frontiers fmars.2025.1678417 | 4 | full-text mechanisms as in §3 |

**Limitations:** this used general web search plus arXiv and publisher HTML. Google Scholar, Semantic Scholar, IEEE Xplore and forward citations of UADet, DeCoDet and LSKNet were **not** queried. Springer, ScienceDirect and Nature pages were blocked (redirect/403). Underwater detection is publishing fast (UADet and AquaYOLO26 both appeared in Aug 2026), so this search **must be re-run** before any submission milestone (agent spec §15.1, about 4 weeks).

<a id="could-not-verify"></a>
## 6. Could not verify
1. #14 (Multimedia Systems, s00530-026-02778-w) and #15 (TriMARF-Net): content unread, and existence unverified for #15.
2. EDFF-YOLO (ScienceDirect S1051200425004786): its "degradation-aware regularizer" may embed degradation physics into features. Unread (403). It could be PARTIAL or more.
3. UADet Eq. 15's exact form (the printed "1 + γ ⊙ F + β" is ambiguous). UADet's MLP sizes and ablation increments were not extracted.
4. DeCoDet: which pyramid levels use the depth-conditioned kernel.
5. HDP's inference-time integration.
6. The preprints.org "A Lightweight Degradation-Aware …" PDF: title truncated and content unreadable.

## Links
- **Depends on:** [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004), [architecture_comparison.md](architecture_comparison.md), [literature_review.md](literature_review.md), [references.bib](references.bib)
- **Used by:** [architecture_research.md](architecture_research.md) ([REC-003](architecture_research.md#rec-003), [REC-004](architecture_research.md#rec-004), [REC-005](architecture_research.md#rec-005)), [architecture_comparison.md §5](architecture_comparison.md#option-c), [performance_targets.md](performance_targets.md), [research_questions.md](research_questions.md), [research_methodology.md](research_methodology.md), Tracking ([MSG-009](../comms/inbox/tracking.md#msg-009), [traceability.md](../tracking/traceability.md))
