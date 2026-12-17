<a id="ho-002"></a>
# HO-002: V0–V4 implementation and handover harness (development → testing)

Author: development agent · Date: 2026-12-17 · Recipients: testing (primary), research (deviations), tracking (record)
Code status: **written, not executed.** There is no Python on the development PC ([RISK-006](../tracking/risks.md#risk-006)). No forward pass, test, export, parameter count or timing has been run. Nothing is committed (orchestrator instruction), so the **commit hash is pending**; Testing must record the commit it tests.

Specs implemented: [REC-002](../research/architecture_research.md#rec-002) (V0 + harness), [REC-003](../research/architecture_research.md#rec-003) (V1/V1-u), [REC-004](../research/architecture_research.md#rec-004) (V2/V2-u + contingency), [REC-005](../research/architecture_research.md#rec-005) (CABW), [REC-006](../research/architecture_research.md#rec-006) (V4 config + export/bench). Gate: APR-008 / FRZ-001 per Tracking [MSG-012](../comms/inbox/development.md#msg-012). Note: MSG-012 says "V2 code only after V1 closes". The orchestrator asked for V0–V4 code now, so V2+ is written but its **training configs are marked GATED**. See §5.

## 1. Files

| Area | Files |
|---|---|
| Registry / modules | `models/__init__.py`, `models/registry.py`, `models/modules/{__init__,degradation,lacfm_dc,dc_edge_prior}.py` |
| Weight remapper | `models/weight_remap.py` (also a CLI) |
| Model YAMLs | `configs/baseline_yolov13n.yaml`, `configs/aquavision_v1_lacfm_dc.yaml`, `configs/aquavision_v1u_lacfm_dc_uncond.yaml`, `configs/aquavision_v2_dcep.yaml`, `configs/aquavision_v2u_dcep_uncond.yaml`, `configs/aquavision_v2c_v0base_dcep.yaml`, `configs/aquavision_v2cu_v0base_dcep_uncond.yaml`, `configs/aquavision_v4_final.yaml` |
| Training configs | `configs/train/common.yaml` (shared recipe) + 11 version files `configs/train/v*.yaml` (seeds 0, 1, 2 each) |
| Training | `training/{__init__,config,env_info,losses,trainer,train,metrics_io}.py` |
| Scripts | `scripts/{_bootstrap,download_ruod,prepare_ruod,make_sample,export_onnx,onnx_policy,evaluate,benchmark}.py` |
| Data config | `configs/data/ruod_checksums.json` (SHA256 null until the first verified download) |
| Handover | `README_TRAINING.md`, `requirements.txt`, `handover/results_template/{README.md,run_result.schema.json,runs_summary.csv,per_class.csv,diagnostics.csv}` |
| Docs | [architecture.md §7–§10](../architecture.md) (hooks, graphs, remap maps, deviations) |

## 2. Insertion plan and shape contracts (derived from code, not measured)

| Module | YAML idx (V1 / V2) | Input | Output | Init |
|---|---|---|---|---|
| ImageTap | 0 | B×3×H×W | B×3×H×W | — |
| DegradationEstimator | 10 | B×3×640×640 | B×5×80×80 | no params |
| LACFM_DC P3 | 11 `[5,10]` | X B×128×80×80, D (f = 1) | B×128×80×80 | λ = 0, select = 0 |
| LACFM_DC P4 | 12 `[7,10]` | X B×128×40×40, D (f = 2) | B×128×40×40 | same |
| LACFM_DC P5 | 13 `[9,10]` | X B×256×20×20, D (f = 4) | B×256×20×20 | same |
| DC_EdgePrior P3 | 37 `[28,10]` (V2) | X B×64×80×80 | B×64×80×80 | λ_e = 0 |
| DC_EdgePrior P4 | 38 `[32,10]` (V2) | X B×128×40×40 | B×128×40×40 | λ_e = 0 |

Detect inputs: V0 23/27/31; V1 28/32/36; V2 37/38/36. Channels are always 64/128/256 at strides 8/16/32.

Expected Δparams (REC formulas, derived C): V1 **+145,886**, V2 **+21,160** on top of V1. The YAML-level CABW adds 0.

## 3. What to test (proposed L1/L2/L3 + ONNX; Testing owns the final plan)

**Environment checks (all versions)**
- `import models` leaves `ultralytics.nn.modules.block.USE_FLASH_ATTN is False`.
- `ultralytics.__file__` is inside `third_party/yolov13`.
- `YOLO_AUTOINSTALL` is "False".

**V0 ([REC-002](../research/architecture_research.md#rec-002))**
- L2: parse `configs/baseline_yolov13n.yaml` with nc = 10.
- V0-AC1: Detect shapes at 640 and 320.
- V0-AC2: measured channels at layers 4/6/8/9/23/27/31 (compare with [architecture.md §2](../architecture.md)).
- V0-AC3: `model.info()` params/GFLOPs.
- V0-AC6: `python -m models.weight_remap --src weights/yolov13n.pt --cfg configs/baseline_yolov13n.yaml` transfers every tensor, except the 6 nc-dependent `cv3.*.2.{weight,bias}` keys.
- V0-AC4: `scripts/export_onnx.py ... --is-baseline`, then keep its report as the op baseline.
- V0-AC5: `scripts/benchmark.py`.

**V1 / V1-u ([REC-003](../research/architecture_research.md#rec-003) AC-1…AC-10)**
- Unit (L1):
  - output shape == input shape at the three tap shapes;
  - Y == X exactly when λ = 0;
  - Σ_k A_k = 1 ± 1e-6 (use `collect_stats=True`, read `last_selection`);
  - `cond` on/off behaviour with λ = 0.1;
  - params == `LACFM_DC.expected_params(C)`;
  - DE analytics (grey image, step edge, all-zeros/all-ones: no NaN).
- Graph (L2):
  - V1 vs V0 with COCO weights via the remapper: max abs diff ≤ 1e-5 (AC-2);
  - the remapper transfers the same tensor count as for V0 (AC-3);
  - the parser wrapper restores `m.f == [X, 10]` on layers 11–13;
  - HyperACE reads `[11,12,13]`; layers 6 and 8 read 5 and 7 (unrefined).
- Gradient (AC-4): synthetic batch through `v8DetectionLoss`; λ.grad ≠ 0; with λ = 0.1 all trainable LACFM params get gradients; the `laplacian` buffer is unchanged.
- ONNX (AC-8): `scripts/export_onnx.py --model configs/aquavision_v1_lacfm_dc.yaml --nontrivial --baseline-ops <v0 report>`; verdict PASS; parity ≤ 1e-3; also a module-level parity ≤ 1e-4 (Testing's own harness).
- AC-10: benchmark.

**V2 / V2-u / V2c ([REC-004](../research/architecture_research.md#rec-004))**: the same pattern as V1, with:
- params == `DC_EdgePrior.expected_params(C)`;
- M ∈ (0, 1) via `collect_stats` / `last_mask`;
- AC-11 Sobel: on a vertical step, G > 0 only at the step columns (call the module's conv on a feature map);
- identity at init vs the base, using the V1→V2 remap (`aquavision_v1_lacfm_dc` key).

**CABW ([REC-005](../research/architecture_research.md#rec-005) L-1…L-6)**
- L-1: `CABWDetectionLoss(beta=0)` == `v8DetectionLoss` on the same batch.
- L-2: w ∈ [1 − β, 1 + β].
- L-3: absent classes keep their EMA; no foreground gives no NaN.
- L-4: identical ONNX with and without CABW.
- L-5: `weights/cabw_state.pt` round-trip on resume.
- L-6: `cabw_log.csv` written.

**L3 smoke (≤ 200 images)**
- `python scripts/make_sample.py`, then `python training/train.py --config configs/train/v1_lacfm_dc.yaml --seed 0 --smoke --device cpu` (1 epoch, imgsz 320, batch 4).
- Check: `avx_manifest.json`, `avx_remap_report.json`, `avx_lambda_log.csv` and `avx_val_last.json` exist, and there are no NaN losses.
- Repeat with `v3_cabw.yaml` to exercise CABW (its warm-up of 3 epochs means w ≡ 1 in a 1-epoch smoke run; L-2/L-3 need unit tests).

**Data scripts**
- `prepare_ruod.py` on the real download. Check:
  - the train/val partition and the 15% ratio;
  - no near-duplicate group straddles train/val;
  - test untouched;
  - labels normalised within [0, 1];
  - loud failure on a non-COCO input.
- `make_sample.py` must never pick test images.

## 4. Known risks in the unexecuted code (please target these)

1. **Parser wrapper:**
   - It relies on `DetectionModel.__init__` resolving `parse_model` from module globals at call time, and on `parse_model`'s save-list format.
   - Any code that imported `parse_model` by name before `import models` would bypass it.
   - The verbose layer table prints `from` as X only. The real `m.f` is restored afterwards.
2. **Parser records 3 channels for DE (real 5).** This is harmless unless a stock module ever reads layer 10.
3. **Ultralytics FLOPs** (`get_flops`) profile at a 32×32 input. P5 is 1×1 there and D is pooled ×4. It should work (same as V0), but it is untested. thop does not count `F.avg_pool2d` or elementwise ops, so the measured ΔGFLOPs will be below the analytic estimate.
4. **AMP:**
   - The DE variance `E[Y²] − μ²` is computed in fp32 (the input is fp32), but the Laplacian conv autocasts to fp16.
   - The sqrt has eps 1e-6, which is subnormal in fp16 if anything gets downcast.
   - Watch for NaN in the smoke run with `amp=True` on GPU. Smoke runs on CPU use `amp: False`.
5. **CABW:**
   - It assumes `TaskAlignedAssigner` returns `target_labels` first (tal.py:118, read statically).
   - With DDP each rank would keep its own EMA, so DDP is refused.
   - The plain-IoU choice (D4) awaits Research confirmation.
6. **`train.py` resume:** Ultralytics `check_resume` replaces the args from the checkpoint. The AVX options come from the config file again, so the same `--config` must be passed (documented).
7. **`export_onnx.py`:**
   - It relies on `model.pt_path` steering the output file name.
   - Its parity reference is the unfused PyTorch model vs the fused ONNX graph; if the ≤ 1e-3 tolerance fails, check BN folding first.
   - `--nontrivial` touches only `lam` and the selection/gate convs.
8. **`metrics_io.py`:**
   - It uses Ultralytics `Metric` attributes (`all_ap`, `ap50`, `ap`, `p`, `r`, `f1`, `ap_class_index`) as read in utils/metrics.py at this commit.
   - pycocotools needs prediction `image_id`s to match the GT JSON. Both use `int(stem) if numeric else stem`.
9. **`prepare_ruod.py`:**
   - The RUOD format is unconfirmed; auto-discovery expects exactly one `*train*.json` and one `*test*.json`.
   - The dHash threshold (5 of 64 bits) is our choice; Research may want another value.
   - Hardlinks fall back to copies.
   - EXIF-rotated images would trip the size check (intentionally loud).
10. **Version pins:**
    - torch 2.2.2 / numpy 1.26.4 / onnx 1.14.0 / onnxruntime 1.15.1 / onnxslim 0.1.31 follow upstream's pins. They are not verified together on Windows.
    - torch 2.2.2 cannot drive RTX 50xx GPUs.
11. **Git Bash `python3 --version` printed "Python 3.15.3".** That interpreter is unexpected, and it was **not used**. Python 3.15 is not a supported target (torch 2.2.2 needs ≤ 3.11/3.12). The orchestrator should check what it is before RISK-006 is closed.

## 5. Gating and open questions

- V2, V3 and V4 configs carry "GATE" headers. README_TRAINING.md tells the trainer to run V0/V1/V1-u only.
- RUOD checksums: not recorded. The download is still in progress, and I did not touch `data/raw/` (orchestrator instruction). `scripts/download_ruod.py --skip-download` will record them.

## Links
- Depends on: [REC-002…REC-006](../research/architecture_research.md#rec-002), [TGT-V0…V4 (frozen)](../research/performance_targets.md), [MSG-010](../comms/inbox/development.md#msg-010), [MSG-012](../comms/inbox/development.md#msg-012), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004), [HO-001](HO-001_reconnaissance.md), [architecture.md](../architecture.md)
- Used by: Testing (L1–L3, ONNX), Research (deviation acknowledgement), Tracking (traceability, handover report), [README_TRAINING.md](../../README_TRAINING.md)
