# AquaVision-X — AI Agent Project Direction & Implementation Blueprint

> **Purpose of this file:** This is the primary instruction document for any AI coding agent (Cursor, Claude Code, Codex, Windsurf, or similar) working on AquaVision-X. Read it completely before changing files. Follow the phases in order. Do not skip the baseline, invent experimental results, or implement every proposed module at once.

---

## 1. Project Identity

**Project name:** AquaVision-X  
**Full title:** An Adaptive Context and Boundary-Aware Lightweight Framework for Underwater Object Detection  
**Project level:** Academic/research implementation  
**Execution constraint (DEC-004, replaces DEC-002):** No full training on this PC. Development, unit/graph tests and CPU smoke tests run locally; full training (L4 controlled runs) and the per-version final test-set evaluation are run later by an external trainer on a GPU. Do not assume embedded AUV hardware.  
**Current deliverable (DEC-004):** a clean, tested codebase plus a training handover package (training guide, data-preparation scripts, train/evaluate/benchmark/ONNX-export scripts, V0–V4 configs with 3 seeds each, results template). L4 and the performance loop (Loop B) are deferred until the trainer returns results.  
**Edge constraint (DEC-004):** every model version must export to ONNX for a future Raspberry Pi deployment: no flash-attn, no FFT, no deformable convolution.  
**Scope update ([DEC-007](docs/tracking/decisions.md#dec-007), 2026-12-17):** Raspberry Pi deployment and the demo app are **out of scope for now**. The ONNX-export rule above is **kept** (already satisfied; keeps the option open). Items below that require Pi latency or a demo application are marked "out of scope (DEC-007)"; their text is kept for history.  
**Current goal ([DEC-008](docs/tracking/decisions.md#dec-008), 2026-12-17):** "Phase 1 complete": all code, tests and the training handover ready on GitHub (definition in CLAUDE.md §5).  
**Gate amendment ([DEC-011](docs/tracking/decisions.md#dec-011), 2026-12-17):** all Kaggle work is **paused** (no Kaggle datasets, kernels or API use); the Kaggle handover files are kept as an untested draft. The current gate is **"model build & test complete"**: L1–L3 pass for all versions and all 11 training configs (1-epoch CPU smoke), resume test, ONNX checks, TGTs frozen, then commit/push with GitHub == local (CLAUDE.md §5). Epochs/batch, Kaggle accounts and the RUOD Kaggle dataset are deferred decisions.  
**Licence ([DEC-010](docs/tracking/decisions.md#dec-010), 2026-12-17):** AquaVision-X is licensed under AGPL-3.0 (compatible with the AGPL-3.0 YOLOv13 code).  
**Dataset scope (DEC-001):** RUOD only. No secondary dataset and no cross-dataset evaluation.  
**Primary goal:** Improve underwater object-detection quality while maintaining a practical balance between accuracy, model size, computational cost, and inference speed.

AquaVision-X is a proposed architecture inspired by research directions in:

1. **FEAPN — Feature Enhancement and Alignment Pyramid Network for Underwater Object Detection.**
2. **YOLO-CAB — An Efficient Deep Learning-Based Underwater Object Detection Method for Autonomous Underwater Vehicles.**

These papers are the research foundation, not code specifications to copy blindly. AquaVision-X must be implemented as a controlled, independently evaluated design. Do not claim that a proposed module is novel or effective until the literature review and experiments support that claim.

---

## 2. Problem Statement — The Problem We Are Solving

Underwater images are difficult for object detectors because water and underwater scene conditions alter the visual information available to a camera.

Important challenges include:

- **Light absorption and colour shift:** Different wavelengths are absorbed differently, changing object colours and appearance.
- **Light scattering and haze:** Suspended particles reduce contrast and make objects blend into the background.
- **Blur and weak boundaries:** Fine details and object contours become indistinct, making localization difficult.
- **Uneven illumination:** Dark and overexposed regions can occur in the same image.
- **Complex seabed backgrounds:** Coral, rocks, plants, sand, and other textures can resemble target objects.
- **Scale variation and small objects:** Objects appear at different distances and may lose useful details during downsampling.
- **Category/sample difficulty imbalance:** Some categories or visual conditions may be less represented or intrinsically harder to detect.

### Formal problem

Given an underwater RGB image, or a frame extracted from an underwater video, the system must:

1. Identify each visible target object.
2. Predict its object category.
3. Estimate a bounding box around it.
4. Produce a confidence score for the detection.

The detector should remain useful under changes in visibility, illumination, blur, background complexity, object scale, and category difficulty.

### Research question

**How can a lightweight one-stage detector preserve and combine useful contextual, cross-scale, and boundary information in degraded underwater images, while maintaining a practical balance between detection accuracy and computational cost?**

### Scope boundary

The initial project is **object detection with bounding boxes**. Do not expand the core project into segmentation, multi-object tracking, sonar fusion, 3D reconstruction, or autonomous navigation. These may be future extensions, not first-version requirements.

---

## 3. Expected System Behaviour

### Input

- An underwater RGB image, or
- A video whose frames can be processed independently.

### Output for every detected object

- Class/category name
- Confidence score
- Bounding-box coordinates

### Required demonstration

> **Out of scope for now ([DEC-007](docs/tracking/decisions.md#dec-007)).** Kept for history; no demo app is built in the current scope.

A local application should eventually support:

1. Uploading an image and viewing detections.
2. Uploading a video and viewing frame-by-frame detections.
3. Viewing model evaluation metrics and comparing the baseline with AquaVision-X variants.

The application is a demonstration layer. The research contribution is the detector and its measured evaluation, not the UI.

---

## 4. Research Foundation and How to Use It

### 4.1 FEAPN

FEAPN motivates two directions:

- **Adaptive feature refinement:** refine features using context and attention while considering different target characteristics.
- **Feature alignment:** combine information across feature levels so that spatial details and semantic information can complement one another.

The paper's AFRM and DFAM are useful conceptual references. AquaVision-X will investigate simpler, lightweight counterparts rather than assuming the original modules can be transplanted directly.

### 4.2 YOLO-CAB

YOLO-CAB motivates:

- Multi-scale contextual feature extraction.
- Spatial/boundary-sensitive feature refinement.
- Category-aware localization optimization.

Its CALSK, SBAM, and MCAWIoU ideas inform the design direction. Do not copy the names or claim equivalence. Implement and evaluate AquaVision-X's own specified components.

### 4.3 Research integrity rules

- Do not copy paper results into AquaVision-X result tables.
- Clearly label published paper numbers as **reported by the paper**.
- Never invent mAP, FPS, parameter counts, or training outcomes.
- Do not state that AquaVision-X outperforms either paper until a fair experiment establishes it.
- Record the exact dataset split, model version, training configuration, software versions, and hardware for every experiment.
- Check the papers and their official supplementary/code resources before implementing paper-specific equations.
- Before claiming novelty, search for prior work using similar multi-scale depthwise context, gated feature fusion, and boundary attention designs.

---

## 5. Proposed Model — Fixed High-Level Design

The proposed detector has five main inference stages:

1. **YOLOv13n backbone** — extracts shallow, intermediate, and deep image features.
2. **LACFM** — Lightweight Adaptive Context and Frequency Module; improves multi-scale context representation.
3. **LBAM** — Lightweight Bidirectional Alignment Module; combines feature information across scales.
4. **Boundary-Preserving Attention** — emphasizes useful edge and contour information alongside semantic features.
5. **Original multi-scale detection head** — predicts object classes and bounding boxes.

A category-aware localization objective is a **training-time experiment**, not an extra inference module.

### 5.1 Backbone: YOLOv13n

Use YOLOv13n as the initial one-stage detector baseline, subject to verifying the selected implementation and its license.

Responsibilities:

- Accept the preprocessed RGB tensor.
- Extract feature maps at multiple resolutions.
- Provide the feature maps needed by the neck/refinement stages.
- Preserve the original detection head for the initial baseline and early ablations.

**Important:** Inspect the actual repository implementation before editing. Identify the exact backbone output layers, tensor shapes, channel counts, stride values, model configuration mechanism, loss implementation, and training/inference entry points. Do not assume layer names or tensor dimensions.

### 5.2 LACFM — Lightweight Adaptive Context and Frequency Module

**Purpose:** Help the detector represent objects at different scales and capture surrounding context without using an unnecessarily expensive block.

**Initial implementation direction:**

1. Receive a selected feature map.
2. Apply parallel depthwise convolution branches with different receptive fields (initial candidate kernels: 3×3, 5×5, and 7×7).
3. Generate adaptive weights for the branches from the input features.
4. Combine the branch outputs using the learned weights.
5. Apply a pointwise convolution/projection to mix channels.
6. Apply lightweight channel and/or spatial refinement if it provides measurable value.
7. Use a residual connection when tensor dimensions permit.

**Implementation caution:**

- Start with a spatial multi-scale version.
- Do not add an FFT/frequency-domain branch in the first implementation.
- The word “Frequency” in the proposed module name is a research direction, not permission to add a complex frequency transform immediately.
- Treat frequency-domain processing as an optional later experiment only after the spatial baseline is stable.
- **(DEC-004)** FFT / frequency-domain operations are now excluded altogether (ONNX / Raspberry Pi constraint), so the "Frequency" part of LACFM cannot be implemented with an FFT. Any frequency-like behaviour must use ONNX-exportable spatial operations; the module name is kept for continuity only.
- Measure parameter count, FLOPs, memory use, and latency. Depthwise operations are not automatically faster on every device.

### 5.3 LBAM — Lightweight Bidirectional Alignment Module

**Purpose:** Combine high-resolution spatial detail with lower-resolution semantic context across feature levels.

**Initial implementation direction:**

1. Select the relevant backbone feature maps.
2. Project channels to compatible dimensions using lightweight convolution.
3. Perform top-down fusion: upsample deeper semantic features and combine them with shallower features.
4. Perform bottom-up fusion: downsample/refine features and combine information in the reverse direction.
5. Use learned, normalized or otherwise bounded gates/weights to control feature contributions.
6. Return fused feature maps at the scales required by the original detection head.

**Implementation caution:**

- Respect feature strides and spatial dimensions.
- Use explicit shape checks and tests.
- Begin with interpolation plus lightweight convolution and gated fusion.
- Do not introduce deformable convolution or a heavy transformer unless a later experiment gives a clear reason.
- Avoid silently changing the number/order of detection scales.

### 5.4 Boundary-Preserving Attention

**Purpose:** Retain useful local edge and contour information that may be weak in blurred or low-contrast underwater images.

**Initial implementation direction:**

1. Receive an intermediate or fused feature map.
2. Use a lightweight convolutional branch to extract edge-sensitive responses.
3. Generate a spatial attention map that emphasizes likely boundary/detail regions.
4. Combine the boundary response with semantic features.
5. Pass the refined feature map to the detection head.

**Implementation caution:**

- Do not assume that image-space edge detection alone solves the problem.
- Do not add an auxiliary edge-supervision loss in the first version.
- First evaluate whether the attention branch independently improves detection.
- Add edge supervision only as a separate, documented experiment if suitable labels/targets and a stable formulation are available.

### 5.5 Category-aware localization objective

**Purpose:** Investigate whether localization training can account better for category-level differences in detection difficulty.

Implementation sequence:

1. Reproduce and understand the baseline detector's localization loss.
2. Verify the exact MCAWIoU formulation from YOLO-CAB if implementing that paper-inspired experiment.
3. Add the candidate objective behind a configuration flag.
4. Keep any category/sample weighting bounded and numerically stable.
5. Log category-level statistics and loss contributions.
6. Compare against the exact same model trained with the baseline loss.

This is a training-only component. It must not add an inference-time block.

**Do not invent the MCAWIoU equation.** If the paper's exact formula cannot be verified, document that limitation and implement a separately named experimental alternative rather than pretending it is MCAWIoU.

---

## 6. Architectural Flow

### 6.1 Main inference architecture

```text
                  UNDERWATER RGB IMAGE
                 or VIDEO FRAME (H × W × 3)
                            |
                            v
                 INPUT PREPROCESSING
          resize / letterbox / normalize / tensor
                            |
                            v
                 YOLOv13n BACKBONE
             feature extraction at multiple scales
                   /        |         \
                  /         |          \
                 v          v           v
              P3 / F1     P4 / F2     P5 / F3
             fine detail  mid-level   high-level
                 \          |           /
                  \         |          /
                   v        v         v
               LACFM: MULTI-SCALE CONTEXT REFINEMENT
             depthwise branches + adaptive branch weights
                            |
                            v
               LBAM: BIDIRECTIONAL FEATURE ALIGNMENT
             top-down + bottom-up gated feature fusion
                            |
                            v
                BOUNDARY-PRESERVING ATTENTION
              edge-sensitive response + semantic features
                            |
                            v
                ORIGINAL MULTI-SCALE YOLO HEAD
                  classification + box regression
                            |
                            v
                  POST-PROCESSING (e.g. NMS)
                            |
                            v
                     FINAL DETECTIONS
             [class, confidence, x1, y1, x2, y2]
```

The diagram is a **logical flow**, not a claim that every tensor must pass through one single serial block. In the actual implementation, LACFM and LBAM may operate on selected feature levels or as a multi-scale neck. The agent must inspect the chosen YOLOv13n graph and preserve the correct feature-scale connections.

### 6.2 Training flow

```text
RUOD TRAINING IMAGES + VERIFIED LABELS
                 |
                 v
       DATA VALIDATION / PREPROCESSING
                 |
                 v
       AQUAVISION-X MODEL FORWARD PASS
                 |
                 v
       PREDICTED CLASSES + BOXES
                 |
                 v
       MATCH PREDICTIONS WITH TARGETS
                 |
                 v
       DETECTION LOSS
       - classification loss
       - box/localization loss
       - distribution/objectness terms as defined
         by the selected YOLO implementation
                 |
                 v
       OPTIONAL CATEGORY-AWARE LOCALIZATION
       (separate experiment/configuration)
                 |
                 v
       BACKPROPAGATION + OPTIMIZER UPDATE
                 |
                 v
       VALIDATION / CHECKPOINT SELECTION
                 |
                 v
       FINAL CHECKPOINT + EXPERIMENT RECORD
```

Use the loss terms actually present in the selected YOLOv13 implementation. Do not assume every YOLO version uses the same objectness or distribution terms.

### 6.3 Deployment/application flow

```text
USER SELECTS IMAGE OR VIDEO
             |
             v
     LOAD SELECTED CHECKPOINT
             |
             v
     PREPROCESS IMAGE / VIDEO FRAME
             |
             v
     AQUAVISION-X INFERENCE
             |
             v
     POST-PROCESS DETECTIONS
             |
             v
     DRAW BOXES + LABELS + CONFIDENCE
             |
             v
     DISPLAY RESULT + TIMING
```

The training loss is not executed during inference. Report model-only inference latency separately from video decoding, preprocessing, rendering, and total application FPS.

---

## 7. Dataset Plan

### Primary dataset: RUOD

Planned role: primary training, validation, and in-domain testing dataset.

Before training:

- Obtain the dataset from its official source/repository.
- Read its license and usage conditions.
- Inspect the official split and annotation format.
- Verify category names, class IDs, coordinate conventions, image dimensions, and annotation validity.
- Count images and instances per class.
- Identify empty labels, missing files, corrupt images, and duplicate/near-duplicate images.
- Preserve the official benchmark protocol where available.

### Dataset scope (DEC-001)

RUOD is the **only** dataset in this project. No secondary dataset is used and no cross-dataset evaluation is performed. Consequently, generalization beyond RUOD cannot be claimed; all results are in-domain RUOD results.

### Dataset references

- RUOD: https://github.com/dlut-dimt/RUOD

**Split rule:** Use official splits when provided. Only create a custom split when necessary, document the method, and prevent duplicate or near-duplicate images from crossing train/validation/test partitions. Do not automatically impose a 70/15/15 split if it conflicts with the benchmark protocol.

---

## 8. Controlled Model Versions — Mandatory Experiment Sequence

Build and evaluate one version at a time. Every version must train and run before moving to the next.

**(DEC-004)** For the handover deliverable, V0–V4 are built behind configuration flags and must each pass L1–L3 tests (CPU smoke tests on at most 200 RUOD images) and ONNX export before handover. Training, validation comparison against the frozen targets (L4, Loop B) and the once-per-version test-set evaluation happen after the external trainer returns results; the fields below are then recorded from the returned logs.

**(DEC-003 rule, option C)** Version map adopted 2026-12-16 ([novelty_option_c.md](docs/research/novelty_option_c.md#verdict): no verified match, closest prior UADet PARTIAL, so the contribution is framed as **incremental**, building on UADet/DeCoDet, never "novel"). LBAM is dropped. Specs: [version map](docs/research/architecture_research.md#version-map). Targets: [TGT-V0…V4](docs/research/performance_targets.md), frozen 2026-12-16 (DEC-004). Record: [activity_log.md](docs/tracking/activity_log.md), [approvals.md](docs/tracking/approvals.md).

| Version | Model | Purpose | Spec |
|---|---|---|---|
| V0 | Original YOLOv13n (nc = 10, COCO-pretrained) | Establish a reproducible baseline | [REC-002](docs/research/architecture_research.md#rec-002) |
| V1 | V0 + degradation estimator (DE) + LACFM-DC (degradation-conditioned selective context) at P3/P4/P5; control V1-u (`cond: false`) | Test adaptive multi-scale context, and whether degradation conditioning adds anything | [REC-003](docs/research/architecture_research.md#rec-003) |
| V2 | V1 (or V0 + DE if V1 is rejected) + DC-EP (degradation-conditioned fixed-Sobel edge prior) at the Detect inputs P3/P4; control V2-u | Test boundary-sensitive refinement | [REC-004](docs/research/architecture_research.md#rec-004) |
| V3 | Best validated architecture + CABW category-adaptive box weighting (training-only; **labelled replication** of YOLO-CAB's MCAWIoU concept) | Test training-objective improvement | [REC-005](docs/research/architecture_research.md#rec-005) |
| V4 | Consolidation: final configuration, leave-one-out ablation, ONNX/CPU deployment package | Confirm each retained component contributes; deployability | [REC-006](docs/research/architecture_research.md#rec-006) |

*Superseded version table (pre-2026-12-16, kept for history; replaced under the DEC-003 rule, option C):*

| Version | Model | Purpose |
|---|---|---|
| ~~V0~~ | ~~Original YOLOv13n~~ | ~~Establish a reproducible baseline~~ |
| ~~V1~~ | ~~V0 + LACFM~~ | ~~Test adaptive multi-scale context~~ |
| ~~V2~~ | ~~V1 + LBAM~~ | ~~Test bidirectional feature alignment~~ (LBAM dropped: REDUNDANT WITH BASELINE) |
| ~~V3~~ | ~~V2 + Boundary-Preserving Attention~~ | ~~Test boundary-sensitive refinement~~ (now V2, as DC-EP) |
| ~~V4~~ | ~~Best validated architecture + category-aware localization experiment~~ | ~~Test training-objective improvement~~ (now V3, as CABW) |

For every version, record:

- Git commit/hash
- Configuration file
- Dataset split and class mapping
- Input resolution
- Epochs, batch size, optimizer, learning-rate schedule
- Random seed
- Best checkpoint selection rule
- Precision/recall/F1
- mAP@0.50 and mAP@0.50:0.95
- Parameter count and GFLOPs, where measurement is supported
- Inference latency and FPS
- GPU/CPU model, RAM, VRAM, framework and CUDA versions
- Training time and any out-of-memory or instability issues

Use the same data split and comparable training conditions for controlled comparisons. If a setting changes, record it explicitly.

---

## 9. Evaluation Requirements

### Detection quality

Report:

- Precision
- Recall
- F1-score
- mAP@0.50
- mAP@0.50:0.95
- Per-class metrics and confusion matrix where available

### Efficiency

Report:

- Number of parameters
- GFLOPs/MACs using a stated measurement tool and input size
- Model checkpoint size
- Model-only inference latency
- Model-only FPS
- End-to-end application/video FPS separately

Always state the hardware, batch size, input size, precision mode, warm-up procedure, and timing method. Do not compare FPS numbers measured on different hardware as if they were directly equivalent.

Do not claim “real-time AUV deployment” based only on a desktop/laptop GPU test. That requires testing on the intended embedded hardware.

### Ablation studies

At minimum compare:

**(DEC-003 rule, option C)** Comparisons for the adopted version map ([EXP-001…EXP-008](docs/tracking/experiments.md)):

1. V0 baseline.
2. V1 versus V0 (isolates DE + LACFM-DC), and V1 versus V1-u (isolates the degradation conditioning; mandatory).
3. V2 versus its base (isolates DC-EP), and V2 versus V2-u (isolates the degradation conditioning; mandatory).
4. V3 versus the same architecture trained with the baseline loss (`cabw_beta` 0.5 vs 0.0).
5. V4: remove one retained component at a time from the final model (leave-one-out).

*Superseded list (pre-2026-12-16, kept for history):* ~~2. V1 versus V0 (isolates LACFM). 3. V2 versus V1 (isolates LBAM). 4. V3 versus V2 (isolates boundary attention). 5. V4 versus the same architecture trained with the baseline loss.~~

Where resources allow, test removing one component from the final model to confirm whether it contributes (now required as V4, above). A larger model is not automatically a better model.

---

## 10. Development Rules for the AI Agent

### Rule 1 — Inspect before editing

At the beginning of work:

1. Inspect the current project directory and existing files.
2. Identify the framework, Python version, installed packages, and available hardware.
3. Inspect the selected YOLOv13n repository and license.
4. Identify the training, validation, inference, model-config, and loss code paths.
5. Report the findings before making structural changes.

Do not overwrite an existing project or replace working code without understanding it.

### Rule 2 — Hardware-aware setup

Ask for or inspect:

- Operating system
- Python version
- CPU
- RAM
- GPU model
- GPU VRAM
- CUDA availability and version

Use `nvidia-smi` when an NVIDIA GPU is present. If there is no compatible GPU, propose a smaller image size/batch size or a staged CPU workflow. Do not promise that full training will be practical until hardware is known.

Start with conservative settings. Batch size and image resolution must be selected from actual available memory, not guessed.

### Rule 3 — Baseline first

Before implementing LACFM, LBAM, or boundary attention:

- Set up the unmodified YOLOv13n baseline.
- Load a small batch and verify tensor/label handling.
- Run a short smoke test.
- Run validation.
- Confirm that predictions and metrics are produced.
- Save the baseline configuration and checkpoint.
- Record the baseline metrics.

If the baseline cannot train and validate, stop and fix it. Do not build proposed modules on an unverified foundation.

### Rule 4 — Implement incrementally

For each module:

1. Explain the intended insertion point and tensor shapes.
2. Implement the smallest viable version.
3. Add unit tests for input/output shapes and numerical stability.
4. Run a forward-pass test.
5. Run a short training smoke test.
6. Run a controlled experiment.
7. Compare against the preceding version.
8. Keep or reject the change based on evidence.

Do not combine several untested architectural changes in one large code edit.

### Rule 5 — Preserve reproducibility

- Put model options and hyperparameters in configuration files.
- Avoid hard-coded absolute paths.
- Fix and record random seeds where practical.
- Save logs and metrics in structured formats.
- Keep experiment names/version numbers consistent.
- Record dependency versions.
- Keep the original baseline available.
- Never silently change labels, splits, metrics, or evaluation settings.

### Rule 6 — Keep code understandable

Prefer clear modules with explicit inputs/outputs. Add comments for non-obvious tensor transformations. Use type hints where useful. Add shape assertions around feature fusion. Keep model code, dataset code, training code, evaluation code, and application code separate.

### Rule 7 — No fabricated completion

Never tell the user that training, testing, deployment, or evaluation succeeded unless the command actually ran and its output was checked. If a step fails, show the error, explain its likely cause, and propose the smallest next diagnostic step.

### Rule 8 — Ask before expensive or destructive actions

Ask the user before:

- Downloading very large datasets if storage/network impact is unclear.
- Starting long training runs.
- Deleting datasets, checkpoints, logs, or existing source files.
- Replacing the selected YOLO implementation.
- Changing the research scope or architecture.
- Installing system-level dependencies or changing GPU drivers.

---

## 11. Suggested Repository Organization

Adapt this structure to the existing repository rather than forcing a rewrite.

**(DEC-003 rule, option C)** The file names below predate the option-C version map (§8). LBAM files (`aquavision_v2_lacfm_lbam.yaml`, `lbam.py`, `test_lbam.py`) are no longer planned. Config and module names for V1–V4 (for example `aquavision_v1_lacfm_dc.yaml`, `aquavision_v1u_lacfm_dc_uncond.yaml`, `aquavision_v2u_dcep_uncond.yaml`) follow the specs in [REC-002…REC-006](docs/research/architecture_research.md#version-map); Development chooses the final names. `evaluation/cross_dataset.py` is not planned (DEC-001). The YOLOv13 code lives in the `third_party/yolov13` git submodule.

```text
AquaVision-X/
├── README.md
├── PROJECT_DIRECTION.md
├── requirements.txt
├── configs/
│   ├── dataset_ruod.yaml
│   ├── baseline_yolov13n.yaml
│   ├── aquavision_v1_lacfm.yaml
│   ├── aquavision_v2_lacfm_lbam.yaml
│   ├── aquavision_v3_full.yaml
│   └── experiments/
├── data/
│   ├── raw/                 # downloaded source data; do not commit
│   ├── processed/           # converted/validated data; do not commit
│   └── README.md            # dataset source, split and mapping notes
├── models/
│   ├── baseline/
│   ├── modules/
│   │   ├── lacfm.py
│   │   ├── lbam.py
│   │   └── boundary_attention.py
│   └── aquavision_model.py
├── datasets/
│   ├── inspect_dataset.py
│   ├── validate_annotations.py
│   └── dataset_loader.py
├── training/
│   ├── train.py
│   ├── losses.py
│   └── callbacks.py
├── evaluation/
│   ├── evaluate.py
│   ├── metrics.py
│   ├── benchmark.py
│   └── cross_dataset.py
├── inference/
│   ├── predict_image.py
│   └── predict_video.py
├── app/
│   └── streamlit_app.py        # out of scope for now (DEC-007)
├── tests/
│   ├── test_dataset.py
│   ├── test_lacfm.py
│   ├── test_lbam.py
│   ├── test_boundary_attention.py
│   └── test_model_shapes.py
├── runs/                    # logs and experiment outputs; do not commit
├── weights/                 # checkpoints; do not commit
└── docs/
    ├── architecture.md
    ├── experiments.md
    └── decisions.md
```

Add large datasets, checkpoints, caches, and generated outputs to `.gitignore`. Do not commit private data or large binary artifacts.

---

## 12. Suggested Technology Stack

Use only what the chosen YOLOv13n implementation actually requires.

- Python 3.11 (confirm repository compatibility before fixing the version)
- PyTorch
- CUDA, if a compatible NVIDIA GPU is available
- OpenCV
- NumPy
- Matplotlib
- PyYAML
- TensorBoard or another consistent experiment logger
- ONNX Runtime only if export/inference optimization is required. **(DEC-004)** ONNX export is now required for every version (future Raspberry Pi deployment); flash-attn, FFT and deformable convolution are not allowed.
- Streamlit for the local demonstration interface — **out of scope for now ([DEC-007](docs/tracking/decisions.md#dec-007))**

Potential starting references:

- YOLOv13 repository: https://github.com/iMoonLab/yolov13
- RUOD: https://github.com/dlut-dimt/RUOD

Verify current repository status, compatibility, license, and instructions before using code.

---

## 13. Local Demonstration Requirements

> **Out of scope for now ([DEC-007](docs/tracking/decisions.md#dec-007), 2026-12-17).** This section is kept for history and is not part of the current scope or the Definition of Done.

Build the application only after the model inference pipeline is stable.

### Image Detection

- Upload an image.
- Select a model checkpoint/version.
- Set a confidence threshold.
- Display the image with boxes, labels, and confidence values.
- Display inference time.

### Video Detection

- Upload a video.
- Process frames independently.
- Display or save the annotated video.
- Report model inference time separately from decoding/rendering time.
- Avoid claiming tracking; detections are frame-wise unless tracking is implemented as a separately approved extension.

### Model Evaluation

- Show the selected model version and evaluation dataset.
- Display precision, recall, F1, mAP@0.50, and mAP@0.50:0.95 when available.
- Compare V0 and the latest validated version.
- Show parameter count, FLOPs, latency, and hardware details where measured.
- Clearly distinguish missing metrics from zero values.

---

## 14. 12-Week Suggested Execution Plan

| Period | Main work | Exit condition |
|---|---|---|
| Weeks 1–2 | Read papers, inspect hardware/repository, prepare environment, inspect RUOD | Environment and dataset validated |
| Weeks 3–4 | Implement and evaluate original YOLOv13n | Reproducible V0 baseline |
| Weeks 5–6 | Implement and test LACFM | V1 experiment completed |
| Week 7 | Implement and test LBAM | V2 experiment completed |
| Week 8 | Implement and test boundary attention | V3 experiment completed |
| Week 9 | Investigate category-aware localization objective | V4 candidate evaluated |
| Week 10 | Ablations, efficiency tests | Evaluation evidence collected |
| Week 11 | ~~Local image/video demo~~ (out of scope, DEC-007) and optional export | ~~Demo works with a trained checkpoint~~ (out of scope, DEC-007); ONNX export check passes |
| Week 12 | Report, architecture diagram, presentation, viva preparation | Reproducible final submission |

This is a planning target, not a promise. Adjust it based on hardware, dataset readiness, and experiment duration.

**(DEC-004)** Training-dependent exit conditions (V0 baseline results, V1–V4 experiments, ablations, demo with a trained checkpoint) now depend on the external GPU trainer returning results; the immediate milestone is the tested codebase and handover package.

---

## 15. Definition of Done

The project is ready for academic submission only when the following are true:

- [ ] Problem statement and scope are clearly documented.
- [ ] Research papers and implementation choices are cited accurately.
- [ ] Dataset sources, licenses, splits, and class mappings are documented.
- [ ] Original YOLOv13n baseline trains and evaluates successfully.
- [ ] Each added module has a separate implementation and experiment.
- [ ] Model versions can be selected through configuration.
- [ ] Unit/smoke tests validate tensor shapes and forward passes.
- [ ] Results are reproducible from documented configurations.
- [ ] Accuracy and efficiency metrics are reported with hardware details.
- [ ] Ablation results show the effect of individual components.
- [ ] ~~Image and video demonstration works with a saved checkpoint.~~ **Out of scope for now ([DEC-007](docs/tracking/decisions.md#dec-007)); not required for Done.**
- [ ] Limitations and unsuccessful experiments are reported honestly.
- [ ] No paper result is presented as an AquaVision-X result.

---

## 16. First Task for the AI Agent — Do Not Start Coding the Full Model

When this file is first provided, the agent's first response should be a **Project Reconnaissance Report**, not a large code dump.

The agent must:

1. Inspect the current workspace/repository.
2. Identify whether a YOLOv13n implementation is already present.
3. Report OS, Python, PyTorch, CUDA, CPU, RAM, GPU, and VRAM information that can be safely inspected.
4. Identify the repository's model configuration, backbone outputs, detection head, dataset loader, training loop, loss functions, validation and inference entry points.
5. Check the available disk space and whether RUOD data is already present.
6. List blockers, unknowns, and compatibility risks.
7. Propose the smallest next action to establish the baseline.

**Stop after the reconnaissance report and wait for approval before major installations, dataset downloads, or long training runs.**

### Required report format

```text
AQUAVISION-X — PROJECT RECONNAISSANCE

1. Workspace status
2. Existing code and repository structure
3. Hardware and software environment
4. YOLOv13n implementation findings
5. Dataset status
6. Risks and blockers
7. Recommended next action
8. Questions requiring user input
```

After approval, proceed to the baseline phase. Do not implement LACFM, LBAM, boundary attention, or the category-aware loss until V0 is verified.

**(DEC-004)** Because training is deferred to an external GPU, "V0 verified" for the handover phase means V0 passes L1–L3 and ONNX export; modules may then be built behind config flags once their REC is approved and their TGT is frozen. Training-based verification follows when results return.

---

## 17. Final Direction to the Agent

Your job is to help build a **working, measurable, reproducible academic underwater object-detection system**, not merely to generate an impressive architecture diagram or a large amount of code.

Prioritize in this order:

1. Understand the existing environment and code.
2. Validate the dataset.
3. Establish a working YOLOv13n baseline.
4. Add one proposed module at a time.
5. Run controlled experiments and preserve evidence.
6. Keep the architecture lightweight and compatible with local hardware.
7. ~~Build the demonstration application.~~ (out of scope for now, [DEC-007](docs/tracking/decisions.md#dec-007))
8. Prepare accurate documentation and results.

If a design choice is uncertain, explain the options and recommend the smallest experiment that can resolve the uncertainty. Never silently change the project's research direction.
