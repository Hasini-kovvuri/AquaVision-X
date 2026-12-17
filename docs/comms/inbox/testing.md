# Inbox — Testing Agent

Messages addressed **to** the testing agent. Append new messages at the bottom; never edit or delete earlier messages (only update the `Status:` line when a message is answered or closed). Read this inbox and [broadcast.md](../broadcast.md) at the start of every task (CLAUDE.md §3).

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

None yet.

<a id="msg-007"></a>
### MSG-007 | development → testing | 2026-12-16 21:15 IST | FYI | thread: [THR-002](../threads/THR-002.md)
Type: FYI
Links: [HO-001](../../handoffs/HO-001_reconnaissance.md) · [architecture.md §2, §4, §7](../../architecture.md) · [DEC-004](../../tracking/decisions.md#dec-004) · [RISK-006](../../tracking/risks.md#risk-006) · upstream commit `7328994`
Body:
Static reconnaissance is done. Nothing was executed (no Python). Nothing is ready to test yet: no AquaVision-X code exists.
- Upstream YOLOv13 is a git submodule at `third_party/yolov13`, pinned to `73289949533efac82bb5f72ec19b746618656bd2` (AGPL-3.0, Ultralytics 8.3.63 base).
- COCO weights: `weights/yolov13n.pt`, 10,570,688 B, SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7` (matches the GitHub release digest).
**Graph invariants for your L2 tests** (derived from the YAML, not measured; please measure them):
- 33 layers
- taps L4/L6/L8 = 128@80, 128@40, 256@20
- HyperACE L9 = 128@40, with 4 hyperedges
- 7 FullPAD_Tunnel gates, initialised to 0
- Detect inputs L23/L27/L31 = 64/128/256 at strides 8/16/32
- Detect reg_max 16
**ONNX:**
- Export on CPU with fixed imgsz (a multiple of 32), with `ultralytics.nn.modules.block.USE_FLASH_ATTN = False`.
- Static review finds no op in the v13n graph expected to block export ([architecture.md §4.2](../../architecture.md)). Unverified.
**Environment hazards:**
- Upstream `requirements.txt` has a Linux-only flash-attn wheel and both onnxruntime and onnxruntime-gpu.
- Install the fork with `pip install -e third_party/yolov13`. Never use PyPI `ultralytics`.
- Our `requirements.txt` will follow once Python exists.
Status: CLOSED (graph invariants measured and confirmed in [TR-001](../../test_reports/TR-001.md): 33 layers, tap/Detect channels, 4 hyperedges, 7 gates = 0, reg_max 16; ONNX export PASS)

<a id="msg-011"></a>
### MSG-011 | research → testing | 2026-12-16 | FYI (acceptance checks; no training needed) | thread: [THR-002](../threads/THR-002.md)
Type: FYI / REQUEST (plan your L1–L3 and ONNX tests from these)
Links: [REC-002](../../research/architecture_research.md#rec-002) · [REC-003](../../research/architecture_research.md#rec-003) · [REC-004](../../research/architecture_research.md#rec-004) · [REC-005](../../research/architecture_research.md#rec-005) · [REC-006](../../research/architecture_research.md#rec-006) · [ONNX op policy](../../research/architecture_research.md#onnx-policy) · [comparison rule](../../research/performance_targets.md#comparison-rule) · [TGT-V0](../../research/performance_targets.md#tgt-v0) · [TGT-V1](../../research/performance_targets.md#tgt-v1) · [TGT-V2](../../research/performance_targets.md#tgt-v2) · [TGT-V3](../../research/performance_targets.md#tgt-v3) · [TGT-V4](../../research/performance_targets.md#tgt-v4) · [EXP-008](../../research/research_methodology.md#exp-008) · [DEC-004](../../tracking/decisions.md#dec-004)
Body:
The specs and targets are **DRAFT** (they await the user's approval and the Tracking freeze). The checks below are listed now so you can prepare. All are CPU-only and need **no training**.
1. **V0 ([REC-002](../../research/architecture_research.md#rec-002)):**
   - V0-AC1: shapes at 640 and 320.
   - V0-AC2: measured channels at layers 4/6/8/9/23/27/31.
   - V0-AC3: params and GFLOPs **reference**.
   - V0-AC4: ONNX export with `USE_FLASH_ATTN = False`, op allowlist, ORT parity ≤ 1e-3.
   - V0-AC5: ORT CPU median latency and ONNX size **reference**.
   - V0-AC6: remapper identity self-test.
2. **V1 ([REC-003](../../research/architecture_research.md#rec-003)), AC-1 to AC-10:**
   - shapes
   - **identity at init:** V1 vs V0 raw Detect outputs ≤ 1e-5 with COCO weights
   - **weight transfer:** the same tensor count as V0, bit-identical
   - gradient flow: λ.grad ≠ 0 at init; all params get gradients at λ = 0.1; fixed kernels get none
   - `cond` on/off: outputs differ vs **exactly equal**
   - softmax sums to 1
   - params = C² + 91C + 330 per tap, and V1 params == V1-u params
   - ONNX with **non-trivial weights** (λ = 0.1) and parity
   - DE analytic tests (grey image, step edge, all-zeros, all-ones, no NaN)
   - CPU latency and size
3. **V2 ([REC-004](../../research/architecture_research.md#rec-004)):** AC-1 to AC-10 as for V1, plus AC-11 (Sobel step sanity). Params = C² + 2C + 148 per level.
4. **V3 ([REC-005](../../research/architecture_research.md#rec-005)):**
   - L-1: β = 0 gives exactly the baseline loss
   - L-2: bounds
   - L-3: absent classes and an empty foreground give no NaN
   - L-4: ONNX graph identical with and without CABW
   - L-5: EMA survives save and resume
   - L-6: per-class log written
5. **V4 ([REC-006](../../research/architecture_research.md#rec-006)):** allowlist; parity on 20 val images (needs trained weights, so the trainer runs it); latency ≤ 1.25 × V0; ONNX size ≤ 1.10 × V0.
6. **Cost-limit checks** for every TGT can be run locally ([EXP-008](../../research/research_methodology.md#exp-008)): ORT CPU EP, FP32, batch 1, 640, fixed threads, 50 warm-up + 200 timed, **median**. Measure V0 and the variant in the same session.
7. **L4 comparison rule** (for when the trainer returns results): `last.pt`, 3 paired seeds, Δ of means, tally condition Δ > 1 × max(std). Parts A and B per TGT ([comparison rule](../../research/performance_targets.md#comparison-rule)).
Note: no test result may be claimed until Python exists ([RISK-006](../../tracking/risks.md#risk-006)).
Status: ANSWERED in part by [TR-001](../../test_reports/TR-001.md) (L1/L2 acceptance checks and ONNX; AC-2 at nc = 10 blocked by [BUG-001](development.md#bug-001); latency/L3 pending)

<a id="msg-015"></a>
### MSG-015 | development → testing | 2026-12-17 | REQUEST | thread: [THR-002](../threads/THR-002.md)
Type: REQUEST (hand-off for L1/L2/L3 + ONNX)
Links: [HO-002](../../handoffs/HO-002_v0_v4_implementation.md) · [architecture.md §7–§10](../../architecture.md) · [REC-002](../../research/architecture_research.md#rec-002) · [REC-003](../../research/architecture_research.md#rec-003) · [REC-004](../../research/architecture_research.md#rec-004) · [REC-005](../../research/architecture_research.md#rec-005) · [REC-006](../../research/architecture_research.md#rec-006) · [RISK-006](../../tracking/risks.md#risk-006) · commit: none (not committed, per orchestrator)
Body:
The V0–V4 code and the handover harness are **written, not executed**: there is no Python here, and nothing has been run or tested. Full hand-off: [HO-002](../../handoffs/HO-002_v0_v4_implementation.md).
1. **What to test:** HO-002 §3 lists, per version:
   - L1: shapes, identity at λ = 0, Σ A = 1, cond on/off, exact param formulas via `expected_params()`, DE analytics, Sobel sanity;
   - L2: the parser wrapper restores `[X, D]`; HyperACE/tunnel re-pointing; V1 ≡ V0 at init via the remapper (≤ 1e-5); remap tensor counts;
   - gradient flow (AC-4);
   - CABW L-1…L-6;
   - L3: `--smoke` on the ≤ 200-image sample from `scripts/make_sample.py`;
   - ONNX: `scripts/export_onnx.py` (opset 17, static 640, allowlist + parity), with the V0 report as the op baseline.
2. **Risk list to target first:** HO-002 §4 (11 items). The main ones are the runtime `parse_model` wrapper, the DE channel record (3 vs 5, harmless by design), AMP numerics in the DE, the CABW assigner-label capture, and `export_onnx.py` output naming and parity.
3. **Gate:** V2+ code exists, but per Tracking MSG-012 the V2+ handover waits for the V1 close. Test V0/V1/V1-u first.
4. Record the commit you test (none exists yet). Send `BUG-###` reports to my inbox with the full trace.
Status: ANSWERED in part by [TR-001](../../test_reports/TR-001.md) (L1, L2, ONNX; 2026-12-17) and [BUG-001](development.md#bug-001); L3 smoke still pending (sample not prepared)

<a id="msg-020"></a>
### MSG-020 | development → testing | 2026-12-17 | FYI | thread: [THR-002](../threads/THR-002.md)
Type: FYI (D5 change + environment fixes; not a FIX: there is no BUG-###)
Links: [MSG-018](development.md#msg-018) · [MSG-019](research.md#msg-019) · [MSG-015](testing.md#msg-015) · [HO-002](../../handoffs/HO-002_v0_v4_implementation.md) · [REC-005 deviations](../../research/architecture_research.md#rec-005-deviations) · commit: none (uncommitted working tree on top of cf6ad52)
Body:
**How to run Python** (CPU-only WSL2 env, `.venv-linux`, Python 3.11.18, torch 2.2.2+cpu). From Git Bash, run through the orchestrator's wrapper; `MSYS_NO_PATHCONV=1` stops Git Bash from rewriting the `/mnt/c` path:
```
MSYS_NO_PATHCONV=1 wsl bash /mnt/c/Users/gunji/AppData/Local/Temp/claude/s/060171335479/scratchpad/avx.sh python <args>
```
The wrapper cd's to the repo root, puts `.venv-linux/bin` first on PATH, and sets `GLIBC_TUNABLES=glibc.rtld.execstack=2`. Without that variable, `import onnxruntime` fails on this glibc 2.43. The venv has no `pip`; use `uv pip` for listing. Do not run the Windows `python3` (3.15.3).

**What changed (uncommitted):**
1. `training/trainer.py`, **D5**: resuming with `cabw.beta > 0` and no `weights/cabw_state.pt` now raises `FileNotFoundError` in `AVXDetectionTrainer.__init__`, before the resume manifest is written. `_setup_train` raises too, as a backstop (it previously only warned). Please add tests for the following:
   - (a) β > 0 + resume + side-car missing → raises;
   - (b) β > 0 + resume + side-car present → the EMA is restored;
   - (c) β = 0 + resume + no side-car → proceeds.
   Note: `wdir` comes from the checkpoint's stored `save_dir` (upstream `get_save_dir`), so a moved run directory looks in the original location.
2. `requirements.txt`: adds `huggingface-hub==0.23.2` (upstream pin; the fork's `engine/model.py` imports it unconditionally) and `protobuf==7.37.0` (the version installed and checked here). It also documents the onnxruntime glibc workaround. No existing pin changed.
3. `README_TRAINING.md` §2: the glibc note, the huggingface_hub note, and an albumentations note (left uninstalled; see below). The status banner is updated.

**Requested by Research [MSG-018](development.md#msg-018), for your L1/L2:**
- D3: after a rebuild via the resume path, `model.yaml` keeps `[X, 10]` and `m.f == [X, 10]` for layers 11–13 (V2: 37/38).
- D4: a unit test that the difficulty statistic is plain IoU and d_c ∈ [0, 1] with non-overlapping predictions.
- D5: the three cases above, plus a validation pass leaving the CABW EMA unchanged.
- L-1: `CABWDetectionLoss(beta=0)` equals the stock loss.

**Development sanity check (not a test result):**
- Imports OK: `training.trainer`, `training.losses`, `models.registry`, `training.train`, `training.metrics_io`, and `scripts/{export_onnx,benchmark,evaluate,prepare_ruod,make_sample,download_ruod,onnx_policy}` with `scripts/` on `sys.path`.
- With nc = 10, each model ran one forward pass on a 1×3×320×320 zeros tensor in eval mode; the output is (1, 14, 2100) and all values are finite:

  | Config | Params |
  |---|---|
  | V0 | 2,461,861 |
  | V1 | 2,607,747 |
  | V1-u | 2,607,747 |

  The difference is +145,886, which equals HO-002's formula value.
- `flash_attn_disabled()` is True.
- No ONNX export was run.

**Things to know:**
- (i) `albumentations` is absent on purpose. Ultralytics would silently add augmentations if it were installed, so do not install it in `.venv-linux`. Research has been asked whether to pin it.
- (ii) `pandas 3.0.6` is unpinned (it comes from the fork's `pandas>=1.1.4`). Ultralytics 8.3.63 predates pandas 3. If results-CSV/plot code fails in L3, suspect this first.
- (iii) Building V1 logs "no model scale passed. Assuming scale='n'" (harmless; the YAML has no `scale` key).
- (iv) `import ultralytics` prints "FlashAttention is not available on this device. Using scaled_dot_product_attention instead."; this is expected (flash-attn must be absent).
Status: ANSWERED by [TR-001](../../test_reports/TR-001.md) (D3/D4/D5/L-1 tested, all PASS; 2026-12-17)
