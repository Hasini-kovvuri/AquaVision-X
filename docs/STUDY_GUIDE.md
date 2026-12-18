# AquaVision-X Study Guide

*For the project owner. Written 2026-12-18 at commit `780f849`+; line numbers refer to that state of the code. Nothing here is a new result: every number is copied from a test report (TR) or a decision (DEC), and the source is named.*

---

## 1. The project on one page

**What it is.** AquaVision-X is an underwater object detector. It finds 10 kinds of things in underwater photos: holothurian (sea cucumber), echinus (sea urchin), scallop, starfish, fish, corals, diver, cuttlefish, turtle and jellyfish. It is built on **YOLOv13n**, a small, fast, recent detector, and trained and tested on one dataset, **RUOD** (14,000 images; [DEC-001](tracking/decisions.md#dec-001)).

**The problem.** Underwater photos are degraded in ways ordinary photos are not: they are dark or hazy, tinted blue-green (red light is absorbed first), and blurry, so edges are weak. A detector trained on normal photos treats every image the same way. Our idea is to **measure how degraded each part of the image is, and let the network adapt to that measurement.**

**Our additions (the "modules").**

| Module | One-line idea | Version |
|---|---|---|
| Degradation Estimator (DE) | Measures brightness, contrast, colour cast and sharpness for every 8×8 patch of the image. No learning; pure arithmetic | V1 onward |
| LACFM-DC | At each location, picks how much small/medium/large context to look at, guided by the DE measurements | V1 |
| DC-EdgePrior (DC-EP) | Adds a fixed edge (Sobel) signal before the detection head, switched on more where the DE says edges are needed | V2 |
| CABW | During training only, gives more box-loss weight to classes whose boxes are currently fitting worst | V3 |

**V4** is the final combination (V2's model + CABW) plus two "leave-one-out" configs that each remove one module, to show what each contributes.

**Versions and fair comparisons.** V0 is plain YOLOv13n (only the class count changed to 10). Each version has a **control**: V1-u and V2-u are identical in size to V1 and V2 but have the degradation input switched off (`cond: False`). If V1 beats V1-u, the gain comes from the degradation information, not from the extra parameters. That is the project's main scientific test (TGT-V1 Part B).

**Targets were frozen before any training** ([performance_targets.md](research/performance_targets.md), frozen 2026-12-16). Example: V1 must beat V0 by **≥ +0.5 mAP points** on mAP@0.50:0.95 (validation split) and V1-u by ≥ +0.3 points, within a cost budget (≤ +8% parameters, ≤ +10% GFLOPs).

**What is done (Phase 1, on CPU).** All code is written and tested. 401 tests pass (L1 unit + L2 graph; [TR-009](test_reports/TR-009.md)). All 11 training configs run a 1-epoch smoke test, and resuming a stopped run works ([TR-003](test_reports/TR-003.md)). Every version exports to ONNX with matching outputs (TR-003, [TR-008](test_reports/TR-008.md)). The dataset is fully validated ([TR-009](test_reports/TR-009.md)), and a test-split leakage problem in RUOD itself was measured ([TR-005](test_reports/TR-005.md)).

**What is not done.** No real training has happened, so **there is no AquaVision-X accuracy result yet.** Full training, comparison with the targets, and the one-time test-split evaluation per version are run later by an external GPU trainer ([DEC-004](tracking/decisions.md#dec-004)).

**Important rules.** The test split is used once per version, at the end, never for tuning. Paper numbers are never presented as ours. Upstream YOLOv13 code is never edited: our modules plug in at run time ([models/registry.py](../models/registry.py)).

---

## 2. The modules

The DE comes first because the other two modules read its output.

### 2.1 Degradation Estimator (DE), plus ImageTap and the shared embedding

**Problem it solves.** The network has no explicit signal telling it "this region is dark / hazy / green / blurry". The DE gives it one.

**How it works (plain language).**
1. `ImageTap` is a do-nothing layer at position 0 of the model. It just makes the original image available to later layers.
2. The DE converts the image to brightness (luma, Y = 0.299 R + 0.587 G + 0.114 B).
3. For every 8×8 block of pixels it computes 5 numbers:
   - **μ**: average brightness (dark or bright?);
   - **σ**: brightness spread (low contrast = haze);
   - **c1 = R − G** and **c2 = B − G**: colour cast (underwater photos lose red);
   - **h**: average strength of a Laplacian filter (how sharp the detail is).
4. The output **D** is a 5-channel map at 1/8 of the image size. It has **no learnable parameters**.
5. Each consumer module turns D into a small learned embedding **E** (8 channels: 1×1 conv + BN + SiLU), pooled to the resolution it needs.

**Where it is implemented.**
- [models/modules/degradation.py](../models/modules/degradation.py):
  - `ImageTap`, lines 28–36;
  - `DegradationEstimator`, lines 39–77 (forward pass 63–77);
  - `DegradationEmbedding`, lines 80–104;
  - `check_two_inputs`, the shape checks shared by both two-input modules, lines 107–115.
- In the model YAML it is layer 10: `[0, 1, DegradationEstimator, []]` ([configs/aquavision_v2_dcep.yaml](../configs/aquavision_v2_dcep.yaml) line 33).

**Which tests check it.** [tests/test_degradation.py](../tests/test_degradation.py):
- no parameters, and the kernel is not saved (line 27);
- output shape (34), and image sizes that aren't a multiple of 8 are rejected (40);
- a grey image gives zero colour cast (47);
- all-black and all-white images produce no NaN (58);
- a step edge lights up the sharpness channel (70);
- luma and colour formulas (85); σ equals the true standard deviation (99);
- ImageTap is an identity (113); embedding pooling (119, 128).

### 2.2 LACFM-DC (V1)

**Problem it solves.** Objects underwater appear at different sizes and in different visibility. A fixed receptive field is a compromise. LACFM-DC lets **each location choose** how much 3×3, 5×5 or 7×7 context to use, and the choice is **steered by the degradation map**.

**How it works.** It is applied to the three backbone outputs P3, P4 and P5 (128, 128 and 256 channels).
1. It runs three depthwise convolutions (3×3, 5×5, 7×7) on the feature map X, giving U₃, U₅ and U₇.
2. It sums them, takes the per-pixel mean and max over channels, and appends the degradation embedding E.
3. A 3×3 conv and a softmax give 3 weights per pixel that add up to 1: the "selection".
4. It mixes U₃, U₅ and U₇ with those weights, then applies a 1×1 conv.
5. It adds the result back: **Y = X + λ · (result)**, where **λ starts at 0**.
   - So at the start of training the module is an exact identity, and the network behaves exactly like the COCO-pretrained baseline.
   - λ is learned, so the module "switches itself on" only if that helps.
6. With `cond: False` (the V1-u control), E is replaced by zeros. The parameter count is identical.

**Where it is implemented.**
- [models/modules/lacfm_dc.py](../models/modules/lacfm_dc.py): class at line 28, `__init__` 40–66, forward pass 68–88.
- λ is defined at line 63.
- The parameter formula C² + 91C + 330 is at lines 91–98, giving **+145,886 parameters** for V1 ([docs/architecture.md](architecture.md)).
- YAML: layers 11–13 in [configs/aquavision_v1_lacfm_dc.yaml](../configs/aquavision_v1_lacfm_dc.yaml) (`[[5, 10], 1, LACFM_DC, [128, True]]` and so on).

**Which tests check it.** [tests/test_lacfm.py](../tests/test_lacfm.py):
- shapes are preserved (line 34), including odd and small sizes (43);
- **exact identity at init** (52);
- zero-initialised selection gives weights that sum to 1 (61);
- `cond=True` depends on D and `cond=False` does not (87);
- parameter formula (100) and V1 total (107);
- gradients flow (111, 127); input validation (139); no NaN on extreme inputs (152).

Whole-model checks: [tests/test_registry_parser.py](../tests/test_registry_parser.py) line 95 (V1 wiring), and [tests/test_weight_remap.py](../tests/test_weight_remap.py) line 144 (V1 with COCO weights equals V0 at init).

### 2.3 DC-EdgePrior (V2)

**Problem it solves.** Blur and haze weaken object boundaries, and accurate boxes need boundaries. DC-EP adds an **explicit edge signal** right before the detection head, gated so it is used more where the degradation map says it helps.

**How it works.** It is applied to the P3 and P4 inputs of the Detect head (64 and 128 channels).
1. It runs a **fixed** Sobel filter (horizontal + vertical, not learned) on each channel to get edge strength G.
2. A 1×1 conv + BN turns G into P.
3. It builds a mask M between 0 and 1 from the mean and max of G plus the degradation embedding E (3×3 conv, then sigmoid).
4. It adds the result back: **Y = X + λₑ · (M · P)**, where **λₑ starts at 0**, so it too begins as an identity.
5. With `cond: False` (V2-u), E is replaced by zeros.

**Where it is implemented.**
- [models/modules/dc_edge_prior.py](../models/modules/dc_edge_prior.py): class at line 27, `__init__` 34–49, forward pass 51–68.
- The Sobel kernels are buffers at lines 39–43; they are not trained and not saved.
- The parameter formula C² + 2C + 148 is at lines 71–73, giving **+21,160 parameters** for V2 over V1.
- YAML: layers 37–38 in [configs/aquavision_v2_dcep.yaml](../configs/aquavision_v2_dcep.yaml) (lines 68–70). Detect then reads `[37, 38, 36]`.
- A contingency base, used if V1 is rejected, is [configs/aquavision_v2c_v0base_dcep.yaml](../configs/aquavision_v2c_v0base_dcep.yaml): V0 + DE + DC-EP, with no LACFM.

**Which tests check it.** [tests/test_dc_edge_prior.py](../tests/test_dc_edge_prior.py):
- shapes (line 34, 42) and **exact identity at init** (50);
- the mask stays strictly between 0 and 1 (59);
- `cond` dependence (69);
- parameter formulas (80, 86);
- the Sobel buffers are fixed and not saved (90); a Sobel step-edge sanity check (99);
- gradients (112).

Whole-model check: [tests/test_registry_parser.py](../tests/test_registry_parser.py) line 110 (V2 wiring).

### 2.4 CABW: Category-Adaptive Box Weighting (V3)

**Problem it solves.** Some classes are harder to localise than others: thin, small or camouflaged objects. A normal loss treats every class's boxes the same. CABW **increases the box-loss weight for classes whose boxes currently fit worst**, and decreases it for easy ones. It is a **training-only** change: the trained model and its ONNX file are identical in structure, and it costs nothing at inference.

**How it works.**
1. Every training batch, for each class c, it measures the average IoU (plain overlap, between 0 and 1) between predicted and true boxes. Call it u_c.
2. It keeps a slow running average per class: m_c ← 0.99·m_c + 0.01·u_c.
3. Difficulty is d_c = 1 − m_c. The weight is w_c = d_c ÷ (average difficulty), **clipped to [0.5, 1.5]** (β = 0.5).
4. Each foreground anchor's box loss (CIoU) and DFL loss are multiplied by its class's w_c. **The classification loss is untouched.**
5. **Warm-up:** w = 1 for the first 3 epochs, while the running averages settle. β = 0 gives exactly the normal YOLO loss.
6. The running averages are saved next to `last.pt` as `weights/cabw_state.pt`, so a resumed run continues correctly. Resuming without that file is refused.

**Where it is implemented.**
- [training/losses.py](../training/losses.py):
  - `CABWState`, lines 37–98: running average `update` 52–67, weights `class_weights` 70–80;
  - `_LabelCapturingAssigner`, 101–111, which captures each anchor's class;
  - `CABWBboxLoss`, 114–142, which applies the weights (line 133);
  - `CABWDetectionLoss`, 145–152.
- [training/trainer.py](../training/trainer.py):
  - `_setup_train`, lines 96–115, attaches CABW only when β > 0;
  - `save_model`, 121–125, writes the side-car file;
  - `_cb_log_epoch`, 184–204, writes `cabw_log.csv` every epoch.
- Settings: [configs/train/v3_cabw.yaml](../configs/train/v3_cabw.yaml) (`beta: 0.5`, `ema: 0.99`, `warmup_epochs: 3`). Options are parsed in [training/config.py](../training/config.py) line 29.

**Which tests check it.**
- [tests/test_cabw.py](../tests/test_cabw.py):
  - β = 0 gives exactly the stock loss and gradients (lines 37, 48);
  - warm-up gives weight 1 (61); after warm-up only the box and DFL losses change (71);
  - the captured labels are the true classes (84); difficulty uses plain, detached IoU (122);
  - weights stay within bounds (156); classes that are absent keep their state (176);
  - empty batches give no NaN (189); state save/load (202); logs (215).
- [tests/test_cabw_e2e.py](../tests/test_cabw_e2e.py), the real-training test [TR-007](test_reports/TR-007.md):
  - with warm-up 0, V3 and V4 weights move away from 1 (line 118);
  - with the default warm-up they stay at 1 (139);
  - V0–V2 write no CABW log (152).
- [tests/test_trainer_resume.py](../tests/test_trainer_resume.py) lines 81–118: resume with and without the side-car file.
- [tests/test_onnx.py](../tests/test_onnx.py) line 105: the ONNX export is byte-identical with and without CABW.

---

## 3. The journey of one image

The example is a training image, `000123.jpg`. Upstream files are under `third_party/yolov13/ultralytics/` and are **not edited**.

| Step | What happens | File |
|---|---|---|
| 0. Raw data | RUOD is downloaded as two archive parts. SHA256 values were recorded on first download | [scripts/download_ruod.py](../scripts/download_ruod.py), [configs/data/ruod_checksums.json](../configs/data/ruod_checksums.json), [data/README.md](../data/README.md) |
| 1. Annotation | The box is stored in COCO JSON (`RUOD_ANN/instances_train.json`) as pixel x, y, width, height | `data/raw/ruod/RUOD/` (git-ignored) |
| 2. Split | The image is assigned to train or val. Val is 15% of the official train set, chosen so near-duplicate images (dHash ≤ 5 bits) stay together (seed 0). The lists are fixed in `configs/splits/` | [scripts/prepare_ruod.py](../scripts/prepare_ruod.py) `dhash` line 124, `choose_val` 169; [configs/splits/](../configs/splits/) |
| 3. Conversion to YOLO format | Each box becomes one text line `class cx cy w h`, with values normalised to 0–1 and 6 decimals (line 360). EXIF rotation is handled so boxes match the pixels ([DEC-006](tracking/decisions.md#dec-006)) | [scripts/prepare_ruod.py](../scripts/prepare_ruod.py) `convert_split` 287; output `data/processed/ruod/{images,labels}/train/` and `ruod.yaml` |
| 4. Validation (done once) | The image decodes, the labels are valid, and per-class counts are taken | [evaluation/l0_dataset_checks.py](../evaluation/l0_dataset_checks.py), [TR-009](test_reports/TR-009.md) |
| 5. Run setup | `train.py` loads the shared recipe and the version file. It refuses a dirty git tree, CPU without `--smoke`, or a wrong weights checksum, then records a manifest | [training/train.py](../training/train.py) `main` 58; [training/config.py](../training/config.py) `load_run_config` 74; [configs/train/common.yaml](../configs/train/common.yaml) (640 px, 300 epochs, batch 32, SGD) |
| 6. Model build | Importing `models` registers our classes and the two-input parser. The YAML is built into a network, and COCO weights are copied onto the new layer indices (847 of 898 tensors; the 51 tensors that depend on the class count are skipped) | [models/registry.py](../models/registry.py) `register` 81; [models/weight_remap.py](../models/weight_remap.py) `load_remapped` 118; [training/trainer.py](../training/trainer.py) `get_model` 78 |
| 7. Loading and augmentation | The image and label are read, resized and letterboxed to 640, and augmented (mosaic and so on; mosaic switches off for the last 10 epochs). Colour is converted BGR → RGB | upstream `data/dataset.py`, `data/augment.py` |
| 8. Normalisation | Pixels are divided by 255, giving RGB in [0, 1] | upstream `models/yolo/detect/train.py` `preprocess_batch` line 57 |
| 9. Forward pass (V2/V3/V4 graph) | Layer 0 ImageTap → backbone layers 1–9 (P3/P4/P5) → layer 10 **DE** reads the image and makes D → layers 11–13 **LACFM-DC** refine P3/P4/P5 using D → neck layers 14–36 (HyperACE, FullPAD) → layers 37–38 **DC-EP** add edges to P3/P4 → layer 39 **Detect** gives box distributions + 10 class scores for every anchor | [configs/aquavision_v2_dcep.yaml](../configs/aquavision_v2_dcep.yaml); module files in §2; Detect in upstream `nn/modules/head.py` line 21 |
| 10. Loss | Predictions are matched to true boxes (task-aligned assigner). Loss = classification (BCE) + box (CIoU) + DFL. In V3/V4, CABW multiplies the box and DFL terms per class | upstream `utils/loss.py` `v8DetectionLoss` line 157; [training/losses.py](../training/losses.py) (CABW) |
| 11. Update and logs | The optimiser step learns the weights, including the λ gates. Each epoch writes λ values to `avx_lambda_log.csv` and CABW weights to `cabw_log.csv`, and saves `last.pt`/`best.pt` (+ `cabw_state.pt`) | [training/trainer.py](../training/trainer.py) 121–125, 184–204 |
| 12. Output at inference | Raw outputs → confidence filter → non-maximum suppression → final boxes with class and score | upstream predictor/validator |
| 13. Evaluation | mAP@0.50:0.95, mAP@0.50 and per-class AP on val. The test split runs once per version only, protected by a ledger | [training/metrics_io.py](../training/metrics_io.py) `evaluate_weights` 74; [scripts/evaluate.py](../scripts/evaluate.py) (`--confirm-test-close`, `runs/test_eval_ledger.json`) |
| 14. Deployment form | Export to ONNX (static 640), check that only allowed operators are used, and check that outputs match PyTorch | [scripts/export_onnx.py](../scripts/export_onnx.py), [scripts/onnx_policy.py](../scripts/onnx_policy.py) |

---

## 4. The bugs (BUG-001 to BUG-008)

Full reports: [development inbox](comms/inbox/development.md#bug-001). Loop history: [loops.md](tracking/loops.md).

| Bug | What went wrong | Fix | What it taught us |
|---|---|---|---|
| **BUG-001** (blocker) | Loading COCO weights failed for every 10-class model. We expected only 6 class-count-dependent tensors, but the Detect head's classification branch *width* also depends on the class count, so **51** tensors did not fit | FIX-001 (`6c364be`): skip exactly the 51 class-dependent tensors, and fail loudly on any other mismatch ([DEC-005](tracking/decisions.md#dec-005)) | Read the upstream code before assuming a layout; make loaders fail loudly. Found by L2 tests before any training |
| **BUG-002** (blocker) | The evaluation after training crashed: upstream `info(verbose=False)` returns nothing, and our code tried to unpack it | FIX-002 (`9a3a3a2`): read parameters and GFLOPs with dedicated functions | Only an end-to-end smoke run (L3) exposed this; unit and graph tests alone were not enough |
| **BUG-003** (deferred) | Kaggle notebook: the test-evaluation session crashed on a finished checkpoint | Deferred: Kaggle is paused ([DEC-011](tracking/decisions.md#dec-011)) | Untested fallback packaging stays labelled "untested" |
| **BUG-004** (deferred) | Kaggle `fetch.sh` didn't check conditionally required files, and the results template under-listed a log | Deferred, as BUG-003 | Same |
| **BUG-005** (minor) | The per-epoch logs (λ, CABW) got a duplicate final row: upstream re-fires an end-of-epoch callback during the final evaluation. On resume, epochs could repeat | FIX-005 (`e66d623`): log on a different callback, and drop rows from the resumed epoch | Callbacks can fire more often than their name suggests; test resume explicitly |
| **BUG-006** (major, process) | Exit codes reported through `wsl -- bash -c '...'` could be **wrong**: one run printed success when the real exit was failure, because quotes and `$?` were re-parsed by another shell | FIX-006 (`3f5fc22`): the [scripts/wsl.sh](../scripts/wsl.sh) wrapper (no intermediate shell), now the only allowed way to run | Never trust a PASS whose exit code can't be trusted; all earlier claims were re-checked |
| **BUG-007** (major, provenance) | Run manifests said `git dirty: true` on a clean tree, because Windows and Linux git disagreed about line endings in 311 YOLOv13 files | FIX-007 (`6ea9257`): [scripts/setup_repo.sh](../scripts/setup_repo.sh), and [training/env_info.py](../training/env_info.py) ignores line-ending-only differences | Provenance flags must be reliable, or they get ignored |
| **BUG-008** (major) | The ONNX check failed on all 11 trained checkpoints: an absolute tolerance of 0.001 pixels was compared with box outputs in pixels (differences 0.003–0.006 px from batch-norm folding) | FIX-008 (`bac7448`, `5bf1070`): compare against the BN-fused model with a relative + absolute rule (rtol 1e-3, atol 1e-5). Accepted by you ([DEC-018](tracking/decisions.md#dec-018-accepted)); a "discrimination" test proves real errors still fail | Tolerances must match the scale of the quantity; prove a looser check still catches real faults |

Each closed bug needed **one** Loop A cycle (the limit is 5). After each fix the whole L1–L3 set was re-run, not just the failed test.

---

## 5. Twenty questions a guide or reviewer might ask

1. **What is new here, honestly?**
   The combination: a parameter-free degradation map that *conditions* two modules (context selection and an edge prior), tested against same-size unconditioned controls. Each part is close to published work, so the framing is **incremental** (RISK-001 in [risks.md](tracking/risks.md); [architecture_research.md](research/architecture_research.md)).

2. **How do you show the degradation information helps, not just extra parameters?**
   With V1-u and V2-u: identical parameters with `cond: False`. TGT-V1 Part B requires V1 to beat V1-u by ≥ +0.3 pp ([performance_targets.md](research/performance_targets.md#tgt-v1)). Tests prove the controls ignore D ([tests/test_lacfm.py](../tests/test_lacfm.py) line 87).

3. **Do you have accuracy results?**
   Not yet. No training has run, and all results so far are code and data tests. Training is done by the external GPU trainer ([DEC-004](tracking/decisions.md#dec-004)).

4. **Were the targets set after seeing results?**
   No. They were frozen on 2026-12-16, before any training, and later edits changed only wording and links ([targets_vs_results.md](tracking/targets_vs_results.md#freeze-2026-12-16)).

5. **What do the modules cost?**
   Measured parameters and GFLOPs at 640 px ([TR-003](test_reports/TR-003.md)): V0 2,461,861 / 6.38; V1 2,607,747 / 6.93; V2–V4 2,628,907 / 7.04. The latency targets (L5) are not tested yet: they need trained weights and are measured later (TR-003 "Not tested here").

6. **Why start λ at 0?**
   So each new module is an exact identity at the start. The network then begins exactly as the COCO-pretrained baseline, and training decides how much to use each module. This is proven in [tests/test_weight_remap.py](../tests/test_weight_remap.py) line 144.

7. **Is the Degradation Estimator learned?**
   No. It has fixed formulas and zero parameters; only the small embedding after it is learned ([degradation.py](../models/modules/degradation.py) lines 39–77; test line 27).

8. **Does CABW slow down inference?**
   No. It only changes the training loss, and the exported ONNX is byte-identical with or without it ([tests/test_onnx.py](../tests/test_onnx.py) line 105).

9. **Why does CABW use plain IoU, not CIoU, for difficulty?**
   CIoU can be negative, and difficulty 1 − IoU should lie in [0, 1]. The box loss itself still uses CIoU ([training/losses.py](../training/losses.py) lines 15–17, 129).

10. **Is CABW the same as MCAWIoU or YOLO-CAB?**
    No. It is a separately named replication of the general idea of category-aware weighting, and it does not implement their equations ([training/losses.py](../training/losses.py) lines 3–6).

11. **Did you modify YOLOv13?**
    No. The submodule is pinned at `7328994` and never edited. Our classes are injected at run time ([models/registry.py](../models/registry.py)).

12. **How were the COCO weights reused when you inserted layers?**
    The layer indices are remapped per YAML. 847 of 898 tensors load, and the 51 class-count-dependent ones are skipped ([models/weight_remap.py](../models/weight_remap.py); [DEC-005](tracking/decisions.md#dec-005); BUG-001).

13. **How was the validation split made, and could it leak?**
    It is 15% of the official train set, grouped so near-duplicates stay together ([scripts/prepare_ruod.py](../scripts/prepare_ruod.py) line 169). TR-009 found **0** exact and **0** near-duplicate train–val pairs.

14. **Is RUOD's own test split clean?**
    No. **887 of 4,200** test images (21.1%) are near-duplicates of training images ([TR-005](test_reports/TR-005.md)). We will also report results on a frozen clean subset of 3,313 images ([evaluation/clean_test_subset/](../evaluation/clean_test_subset/); [DEC-016](tracking/decisions.md#dec-016)).

15. **How often is the test split used?**
    Once per version, at the end, by the external trainer. [scripts/evaluate.py](../scripts/evaluate.py) requires `--confirm-test-close`, and a ledger blocks repeats.

16. **How balanced is the dataset?**
    Not very: fish has 13,091 instances and jellyfish 2,645, a ratio of 4.95. Validation has only 201 jellyfish, so that class's validation AP will be noisy ([TR-009](test_reports/TR-009.md); TAB-12 in [figures_tables.md](paper/figures_tables.md)).

17. **Can it run on edge devices?**
    Every version exports to ONNX using only allowed operators (no flash-attn, FFT or deformable conv), and outputs match PyTorch ([TR-003](test_reports/TR-003.md), [TR-008](test_reports/TR-008.md); [scripts/onnx_policy.py](../scripts/onnx_policy.py)). Raspberry Pi deployment itself is out of scope for now ([DEC-007](tracking/decisions.md#dec-007)).

18. **How is reproducibility ensured?**
    - One shared recipe for all versions ([configs/train/common.yaml](../configs/train/common.yaml), enforced by [training/config.py](../training/config.py)).
    - 3 seeds per version.
    - Deterministic mode.
    - A SHA256 check of the pretrained weights.
    - A manifest per run with the git commit and a reliable "dirty" flag (BUG-007).

19. **What if V1 doesn't meet its target?**
    Loop B allows up to 3 investigated iterations per version, then you choose: accept a documented negative result, revise, or drop. If V1 is dropped, V2 can be built on V0 + DE instead ([configs/aquavision_v2c_v0base_dcep.yaml](../configs/aquavision_v2c_v0base_dcep.yaml)). The full rules are in [CLAUDE.md](../CLAUDE.md) §2.

20. **What is the dataset's licence?**
    Unconfirmed. The official repository's Apache-2.0 file covers the repository, not the images. We cite the paper, use it for research only, and never redistribute the data ([data/README.md](../data/README.md); RISK-015).

---

## Links
- Depends on: [PROJECT_DIRECTION.md](../PROJECT_DIRECTION.md), [architecture.md](architecture.md), [architecture_research.md](research/architecture_research.md), [performance_targets.md](research/performance_targets.md), [TR-003](test_reports/TR-003.md), [TR-005](test_reports/TR-005.md), [TR-007](test_reports/TR-007.md), [TR-008](test_reports/TR-008.md), [TR-009](test_reports/TR-009.md), [loops.md](tracking/loops.md), [decisions.md](tracking/decisions.md), [data/README.md](../data/README.md)
- Used by: the project owner (study and viva preparation)
