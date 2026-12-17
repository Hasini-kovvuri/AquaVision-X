# AquaVision-X Architecture Notes

Owner: development agent. Last updated: 2026-12-17 (V0–V4 code written; see §7–§10 and [HO-002](handoffs/HO-002_v0_v4_implementation.md)).
Status: **code for V0–V4 written, not executed.** **V0 graph documented from static code reading only.** Nothing here was executed: there is no Python on this PC ([RISK-006](tracking/risks.md#risk-006)). Every channel count and spatial size below is **derived from the YAML and the parser code, not executed**. Testing's L2 graph test must confirm it.

Scope: [DEC-001](tracking/decisions.md#dec-001) (RUOD only), [DEC-003](tracking/decisions.md#dec-003) (standing approvals), [DEC-004](tracking/decisions.md#dec-004) (handover package, ONNX-exportable, no flash-attn, FFT or deformable conv). Full reconnaissance: [HO-001](handoffs/HO-001_reconnaissance.md).

---

## 1. Upstream baseline

| Item | Value |
|---|---|
| Repository | https://github.com/iMoonLab/yolov13 (`fork: false`, owner iMoonLab). The arXiv abstract of 2506.17733 says: "The code and models of our YOLOv13 model are available at: https://github.com/iMoonLab/yolov13". `sources/papers/2025_YOLOv13_arXiv.pdf` contains the same URL. |
| Pinned commit | `73289949533efac82bb5f72ec19b746618656bd2` (2025-11-18, "Update README.md"); `git describe`: `yolov13-20-g7328994` |
| Last change to model code | `block.py` 2025-06-22 01:19 +08:00 (`154ea57`, docstrings only); `tasks.py` and `yolov13.yaml` 2025-06-21. The weights release assets were uploaded 2025-06-22 08:48–08:53 UTC, after the last model-code commit. |
| License | **AGPL-3.0** (`LICENSE`; the GitHub API reports `spdx_id: AGPL-3.0`) |
| Built on | Ultralytics **8.3.63** (`ultralytics/__init__.py`; README: "The code is based on Ultralytics"). The pip package name is still `ultralytics` (`pyproject.toml`). |
| Location in our repo | `third_party/yolov13/`, a **git submodule pinned to the commit above** (`.gitmodules`). It is staged but not committed. |
| Edits to upstream | **None.** AVX-PATCH list: empty (see §6). |

## 2. YOLOv13n graph (scale `n`: depth 0.50, width 0.25, max_channels 1024)

Source: `third_party/yolov13/ultralytics/cfg/models/v13/yolov13.yaml`, parsed by `parse_model()` in `ultralytics/nn/tasks.py` lines 938-1112.
Rules applied: `c2 = make_divisible(min(c2, 1024) * 0.25, 8)`; repeats `n = max(round(n * 0.5), 1)` when n > 1; HyperACE hyperedges are `int(8 * 0.5) = 4` for scale `n` (tasks.py:1080-1082).
Spatial sizes are for a 640×640 input.

| # | from | module (effective n-scale arguments) | C_out | stride | H×W | role |
|---|---|---|---|---|---|---|
| 0 | -1 | Conv(3→16, k3, s2) | 16 | 2 | 320 | P1 |
| 1 | -1 | Conv(16→32, k3, s2, p1, g2) | 32 | 4 | 160 | P2 |
| 2 | -1 | DSC3k2(32→64, n=1, dsc3k=False, e=0.25) | 64 | 4 | 160 | |
| 3 | -1 | Conv(64→64, k3, s2, p1, g4) | 64 | 8 | 80 | |
| **4** | -1 | DSC3k2(64→128, n=1, dsc3k=False, e=0.25) | **128** | 8 | **80** | **P3 tap** |
| 5 | -1 | DSConv(128→128, k3, s2) | 128 | 16 | 40 | |
| **6** | -1 | A2C2f(128→128, n=2, a2=True, area=4); hidden 64, 2 heads × 32 | **128** | 16 | **40** | **P4 tap** |
| 7 | -1 | DSConv(128→256, k3, s2) | 256 | 32 | 20 | |
| **8** | -1 | A2C2f(256→256, n=2, a2=True, area=1); hidden 128, 4 heads × 32 | **256** | 32 | **20** | **P5 tap** |
| 9 | [4,6,8] | HyperACE(c1=128, c2=128, n=1, hyperedges=4, dsc3k=True, shortcut=True, e1=0.5, e2=1, "both", channel_adjust=True) | 128 | 16 | 40 | HyperACE |
| 10 | -1 | Upsample ×2 | 128 | 8 | 80 | |
| 11 | 9 | DownsampleConv(128): AvgPool2 + Conv1×1 128→256 | 256 | 32 | 20 | |
| 12 | [6,9] | FullPAD_Tunnel | 128 | 16 | 40 | FullPAD #1 |
| 13 | [4,10] | FullPAD_Tunnel | 128 | 8 | 80 | FullPAD #2 |
| 14 | [8,11] | FullPAD_Tunnel | 256 | 32 | 20 | FullPAD #3 |
| 15 | -1 | Upsample ×2 | 256 | 16 | 40 | |
| 16 | [-1,12] | Concat | 384 | 16 | 40 | |
| 17 | -1 | DSC3k2(384→128, n=1, dsc3k=True) | 128 | 16 | 40 | |
| 18 | [-1,9] | FullPAD_Tunnel | 128 | 16 | 40 | FullPAD #4 |
| 19 | 17 | Upsample ×2 | 128 | 8 | 80 | |
| 20 | [-1,13] | Concat | 256 | 8 | 80 | |
| 21 | -1 | DSC3k2(256→64, n=1, dsc3k=True) | 64 | 8 | 80 | |
| 22 | 10 | Conv(128→64, k1) | 64 | 8 | 80 | |
| **23** | [21,22] | FullPAD_Tunnel | **64** | 8 | **80** | FullPAD #5 → **Detect P3** |
| 24 | -1 | Conv(64→64, k3, s2) | 64 | 16 | 40 | |
| 25 | [-1,18] | Concat | 192 | 16 | 40 | |
| 26 | -1 | DSC3k2(192→128, n=1, dsc3k=True) | 128 | 16 | 40 | |
| **27** | [-1,9] | FullPAD_Tunnel | **128** | 16 | **40** | FullPAD #6 → **Detect P4** |
| 28 | 26 | Conv(128→128, k3, s2) | 128 | 32 | 20 | |
| 29 | [-1,14] | Concat | 384 | 32 | 20 | |
| 30 | -1 | DSC3k2(384→256, n=1, dsc3k=True) | 256 | 32 | 20 | |
| **31** | [-1,11] | FullPAD_Tunnel | **256** | 32 | **20** | FullPAD #7 → **Detect P5** |
| 32 | [23,27,31] | Detect(nc, ch=[64,128,256]) | — | 8/16/32 | 80/40/20 | head |

Notes:
- **Detect inputs are the FullPAD outputs (23, 27, 31), not the DSC3k2 outputs (21, 26, 30).** Channels 64/128/256 at strides 8/16/32.
- Detect (`nn/modules/head.py`): reg_max 16; box branch c2 = max(16, 64//4, 64) = 64; cls branch c3 = max(64, min(nc,100)) = 64 for RUOD (nc=10). `legacy=False` (set by DSC3k2/A2C2f/HyperACE in the parser), so the cls branch uses DWConv+Conv1×1 pairs (YOLO11-style).
- FullPAD_Tunnel: `out = x[0] + gate * x[1]`, scalar gate initialised to 0.0. There are 7 tunnels.
- A2C2f at n: `residual=False` (layer-scale gamma is only appended for l/x), so there is no outer residual.

### 2.1 HyperACE internals (n scale)

- FuseModule: AvgPool2d(2) on L4 (128@80→40), L6 as is (128@40), nearest Upsample×2 on L8 (256@20→40), Concat → 512 channels, Conv1×1 512→128.
- cv1: Conv1×1 128→192, chunked into 3×64 (y0, y1, y2).
- branch1 = C3AH(64→64, hyperedges=4, heads 64//16 = 4) on **y1**; branch2 = C3AH(same config, separate weights) **also on y1**; low-order branch DSC3k(64→64, n=2, shortcut=True, k1=3, k2=7) on y2.
- cv2: Concat[y0, branch1, y2, DSC3k(y2), branch2] = 5×64 = 320 → Conv1×1 → 128.
- AdaHyperedgeGen: prototypes = base (4×64) + Linear(mean‖max context) offsets; per-head scaled dot products averaged over heads; dropout 0.1 on logits; **softmax over the vertex axis (dim=1)**, not over hyperedges. Hyperedge features: Aᵀ·X → Linear+GELU; vertex update: A·He → Linear+GELU, plus a residual.
- This is the code as written. Whether it matches the paper's equations is for Research to judge; it is not flagged as a bug.

## 3. Training, loss and entry points (as implemented)

| Item | Location | Finding |
|---|---|---|
| Python API | `ultralytics/engine/model.py` (`YOLO` in `models/yolo/model.py`) | `YOLO(cfg_or_pt).train / val / predict / export` |
| CLI | `ultralytics/cfg/__init__.py` (`yolo` entry point) | `yolo detect train ...` |
| Trainer | `models/yolo/detect/train.py` `DetectionTrainer` ← `engine/trainer.py` `BaseTrainer` | loss names box/cls/dfl; `get_model()` builds `DetectionModel(cfg, nc=data["nc"])` |
| Validator | `models/yolo/detect/val.py` `DetectionValidator` | COCO-style mAP50 / mAP50-95 via `utils/metrics.py` |
| Predictor | `models/yolo/detect/predict.py` `DetectionPredictor` | NMS in `utils/ops.py` |
| Export | `engine/exporter.py` | ONNX via `torch.onnx.export`; opset = `args.opset` or the latest supported by torch; `dynamic=True` forces CPU |
| Dataset | `data/dataset.py` `YOLODataset`; `data/build.py` | YOLO txt labels in `labels/` parallel to `images/`; data YAML with `path/train/val/test/names` |
| Loss | `utils/loss.py` `v8DetectionLoss` (chosen in `tasks.py:391-393`; `E2EDetectLoss` only if `end2end`, which v13 does not set) | **cls:** `BCEWithLogitsLoss`, summed and divided by `target_scores_sum`. **box:** `BboxLoss` with **CIoU** (`bbox_iou(..., CIoU=True)`), weighted by target scores. **DFL:** `DFLoss(reg_max=16)`. **Assigner:** `TaskAlignedAssigner(topk=10, alpha=0.5, beta=6.0)`. **Gains** (`cfg/default.yaml`): box 7.5, cls 0.5, dfl 1.5. |
| Default hyperparameters | `cfg/default.yaml` | epochs 100, batch 16, imgsz 640, optimizer auto, lr0 0.01, mosaic 1.0, close_mosaic 10, mixup 0.0, copy_paste 0.1, scale 0.5, amp True. The README's COCO recipe for N: epochs 600, batch 256, scale 0.5, mixup 0.0, copy_paste 0.1. |
| AMP check | `utils/checks.py:648` `check_amp` | On CUDA it loads `yolo11n.pt` (a network download). This is relevant for the external trainer. |

## 4. Flash-attention and ONNX export analysis

### 4.1 Flash-attention fallback (MSG-002 item b)
`block.py:1167-1178` sets the module-level global `USE_FLASH_ATTN = True` only if CUDA is available, the device capability is ≥ 8 (Ampere or newer), **and** `flash_attn` imports. Otherwise it logs a warning and keeps `False`.
`AAttn.forward` (`block.py:1237`) takes the flash path only when `x.is_cuda and USE_FLASH_ATTN`. The fallback (`block.py:1247-1258`) is plain `matmul` plus a manual max-subtracted softmax. It does **not** call SDPA, even though SDPA is imported.
- On CPU or Windows without flash-attn, the fallback runs automatically. **This is a static reading; it has not been executed.**
- The import of `scaled_dot_product_attention` requires torch ≥ 2.0. Otherwise `block.py` fails at import.
- The flash path casts q, k and v to fp16 inside `AAttn`. If the external trainer has flash-attn on an Ampere+ GPU, the trained model uses a numerically different attention path (fp16) from the exported CPU/ONNX path (same equations, different precision).
- **Bypass without editing upstream:** our shim sets `ultralytics.nn.modules.block.USE_FLASH_ATTN = False` (the global is read at call time), export runs on CPU, and `flash_attn` is left out of our requirements.

### 4.2 Ops that could affect ONNX export (YOLOv13n graph only)

| Op / construct | Where | Risk | Fallback / handling |
|---|---|---|---|
| `flash_attn_func` | `AAttn` (block.py:1242) | Blocker if traced | Not traced when `USE_FLASH_ATTN=False` or on CPU (§4.1) |
| Area reshape `reshape(B*area, N//area, C)` | `AAttn` (block.py:1231-1234, 1260-1262), area=4 at L6 | Needs H·W divisible by 4. Dynamic-shape export is fragile. | Export at fixed imgsz (a multiple of 32, e.g. 640). L6 is 40×40 there. |
| `bmm`, `Linear`, `mean`/`max` reduce, `softmax(dim=1)`, `GELU`, `view` | AdaHyperedgeGen / AdaHGConv / AdaHGComputation | Standard ONNX ops. GELU becomes Erf-based below opset 20. | None needed. Testing to confirm. |
| `nn.Dropout(0.1)` | AdaHyperedgeGen | No-op in eval | Export in eval mode (the exporter does this) |
| `AvgPool2d(2)`, `Upsample(×2, nearest)` | FuseModule, DownsampleConv, neck | Requires exact 2× scale ratios between P3/P4/P5 | imgsz a multiple of 32 |
| Scalar `nn.Parameter` gate | FullPAD_Tunnel | none | — |
| DFL, anchors | Detect | Standard Ultralytics export path | — |
| `einsum` | block.py: MaxSigmoidAttnBlock, ImagePoolingAttn, ContrastiveHead | **Not in the YOLOv13n graph** | — |
| Deformable attention, `grid_sample` | RT-DETR transformer modules only | **Not in the YOLOv13n graph** | — |
| `torch.autograd.Function`, FFT | none in `ultralytics/nn/` | — | — |

Verdict (static): **no op in the YOLOv13n graph is expected to block ONNX export once flash-attn is bypassed.** Not verified: exporting needs Python ([RISK-006](tracking/risks.md#risk-006)).

## 5. MSG-002 G0 checks (answers from code)

| Item | Answer | Evidence |
|---|---|---|
| (a) channels/sizes at 4, 6, 8, 9 and Detect inputs | L4 128@80×80 (s8); L6 128@40×40 (s16); L8 256@20×20 (s32); L9 HyperACE 128@40×40 (s16); Detect inputs 64@80, 128@40, 256@20 from layers 23/27/31. **Agrees with Research's derived values.** These are derived from the YAML and parser, not measured. | §2 |
| (b) runs without flash-attn | Yes by code path: automatic fallback when there is no CUDA, SM < 8, or `flash_attn` is missing. Not executed. | §4.1 |
| (c) hyperedges for n | **4**. The YAML argument is 8, and the parser multiplies by 0.5 for scale `n` (×1.5 for `x`). **Agrees with the paper's 4.** | tasks.py:1080-1085 |
| (d) FuseModule mismatch with `channel_adjust=True` | **No mismatch at n.** FuseModule `c_in = ch[f[1]] = ch[6] = 128`. Concat = 128 (L4 pooled) + 128 (L6) + 256 (L8 upsampled) = 512 = 4·c_in, which matches `Conv(4*c_in, c_in)`. The same holds for s (256+256+512 = 4·256). For l/x the parser appends `channel_adjust=False` (3·c_in), which is correct because max_channels caps P5 = P4. **Implicit constraints:** C(P3) = C(P4) and C(P5) = 2·C(P4). Any AquaVision-X module at taps 4/6/8 must preserve channels, or the conv fails with a shape error. | block.py:1788-1802, tasks.py:1075-1088 |
| (e) loss | v8DetectionLoss: BCE cls + **CIoU** box + DFL(reg_max 16), TAL assigner (topk 10, α 0.5, β 6.0), gains 7.5/0.5/1.5 | §3 |

## 6. AVX-PATCH register (edits to upstream code)

None. `third_party/yolov13` is unmodified at `7328994`.

## 7. How AquaVision-X modules hook in (implemented; written, not executed)

There are **no upstream edits** (§6 is still empty). All hooks are runtime registrations in our own code, triggered by `import models`:

1. **Name injection** (`models/registry.py`): `setattr(ultralytics.nn.tasks, Name, Class)` for `ImageTap`, `DegradationEstimator`, `LACFM_DC` and `DC_EdgePrior`. `parse_model` resolves names through `globals()[m]` in `tasks` (tasks.py:964). It raises on a name clash.
2. **Two-input wrapper around `parse_model`** (answers Research [MSG-010](comms/inbox/development.md#msg-010) item 3b). `tasks.parse_model` is replaced at runtime by a wrapper. `DetectionModel.__init__` looks the name up in module globals at call time (tasks.py:323), so the wrapper is used. The wrapper does three things:
   - For every `LACFM_DC` / `DC_EdgePrior` layer with `from: [X, D]`, it rewrites `from` to `X` before calling the original parser. The parser then records `c2 = ch[X]`, which is correct because both modules preserve the channels of X.
   - After parsing, it restores `layer.f = [X, D]` and adds D to the save list.
   - The stock `BaseModel._predict_once` already passes a list input when `m.f` is a list (tasks.py:151-152), so the forward pass needs no change.

   For YAMLs without these modules the wrapper is a no-op, so V0 parses exactly as upstream.
3. **Input image access without a parser patch** (MSG-010 item 3a). `ImageTap` is an identity at YAML index 0 with `from: -1`. The stock `else` branch records `c2 = ch[-1] = 3`, which is correct, and its output is the image. `DegradationEstimator` (`from: 0`, 3 → 5 ch) is **not channel-preserving**. The parser records 3 for it, which is wrong but harmless: only AVX modules read D, and they take channels from explicit YAML args and assert `D.shape[1] == 5`. No stock layer reads D. The sequential layer after ImageTap (original layer 0, `Conv(3→16)`) correctly sees c1 = 3.
4. **Pooling factor** f = D.H / X.H is computed from the actual shapes and asserted to be an exact integer (1/2/4 for P3/P4/P5, or 1/2 for the DC-EP levels). Under static-shape ONNX export it is a constant. f = 1 skips pooling.
5. **flash-attn off:** `ultralytics.nn.modules.block.USE_FLASH_ATTN = False` is set on import and re-asserted by the trainer. `YOLO_AUTOINSTALL=False` is set before Ultralytics is imported, so no runtime pip installs.
6. **BN folding:** our DW, 1×1 and embedding convs use Ultralytics `Conv` (conv + BN [+ SiLU]), so `BaseModel.fuse()` folds them at export.
7. **Fixed kernels** (Laplacian, Sobel) are **non-persistent buffers**, not parameters. Two reasons: the trainer re-enables `requires_grad` on any frozen float *parameter* (trainer.py:253-258), and buffers stay out of the state_dict (so the remapper is unaffected). Luma weights are Python constants, so the fp16 checkpoint rounding cannot alter them.
8. **λ optimizer group:** `lam` (0-dim `nn.Parameter`) goes to group g[0] (weight decay) in `BaseTrainer.build_optimizer`, because its name lacks "bias" and its owner is not a norm layer (trainer.py:790-798). This is exactly the group of FullPAD's `gate`, as REC-003 requires. Static reading only.
9. **Model input** is RGB in [0, 1]: `Format(bgr=0.0)` flips BGR → RGB (augment.py:2105), the trainer and validator divide by 255, and the predictor flips BGR → RGB (predictor.py:126). This answers MSG-010 item 4 statically.
10. **Checkpoints** pickle `models.modules.*` classes. Run everything from the repo root (the scripts add it to `sys.path`). Otherwise Ultralytics reports a misleading "YOLOv5 model" error for the missing `models` package (tasks.py:843-845).

## 8. Version graphs (n scale, 640; derived, not measured)

| File | Content | Index shift vs V0 | Detect inputs | Remap from COCO/V0 |
|---|---|---|---|---|
| `configs/baseline_yolov13n.yaml` | V0, upstream verbatim except `nc: 10` | — | 23/27/31 | `[0,32,+0]` |
| `configs/aquavision_v1_lacfm_dc.yaml` | ImageTap 0, DE 10, LACFM_DC 11/12/13 from `[5,10]` `[7,10]` `[9,10]`, cond True | backbone +1, head +5 | 28/32/36 | `[0,8,+1] [9,32,+5]` |
| `configs/aquavision_v1u_lacfm_dc_uncond.yaml` | same, cond False | same | same | same |
| `configs/aquavision_v2_dcep.yaml` | V1 + DC_EdgePrior 37 `[28,10]` (64 ch), 38 `[32,10]` (128 ch); Detect 39 `[37,38,36]` | as V1, Detect +7 | 37/38/36 | `[0,8,+1] [9,31,+5] [32,32,+7]`; from V1: `[0,36,0] [37,37,+2]` |
| `configs/aquavision_v2u_dcep_uncond.yaml` | same, DC-EP cond False (LACFM cond True) | same | same | same |
| `configs/aquavision_v2c_v0base_dcep.yaml` (+`v2cu`) | contingency base and V4 ablation "F − LACFM": V0 + ImageTap + DE 10 + DC-EP 34/35; Detect 36 | backbone +1, head +2, Detect +4 | 34/35/33 | `[0,8,+1] [9,31,+2] [32,32,+4]` |
| `configs/aquavision_v4_final.yaml` | PROVISIONAL copy of V2; pruned per close DECs | as V2 | as V2 | as V2 |

V1 re-pointing (REC-003):
- HyperACE `[4,6,8]` → `[11,12,13]`
- tunnels `[6,9]` → `[12,14]`, `[4,10]` → `[11,15]`, `[8,11]` → `[13,16]`
- **The sequential path is unchanged**: layer 6 DSConv reads the unrefined 5, and layer 8 reads the unrefined 7.

Every other downstream index is +5; each YAML line carries its V0 index in a comment.

**Weight remapper** (`models/weight_remap.py`, REC-002 item 1). Explicit maps sit in each YAML under `avx_remap`. It fails loudly when:
- a source layer is unmapped;
- a type name mismatches;
- a shape mismatches, other than an allowed nc-dependent skip (below);
- a stock target layer would get no weights, or a target tensor in a mapped layer stays unfilled (other than the skipped nc-dependent keys);
- a tensor is not bit-identical after loading.

**nc-dependent skip rule** ([DEC-005](tracking/decisions.md#dec-005), FIX-001 for [BUG-001](comms/inbox/development.md#bug-001); amends the REC-002 remap rule). Upstream `Detect` (`head.py:42`) sets the cls-branch width `c3 = max(ch[0], min(nc, 100))`: 80 for COCO, 64 for RUOD nc = 10. So `cv3.<i>.0.1.*` (Conv x→c3), `cv3.<i>.1.*` (DWConv c3, Conv c3→c3) and `cv3.<i>.2.*` (Conv2d c3→nc) change shape with nc; `cv3.<i>.0.0.*` (DWConv on ch[i]) does not. A source tensor is skipped (left at the target's fresh init) only when **all** hold: its shape differs; it is in the target's last (`Detect`) layer and matches `_NC_DEPENDENT_RE = ^cv3\.\d+\.(0\.1|1|2)\.`; and source and target `Detect.nc` differ. Every shape-matching tensor is loaded (including `cv3.<i>.0.0.*` and the scalar BN `num_batches_tracked`). With equal nc (V0→V1, V1→V2, nc = 80) no skip is allowed: every tensor must transfer.
- COCO (nc = 80) → V0 (nc = 10): **847 of 898 loaded, 51 skipped** (17 per scale × 3: 5 + 5 + 5 BN/conv tensors for `0.1`, `1.0`, `1.1`, plus `2.weight`, `2.bias`). AVX versions give the same counts (their Detect is at index 37/39/36).

The counts and the skipped keys are logged to the console, and the report (CLI `--report`, and `avx_remap_report.json` per training run) contains `source_nc`, `target_nc`, `loaded_tensors` (= `transferred_tensors`), `skipped_tensors` and `skipped_nc_dependent` (the key list).

**Expected parameter deltas** (exact formulas from the REC; C = 128/128/256 derived; not measured):
- LACFM_DC: C² + 91C + 330 → 28,362 + 28,362 + 89,162 = **145,886** for V1. V1-u is identical.
- DC_EdgePrior: C² + 2C + 148 → 4,372 (C = 64) + 16,788 (C = 128) = **21,160** for V2.

`expected_params()` static methods implement the formulas for Testing's AC-7. GFLOPs are not counted here; that is Testing's measurement.

## 9. Training-side options

- `training/trainer.py` `AVXDetectionTrainer(DetectionTrainer)`:
  - remapped COCO init in `get_model`;
  - **CABW** (REC-005) attached after `_setup_train` to the training model only, when `cabw.beta > 0`;
  - CABW state side-car `weights/cabw_state.pt` for resume;
  - per-epoch `avx_lambda_log.csv` and `cabw_log.csv`.

  The EMA/validation model keeps the stock `v8DetectionLoss`.
- `training/losses.py` `CABWDetectionLoss(v8DetectionLoss)`:
  - does **not** copy the parent `__call__`; it wraps the assigner to capture `target_labels`, and subclasses `BboxLoss` to multiply the per-anchor box/DFL weight by w_c;
  - with β = 0 or during warm-up, w ≡ 1.0, so the loss is numerically the parent's;
  - the classification loss and CIoU are untouched;
  - it adds no inference-time module, so the graph and ONNX are identical to the base architecture.
- Configs:
  - `configs/train/common.yaml` holds the shared recipe (300 epochs, batch 32, 640, SGD, lr0 0.01, close_mosaic 10, AMP, deterministic, patience 0 = no early stop).
  - The version files (`configs/train/v*.yaml`) may only set model, seeds [0, 1, 2], pretrained layout and CABW; `training/config.py` enforces this.

## 10. Deviations from the REC text (minimal; Research acknowledgement requested in MSG)

| # | REC | Spec text | Implementation | Why | Effect on math |
|---|---|---|---|---|---|
| D1 | REC-003 | DE luma as a "fixed 1×1 conv, 3→1, buffer weights" | Python-constant weighted sum of the R, G, B slices | fp16 checkpoints would round a float buffer (0.299 → 0.29907) | None (same Y) |
| D2 | REC-003 | DE placed "after the backbone" | YAML index 10 (after backbone layer 9, before the LACFM layers), `from: 0` | as specified; listed for clarity | None |
| D3 | REC-003/004 | two-input modules need "a parser patch or wrapper" | runtime wrapper around `parse_model` (§7.2), no upstream edit | MSG-010 item 3b | None |
| D4 | REC-005 | "IoU_i (prediction vs target, already computed by the loss)" | **plain IoU** of the detached decoded box vs its target, computed separately; the loss itself still uses CIoU | the loss computes CIoU, which can be < 0; d_c = 1 − m_c is meant to be a [0, 1] difficulty | Interpretation; needs Research confirmation |
| D5 | REC-005 | EMA state "saved in the checkpoint" | saved in the side-car `weights/cabw_state.pt` next to `last.pt` | Ultralytics checkpoints store only the EMA model, not the training criterion | None for resume (L-5 tests the side-car) |
| D6 | REC-004 | V2 base = V1, or V0 + DE if V1 is rejected | both provided (`aquavision_v2_dcep.yaml`, `aquavision_v2c_v0base_dcep.yaml`) | the V1-close DEC decides | None |

## 11. Data preparation: EXIF orientation handling ([DEC-006](tracking/decisions.md#dec-006))

`cv2.imread` (the Ultralytics loader) and `ultralytics.data.utils.exif_size` both apply the EXIF Orientation tag. If an image's boxes are given in the raw (un-rotated) pixel frame, the training image and its labels would then disagree. In RUOD this affects one image: `train/008431.jpg`. Its raw size is 683×1024 with Orientation = 6, and its JSON says 1024×683, but the 4 boxes lie in the raw frame (the last box spans y 712–1023).

`scripts/prepare_ruod.py` (`convert_split`) handles this as follows:
- **Orientation:** for every image it reads the EXIF orientation from the header. Missing or invalid values (RUOD has ten images with Orientation = 0) count as identity.
- **Frame decision:** for an orientation other than 1, the box frame comes from the box bounds. If all boxes fit inside the raw W×H but not the transposed size, the frame is `raw`; the reverse gives `transposed`. An image with no boxes keeps the loader default.
- **Undecidable cases fail loudly:** boxes that fit both frames while the sizes differ, boxes that fit neither, orientations 2–4 (sizes equal, so the bounds cannot decide), and a non-JPEG image needing a raw-frame fix. The run lists the affected images and writes nothing for them, unless a recorded `--exif-frame FILE=raw|transposed` rule covers them (needs a DEC).
- **Raw-frame fix:** the output is a separate file, never a hardlink, so the raw data is untouched. Its IFD0 Orientation SHORT is set to 1 **losslessly** (`jpeg_set_orientation_1`): only 2 bytes in APP1 change, and the decoded pixels are checked to be bit-identical to the source. The labels and the COCO GT width/height use the raw W×H.
- **Manifest:** every non-identity-orientation image is recorded in `prepare_manifest.json` → `exif_orientation.{corrected,kept_transposed}` with: file, raw, transposed and JSON size, orientation, the box-fit flags, the frame decided and how, the action, and the source/output SHA256. A summary line is printed.
- **Other size mismatches** still fail unless `--allow-size-mismatch` is passed (with a recorded reason).
- **Re-runs** are safe. Existing hardlinks are kept for normal images; a raw-frame image is unlinked and rewritten each time.
- **Leakage audit:** when the split is reused, the train/test near-duplicate audit now still runs (`--skip-leakage-audit` turns it off). The split files are never changed without `--recompute-split`.

## Links

- Depends on: [PROJECT_DIRECTION.md](../PROJECT_DIRECTION.md), [DEC-003](tracking/decisions.md#dec-003), [DEC-004](tracking/decisions.md#dec-004), [DEC-006](tracking/decisions.md#dec-006) (EXIF frame rule, §11), [MSG-002](comms/inbox/development.md#msg-002), [MSG-010](comms/inbox/development.md#msg-010), [MSG-012](comms/inbox/development.md#msg-012), [REC-002…REC-006](research/architecture_research.md#rec-002), upstream `third_party/yolov13` @ `7328994`
- Used by: [HO-001](handoffs/HO-001_reconnaissance.md), [HO-002](handoffs/HO-002_v0_v4_implementation.md), [README_TRAINING.md](../README_TRAINING.md), Research (deviation review), Testing L1–L3 and ONNX tests, [traceability.md](tracking/traceability.md)
