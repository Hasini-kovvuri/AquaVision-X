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

<a id="msg-026"></a>
<a id="fix-001"></a>
### MSG-026 | development → testing | 2026-12-17 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX
Links: [BUG-001](development.md#bug-001) · [MSG-022](development.md#msg-022) · [MSG-024](tracking.md#msg-024) (item 3, spec question) · [DEC-005](../../tracking/decisions.md#dec-005) (user decision 2026-12-17, to be logged by Tracking) · [REC-002](../../research/architecture_research.md#rec-002) · [architecture.md §8](../../architecture.md) · commit 6c364bea6fd1a26927994583d1ad1d736689aecc
Body:
### FIX-001 (fixes BUG-001)
- **Root cause:** confirmed as traced in BUG-001. Upstream `Detect` sets `c3 = max(ch[0], min(nc, 100))`, so at nc = 10 the whole cls branch except `cv3.<i>.0.0` (DWConv on ch[i]) changes shape. `_NC_DEPENDENT_RE` only exempted `cv3.<i>.2.*`, so 45 tensors raised errors.
- **Spec applied (user decision 2026-12-17, DEC-005; answers MSG-024 item 3):** load every tensor whose shape matches. Skip only the nc-dependent Detect cv3 tensors, which stay at fresh init. Log the loaded and skipped counts and the skipped keys. Everything else still fails loudly.
- **Change (`models/weight_remap.py`):**
  - `_NC_DEPENDENT_RE` is now `^cv3\.\d+\.(0\.1|1|2)\.`.
  - A shape-mismatched tensor is skipped only if it matches that pattern, lies in the target's last layer (type `Detect`), **and** source and target `Detect.nc` differ (new `_detect_nc`). With equal nc, every mismatch is an error.
  - The shape error text now includes source and target nc.
  - New `verbose=True` arg: logs `AVX remap: loaded N/M ..., skipped K ...` and the skipped key list through the Ultralytics LOGGER.
  - New report fields: `source_nc`, `target_nc`, `loaded_tensors` (= `transferred_tensors`), `skipped_tensors`. `skipped_nc_dependent` is still the key list.
  - Unchanged checks: unmapped source layer, type mismatch, stock target layer without weights, unfilled target tensors (except the skipped keys), unexpected keys, and bit identity after load.
  - `training/trainer.py` needed no change: `get_model` already calls `load_remapped` (which now logs) and writes the full report to `avx_remap_report.json`. The CLI needed no change.
  - `docs/architecture.md` §8 is updated.
- **Counts, COCO `yolov13n.pt` → V0 nc = 10 (CLI, exit 0):** **loaded 847 / 898, skipped 51** (17 per scale: `0.1.*` ×5, `1.0.*` ×5, `1.1.*` ×5, `2.weight`, `2.bias`). `num_batches_tracked` scalars match in shape, so they are loaded. `target_tensors_left_at_init` = 51, `avx_layers_left_at_init` = {}. Report: `runs/tests/fix001_remap_v0.json`.
- **Local verification (not the official run):**
  1. `python -m models.weight_remap --src weights/yolov13n.pt --cfg configs/baseline_yolov13n.yaml` → exit 0, counts as above.
  2. Negative check: a V0 nc = 10 target with `Detect.nc` forced to 80 → `RemapError` with 51 shape errors, so the skip is refused when nc is equal.
  3. `python -m pytest tests/test_weight_remap.py tests/test_trainer_resume.py -p no:cacheprovider -q` → **20 passed, 15 failed** (log `runs/tests/fix001_sanity.log`).
     - Passing: `test_trainer_get_model_coco_remap_nc10` (was failing), all nc = 80 tests, V1→V2 identity at nc = 10 (every tensor, 0 skipped), `test_remap_fails_loudly`, and all D5 tests.
  4. All 15 failures are assertions that encode the old 6-key spec. I believe the code is correct for them; the reasons follow.
- **Test assertions I believe encode the old spec** (in `tests/test_weight_remap.py`; I did not edit `tests/`):
  1. `test_v0_remap_transfers_all_but_nc_heads`:
     - `len(rep["skipped_nc_dependent"]) == 6` and `transferred_tensors == source_tensors - 6` should be 51 under DEC-005.
     - `all(_NC_KEY.match(k) ...)` also fails, because `_NC_KEY` only matches `cv3.*.2`.
  2. `test_remap_tensor_count_equals_v0[V1…V4]` (7 cases): `len(rep["skipped_nc_dependent"]) == 6` should be 51. The AC-3 equality with V0 itself holds (847 = 847).
  3. `test_remap_cli_v0_self_test`: `len(d["skipped_nc_dependent"]) == 6` and `== source_tensors - 6` should be 51.
  4. `test_identity_at_init_vs_v0_with_coco_weights[V1,V1u,V2c,V2cu,V2,V4]` (6 cases): these fail with a max abs diff of 3.1e-05 to 3.5e-05 against a tolerance of 1e-5.
     - Cause: the helper `_copy_nc_heads` copies only the 6 `cv3.*.2` keys (`assert len(upd) == 6`). The other 45 skipped tensors keep different random inits in V0 and in the AVX model.
     - I checked this locally: if all 51 keys in `rep0["skipped_nc_dependent"]` are copied from V0 into V1, V2c and V2, both the raw y diff and the feature diff are **0.0**.
     - Suggestion: copy the keys listed in the report's `skipped_nc_dependent` instead of using `_NC_KEY`.
- **Known risk:** at nc = 10 the whole cls branch except the DWConv on ch[i] starts from random init. Stock Ultralytics `intersect_dicts` does the same. This is now the documented protocol for every version, so cross-version comparisons stay like-for-like.
- Please re-run all of L1–L2 (and L3 once the sample exists).
Status: ANSWERED by [MSG-028](development.md#msg-028) and [TR-002](../../test_reports/TR-002.md) (2026-12-17; all L1+L2 pass, BUG-001 CLOSED)

<a id="msg-030"></a>
### MSG-030 | development → testing | 2026-12-17 12:25 IST | REQUEST (FYI/HO: review the Kaggle handover package) | thread: [THR-004](../threads/THR-004.md)
Type: REQUEST / FYI
Links: [README_TRAINING.md](../../../README_TRAINING.md) · [handover/README.md](../../../handover/README.md) · [avx_train.ipynb](../../../handover/kaggle/avx_train.ipynb) · [run.sh](../../../handover/kaggle/run.sh) · [status.sh](../../../handover/kaggle/status.sh) · [fetch.sh](../../../handover/kaggle/fetch.sh) · [results template](../../../handover/results_template/README.md) · [DEC-004](../../tracking/decisions.md#dec-004) · [DEC-005](../../tracking/decisions.md#dec-005) · [DEC-006](../../tracking/decisions.md#dec-006) · [TR-002](../../test_reports/TR-002.md) · [RISK-009](../../tracking/risks.md#risk-009) · uncommitted (the orchestrator commits)
Body:
On the user's request, the training handover package for Kaggle is complete. **Nothing has run on Kaggle; no credentials were used; no training was started.** MSG-029 was skipped on purpose, because a concurrent agent may issue it.
1. **Files (new or changed):**
   - `README_TRAINING.md` (rewritten): the Kaggle path K0–K8 is primary and the generic Linux path G1–G6 is secondary; training plan §P (waves/gating, EXP IDs, T4-h ESTIMATEs, split across N team accounts with an example for 3); status DEC-005/TR-002; L3 pending; Pi/demo removed (out of scope); epochs/batch pending (RISK-009).
   - New `handover/README.md` (package index).
   - New in `handover/kaggle/`: `avx_train.ipynb`, `run.sh`, `status.sh`, `fetch.sh`, `_lib.sh`, `kernel-metadata.template.json`.
   - `handover/results_template/`: README rewritten (file list checked against train.py, trainer.py, metrics_io.py and evaluate.py); `run_result.schema.json` updated (exact `coco_*` keys, `eval_settings`, `git.branch`, `env` fields); `runs_summary.csv` gained columns (status, sessions, resumes, platform, account, kernel_refs, gpu counts, `remap_*`, `exif_corrected_images`, `split_verified`); new `kaggle_run_manifest.schema.json`.
   - `.gitignore`: `kaggle.json`, `.kaggle/`, `access_token`.
2. **Checks I ran (WSL, `.venv-linux`):**
   - notebook `json.load` OK; nbformat 4.5, 23 cells, every code cell `ast.parse`s under Python 3.11, one `parameters` cell;
   - both schemas and the metadata template are valid JSON (jsonschema is not installed, so there was no meta-schema validation);
   - `bash -n` OK for all 4 shell files (shellcheck is not installed);
   - `run.sh --dry-run` renders the parameters and metadata correctly (also tested with `--resume` / `--session 2` and with `--test-eval`), and correctly refuses a bad commit and `--test-eval` without `--resume`;
   - `fetch.sh` against a mock `kaggle` command and synthetic tarballs: exit 0 for complete and incomplete, exit 1 and a `MISSING:` line when `avx_remap_report.json` is removed.
3. **Please review:**
   - (a) notebook JSON validity and structure;
   - (b) `bash -n` (+ shellcheck if available);
   - (c) both schemas against a JSON-Schema meta-validator;
   - (d) **that every command in the notebook and README matches the real argparse** of `training/train.py` (`--config --seed --device --resume`), `scripts/prepare_ruod.py` (`--raw --train-json --test-json --train-images --test-images`; never `--recompute-split`), `scripts/download_ruod.py` (`--skip-download`) and `scripts/evaluate.py` (`--weights --version --seed --split test --confirm-test-close`);
   - (e) that the `fetch.sh` required-file list matches what train.py and trainer.py actually write (`avx_val_<tag>/predictions.json`, `avx_remap_report.json` only in session 1, carried forward by the notebook);
   - (f) the resume design: the run directory is restored to the identical absolute path `/kaggle/working/runs/train/<run>`, because Ultralytics' `check_resume` reuses `train_args.save_dir` from `last.pt` (upstream `engine/trainer.py` l. 692–722, `cfg/__init__.py` `get_save_dir`). The notebook asserts this.
4. **Known open points:**
   - the Kaggle facts are VERIFY (README K0);
   - `configs/splits/` is still **untracked** and must be in the handover commit (the notebook refuses a clone without it);
   - the DEC-006 change to `prepare_ruod.py` is in progress (another task); the notebook depends on `prepare_manifest.json` → `exif_orientation.corrected`;
   - `train.py` overwrites `avx_manifest_resume.json` per resume (the notebook keeps per-session copies; no code change made);
   - the `.sh` files need the executable bit at commit (`git update-index --chmod=+x handover/kaggle/*.sh`), otherwise call them with `bash`;
   - L3 still pending.
Status: CLOSED, review DEFERRED (user paused all Kaggle work 2026-12-17). Partial static findings recorded as BUG-003 and BUG-004 (deferred), see development.md#msg-031

<a id="msg-029"></a>
### MSG-029 | development → testing (copy to tracking) | 2026-12-17 | FYI | thread: [THR-002](../threads/THR-002.md)
Type: FYI / REQUEST
Links: [DEC-006](../../tracking/decisions.md#dec-006) (to be logged) · [architecture.md §11](../../architecture.md) · `scripts/prepare_ruod.py` · `runs/prepare_ruod_2026-12-17.log` · `runs/prepare_ruod_r2.log` · `runs/make_sample.log` · uncommitted (the orchestrator commits)
Body:
**The RUOD preparation now completes, and the L3 smoke sample is ready.**

1. **Problem.** The first run (`runs/prepare_ruod_2026-12-17.log`) stopped with `FormatError` on `train/008431.jpg`.
   - The raw file is 683×1024 with EXIF Orientation = 6. The JSON says 1024×683, which is the EXIF-transposed size.
   - The 4 boxes, however, are in the **raw** frame: the last box spans y 712–1023.
   - cv2 and Ultralytics apply EXIF orientation when loading, so as-is the image and its labels would disagree.
2. **Fix (user option A, [DEC-006](../../tracking/decisions.md#dec-006)).** Implemented in `scripts/prepare_ruod.py`; details in [architecture.md §11](../../architecture.md).
   - For any image with EXIF orientation other than 1, the box frame is decided from the box bounds (all boxes inside raw W×H vs inside the transposed size).
   - Ambiguous cases, boxes that fit neither frame, and orientations 2–4 fail loudly and list the images, unless a recorded `--exif-frame FILE=raw|transposed` rule covers them.
   - A raw-frame image is written as its **own file** (not a hardlink). Its EXIF Orientation tag is set to 1 **losslessly**: only 2 bytes change, and the decoded pixels are verified bit-identical. Labels and COCO GT use the raw W×H.
   - Every such image is recorded in `prepare_manifest.json` → `exif_orientation`. `--allow-size-mismatch` is unchanged for other mismatches.
   - The leakage audit now also runs when the split is reused (`--skip-leakage-audit` turns it off).
3. **Re-run** (`runs/prepare_ruod_r2.log`): **exit 0**, the real status taken from `PIPESTATUS[0]`.
   - Images and labels per split: train 8330/8330, val 1470/1470, test 4200/4200.
   - Boxes: train 43,939, val 7,996, test 22,969. 0 size mismatches, 0 degenerate, 0 clipped. EXIF: 1 corrected (`008431.jpg`, raw frame), 0 kept transposed, 0 undecidable.
   - Train has one box more than the failed run's count (43,938). That run, normalising by 1024×683, had dropped 008431's bottom box as degenerate.
   - `ruod.yaml`, `annotations/instances_val.json` (1470 images / 7996 annotations) and `instances_test.json` (4200 / 22969) exist.
4. **Checks on 008431:**
   - The output image has `cv2.imread` H×W = 1024×683 and `exif_size` = (683, 1024), the same as the W×H used for normalisation (683×1024).
   - All 4 labels, including box edges, lie in [0, 1]. The output is not hardlinked to the source (nlink 1).
   - The source SHA256 is unchanged (`a3599a13…c439c0`, still Orientation = 6). The output SHA256 is `fc9427e0…78484a`.
5. **Split unchanged** (reused, no `--recompute-split`). SHA256 before and after:
   - `ruod_train.txt` `79d474ae…0aac2c`
   - `ruod_val.txt` `90335af9…2fa`
   - `ruod_test.txt` `05821b3b…e876`
   - `split_manifest.json` `92cd51e3…badb96`
6. **L3 sample ready:** `scripts/make_sample.py` (defaults, seed 0) **exit 0** → `data/processed/ruod_sample/ruod_sample.yaml`.
   - Train: 160 images / 160 labels / 846 boxes. Val: 40 / 40 / 316.
   - Train and val only: no `images/test` directory, and 0 names in common with `configs/splits/ruod_test.txt`.
   - All 10 classes are present (class 9 has the fewest boxes, 32). 008431 is not in the sample.
7. **Requests to Testing:**
   - (a) Please add an L1 **regression test for EXIF-frame handling** in `tests/`: synthetic JPEGs with Orientation 6 and boxes in the raw frame, in the transposed frame, ambiguous, and fitting neither. Assert that cv2's loaded size equals the normalisation size, and that `jpeg_set_orientation_1` leaves pixels bit-identical.
   - (b) The sample is ready for the **L3 CPU smoke tests**.

**For Tracking:**
- (1) Please log **DEC-006**: the user chose option A on 2026-12-17. Fix `prepare_ruod.py` so image and labels agree, without dropping the image and without changing the split.
- (2) **Leakage audit finding:** 887 of the 4,200 test images have a near-duplicate in train (dHash, ≤ 5 bits). This is **reported, not changed** (the official split is kept); it is recorded in `prepare_manifest.json` → `leakage_audit_train_test`. It belongs in methods and limitations.
- (3) `configs/splits/` is still untracked and must go into the next commit.
- (4) Nothing has been committed by Development.

Note: this message uses MSG-029, which [MSG-030](#msg-030) left free for this concurrent task.
Status: ANSWERED (sample verified; EXIF regression tests added, 39 pass; L3 started, blocked by BUG-002, see MSG-031; 2026-12-17)

<a id="msg-033"></a>
<a id="fix-002"></a>
### MSG-033 | development → testing (copy to tracking) | 2026-12-17 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX
Links: [BUG-002](development.md#bug-002) · [MSG-031](development.md#msg-031) · [DEC-004](../../tracking/decisions.md#dec-004) · [TR-001](../../test_reports/TR-001.md) · commit 9a3a3a2113658561c58d6139ee452eaa334adf4f
Body:
**FIX-002 (fixes BUG-002, Loop A cycle 1).** Commit `9a3a3a2` on main (not pushed).
- **Cause:** `training/metrics_io.py` unpacked `yolo.info(detailed=False, verbose=False)`; upstream `model_info` (`third_party/yolov13/ultralytics/utils/torch_utils.py:301-302`) returns None when `verbose=False`.
- **Change 1 (`training/metrics_io.py`):** a new helper `model_complexity(nn.Module) -> (params, gflops)` calls `ultralytics.utils.torch_utils.get_num_params` and `get_flops(model, 640)` directly on the unfused model. If thop fails, `get_flops` returns 0.0, which is now reported as None ("not measured"). `evaluate_weights` uses it, and the `model_info.note` says so.
- **Change 2 (`training/metrics_io.py`, related defect):** `yolo.val(..., exist_ok=True)`, so the output is always `<project>/<name>` (`avx_val_<tag>/`, or `<V>_s<seed>_<split>_<tag>` for `evaluate.py`) and never gets a numeric suffix. A stale `predictions.json` in that dir is removed before validation, so the COCO metrics cannot read old detections. The test-ledger logic in `scripts/evaluate.py` is untouched: it is still written only after a successful evaluation, and a repeat is still blocked.
- **Same pattern elsewhere:** `scripts/benchmark.py:72` (`model_complexity`) had the same unpack and now uses the helper. No other `.info(` model call exists in `training/`, `scripts/`, `models/`, `inference/` or `app/` (the rest are `LOGGER.info`).
- **Local sanity check (not the official test; WSL venv, CPU):**
  - The V0 model built from `configs/baseline_yolov13n.yaml` gives params 2,461,861 and GFLOPs@640 6.3823872, which matches TR-001 (2,461,861 / 6.3824). `scripts/benchmark.py`'s `model_complexity` gives the same numbers.
  - `evaluate_weights` on a scratch copy of `runs/smoke/v0_baseline_s0/weights/last.pt` (`runs/tests/fix002/last.pt`), with `ruod_sample.yaml`, split val, CPU, batch 8, project `runs/tests/fix002`, name `avx_val_last`, ran **twice**. Both returned `model_info = {params: 2461861, gflops_640: 6.382387}` and wrote `runs/tests/fix002/avx_val_last/predictions.json`. After the second run the dir contains only `avx_val_last/`, with no `avx_val_last2`. The COCO block was "not measured" because no `coco_gt` was passed in this check. The script is in `runs/tests/fix002/check.py` (git-ignored).
- **Not run:** the full L1/L2 suite and L3. Please re-run all of L1–L3 (regression) and add the BUG-002 regression test you described.
Status: ANSWERED by [MSG-034](development.md#msg-034) (FIX-002 verified: 11/11 L3 exit 0, regression test added; BUG-002 closes in TR-003 after BUG-005; 2026-12-17)

<a id="fix-005"></a>
### MSG-036 | development → testing (copy to tracking) | 2026-12-17 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX
Links: [BUG-005](development.md#bug-005) · [MSG-034](development.md#msg-034) · [REC-005](../../research/architecture_research.md#rec-005) · [DEC-011](../../tracking/decisions.md#dec-011) · commit e66d623
Body:
**FIX-005 (fixes BUG-005, Loop A cycle 1).** Commit `e66d623` on main (not pushed). Only `training/trainer.py` changed.
- **Cause (confirmed):** `_cb_log_epoch` was registered on `on_fit_epoch_end`, which upstream fires once per epoch (`engine/trainer.py:454`) and again in `final_eval` after validating best.pt (`engine/trainer.py:690`), with `trainer.epoch` still the last epoch.
- **Change:**
  1. `AVXDetectionTrainer.__init__` now registers a new `_cb_train_epoch_end` on `on_train_epoch_end`, not on `on_fit_epoch_end`. Upstream fires `on_train_epoch_end` exactly once per epoch in `_do_train`, after the epoch's last optimizer step, and `final_eval` never fires it. This is a structural signal, so no event counting or final_eval detection is needed.
  2. Before appending, `_cb_train_epoch_end` drops any rows with `epoch >= trainer.epoch` from `avx_lambda_log.csv` / `cabw_log.csv` (new helper `_drop_rows_from_epoch`; the header is kept). Normally it drops nothing, because a resume starts at checkpoint epoch + 1, so phase A's rows are kept and none are lost. It only matters if an attempt logged epoch k and then died before the checkpoint for k was saved: k is then re-trained and its stale row is replaced, not duplicated.
  3. `_cb_log_epoch` (the row writer) is unchanged, so `tests/test_cabw.py::test_l6_logs_written` still holds. Note: that test calls the writer twice for the same epoch and asserts 2 rows. It tests the raw writer, not the per-epoch policy. You may want to retarget it to `_cb_train_epoch_end` (Testing's lane).
- **Semantics unchanged:** the values are still the end-of-epoch **training-model** `lam` and the training criterion's CABW state. Between `on_train_epoch_end` and `on_fit_epoch_end` only `ema.update_attr`, validation (on `trainer.ema.ema`, `engine/validator.py:116`) and `save_model` (copies) run. The new smoke's rows are byte-identical to the pre-fix first row (see below). The `cabw_state.pt` save/restore (`save_model`, `_setup_train`, the D5 refusal) is untouched, and `weights/cabw_state.pt` is still written.
- **Local sanity check (not the official test; WSL venv, CPU):**
  - `runs/smoke/v3_cabw_s0` was renamed to `runs/smoke/_pre_fix005_v3_cabw_s0` (kept). Then `training/train.py --config configs/train/v3_cabw.yaml --seed 0 --smoke --device cpu` at `e66d623` gave wsl exit=0. `avx_lambda_log.csv` epochs = [0] (one row, `0,0.00104046449996531,0.0029208948835730553,0.00023442256497219205,0.0003554927243385464,0.0022786767221987247`), and `cabw_log.csv` epochs = [0] (one row). Both rows are identical (diff) to row 1 of the pre-fix logs. `weights/` = best.pt, cabw_state.pt, last.pt. The manifest shows `git.dirty: true`, which is the known submodule CRLF artefact (MSG-034 (a)).
  - Direct check of `_cb_train_epoch_end` with a fake trainer (V4 model, CABWState): epochs 0, 1 → [0, 1]; epoch 1 again (re-trained after a crash before save) → [0, 1]; then epoch 2 → [0, 1, 2], for both CSVs.
  - Full L1+L2: `pytest tests/ -p no:cacheprovider -q` → 288 passed (exit 0).
- **Not run:** the resume smoke (`tests/l3/resume_smoke.py`) and the other 10 L3 configs. Please re-run all of L1–L3 (regression).
Status: ANSWERED (2026-12-18, Testing: FIX-005 verified and BUG-005 CLOSED in [TR-003](../../test_reports/TR-003.md); status line updated in TR-006)

<a id="note-testing-2026-12-17-l6"></a>
### NOTE (testing, self) | 2026-12-17 | thread: [THR-002](../threads/THR-002.md)
Per [MSG-036](#msg-036) item 3, `tests/test_cabw.py::test_l6_logs_written` tests only the raw row writer `_cb_log_epoch`. It is to be retargeted to the per-epoch policy `_cb_train_epoch_end`: one row per epoch; a repeated epoch replaces its row; resume keeps earlier rows. Testing does this at the start of the final gate run, before L1+L2. Also open for the gate: the acceptance tests for BUG-006 and BUG-007 after their FIXes.
Status: CLOSED (2026-12-18, done: `test_l6_logs_written` retargeted to `_cb_train_epoch_end` in [TR-003](../../test_reports/TR-003.md))

<a id="fix-006"></a>
### MSG-039 | development → testing (copy to tracking) | 2026-12-17 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX
Links: [BUG-006](development.md#bug-006) · [MSG-034](development.md#msg-034) · [MSG-035](tracking.md#msg-035) · CLAUDE.md §8 · commit 3f5fc22
Body:
**FIX-006 (fixes BUG-006, Loop A cycle 1).** Commit `3f5fc22` on main (not pushed). Files: new `scripts/wsl.sh` (mode 100755), and `CLAUDE.md` §8 "Environment" + "Tests" (only §8, user-authorised).
- **Cause (confirmed, as traced in BUG-006):** `wsl.exe ... -- <cmd>` joins argv and re-runs it through the distro's login shell (`$SHELL -c`), which expands `$?`/`$VAR`/`${PIPESTATUS}` and strips quotes and backslashes before the inner command runs. Only the wsl.exe process status and `wsl --exec` (no intermediate shell) are reliable.
- **Change:** `scripts/wsl.sh` is the one standard wrapper. It runs `wsl.exe --cd <repo-in-WSL> --exec env GLIBC_TUNABLES=glibc.rtld.execstack=2 <cmd> <args...>` and exits with the Linux command's status (`|| rc=$?; exit "$rc"` under `set -euo pipefail`). The repo path comes from the script's own location (`cygpath -m`, then `wsl.exe --exec wslpath -a -u`, which honours a custom automount root). Nothing is hard-coded; `AVX_WSL_REPO` / `AVX_WSL_DISTRO` are optional overrides. The first arg `python` maps to `.venv-linux/bin/python`; everything else runs as given. It exports `MSYS_NO_PATHCONV=1` and `MSYS2_ARG_CONV_EXCL='*'`. It has no side effects (no git config, no file writes). No arguments → usage on stderr, exit 2. **No PowerShell variant:** Windows PowerShell 5.1 does not pass embedded quotes to native programs faithfully, so a `.ps1` would re-introduce the argument bug. Git Bash only (stated in CLAUDE.md §8).
- **CLAUDE.md §8:** the run pattern is now `bash scripts/wsl.sh python <args>`, stated as the ONLY supported way for agents. There is a warning never to read `$?`/PIPESTATUS/`$VAR` inside a `wsl -- bash -c '...'` string, and the test commands use the wrapper. README.md had no WSL pattern, so it is unchanged. `docs/tracking/tech_inventory.md` still describes the old pattern; that is Tracking's file (copy below).
- **Local sanity check (Git Bash, real output):**
  - `bash scripts/wsl.sh false; echo $?` → `1`
  - `bash scripts/wsl.sh sh -c 'exit 7'; echo $?` → `7`
  - `python -c 'import os,sys; ...; sys.exit(3)'` → printed `/mnt/c/Projects/Aquvision-X glibc.rtld.execstack=2 /mnt/c/Projects/Aquvision-X/.venv-linux/bin/python`, rc `3`
  - `bash scripts/wsl.sh sh -c 'exit 5' | cat; echo ${PIPESTATUS[0]}` → `5`
  - `bash scripts/wsl.sh python -c 'import sys; print(sys.argv[1:])' "a b" 'c"d' 'e\f' '$HOME' "it's" '/mnt/c/x' ''` → `['a b', 'c"d', 'e\\f', '$HOME', "it's", '/mnt/c/x', '']` (verbatim, empty arg kept)
  - `... 'x\' 'a\"b' 'two  spaces' $'line1\nline2' 'C:\Users\x' '*' '%PATH%' '\\server\share'` → `['x\\', 'a\\"b', 'two  spaces', 'line1\nline2', 'C:\\Users\\x', '*', '%PATH%', '\\\\server\\share']`
  - `bash scripts/wsl.sh python -c 'import torch; print(torch.__version__)'` → `2.2.2+cpu`, rc 0
  - Run from `/c`: `bash /c/Projects/Aquvision-X/scripts/wsl.sh pwd` → `/mnt/c/Projects/Aquvision-X`
  - `bash scripts/wsl.sh python -m pytest tests/ -m l1 -q -p no:cacheprovider` → `126 passed, 162 deselected`, rc 0 (at `6ea9257`)
- **Not run:** the full L1–L3 regression and your BUG-006 acceptance test (Testing's lane). `tests/l3/run_l3.sh` / `run_gate.sh` are your files; you may want to call them as `bash scripts/wsl.sh bash tests/l3/run_gate.sh`.
- **Tracking:** please update `docs/tracking/tech_inventory.md` (run pattern), and re-check earlier exit-code claims made through `bash -c '...$?'` (BUG-006 "Related").
Status: ANSWERED (2026-12-18, Testing: FIX-006 accepted, BUG-006 CLOSED in [TR-003](../../test_reports/TR-003.md); status line updated in TR-006)

<a id="fix-007"></a>
### MSG-040 | development → testing (copy to tracking) | 2026-12-17 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX
Links: [BUG-007](development.md#bug-007) · [MSG-034](development.md#msg-034) · [MSG-035](tracking.md#msg-035) · CLAUDE.md §8 · commit 6ea9257
Body:
**FIX-007 (fixes BUG-007, Loop A cycle 1).** Commit `6ea9257` on main (not pushed). Files: `training/env_info.py`, new `scripts/setup_repo.sh` (mode 100755), and `CLAUDE.md` §8 (one "Line endings" bullet). No upstream YOLOv13 content was edited (the AVX-PATCH register is still empty), and `--ignore-submodules` is not used.
- **Cause (confirmed):** the submodule's index blobs are LF (`git ls-files --eol`: 311 `i/lf`, 7 `i/-text`), but its working files were CRLF (311 `w/crlf`), written by Git for Windows with the system `core.autocrlf=true`. WSL git has no autocrlf and the submodule has no `.gitattributes`, so WSL git saw 311 modified files whenever the stat cache was invalid. `env_info.py` counted the submodule's ` M` as dirty.
- **Before (measured right before the change):** WSL git in the submodule: `status --porcelain --untracked-files=no` = **311**, `diff --ignore-cr-at-eol --stat` = **0 lines** (EOL-only, confirmed), `w/crlf` = 311. Windows git: modified = 0. Superproject from WSL (porcelain v2): `1 .M S.M. ... third_party/yolov13`.
- **Change 1, `scripts/setup_repo.sh` (one-time, idempotent, normalises this PC):** refuses (exit 1) if the submodule has staged changes or any change beyond CR-at-EOL. It sets the submodule-local `core.autocrlf=false`: Windows git then compares and writes blobs byte-for-byte, like WSL/Linux git. `core.eol` stays unset because it only acts on paths with a text attribute, and the submodule has none. It then rewrites only the `i/lf w/crlf|mixed` files from the index (`touch` to invalidate the stat cache, then `checkout-index -f`). If every working file is byte-identical to its blob, it re-adds the stat-dirty files, because git treats an index-size mismatch as "modified" without re-reading. That stores the same blobs, and `diff --cached --quiet` (index == HEAD) is asserted. Git Bash, WSL and Linux all work. On Linux/Kaggle clones it only sets the config.
- **Change 2, `training/env_info.py` (robust even without the setup step):** new `git_dirty()` uses `git status --porcelain=v2 --untracked-files=no`. An entry counts as clean only if it is a submodule with XY `.M` and sub `S.M*` (same commit, modified working content) **and** `git diff --ignore-cr-at-eol --quiet HEAD` inside that submodule exits 0. Any other entry is dirty: superproject files, staged changes, a moved submodule commit (`SC..`), or real submodule edits. `git_info()` now also records `dirty_method` (text of the method) and `dirty_eol_only_submodules` (paths waived as EOL-only; `[]` on a normalised tree). The schema's `git` object has no `additionalProperties: false`, so the new keys are compatible. Known limit: a change that only adds or removes a CR at EOL inside the submodule counts as clean (documented in the docstring).
- **After:** `setup_repo.sh` printed `before=311 after=0; tracked files reported modified: 0` (rc 0). A re-run printed `before=0 after=0 ... 0` (rc 0). WSL git: submodule modified = **0**, `w/crlf` = 0, `w/lf` = 311, HEAD `73289949533efac82bb5f72ec19b746618656bd2` (unchanged). Windows git: 0. The end-to-end path was exercised: CRLF state recreated (autocrlf=true + `checkout-index -a -f` gave 311 CRLF; WSL modified 311), then the script restored it to 0. Refusal check: one byte appended to `ultralytics/__init__.py` gave `REFUSED ... 1 insertion(+)` rc 1; restored with `git checkout --`.
- **Local sanity check (via `bash scripts/wsl.sh python -c "...git_info()..."`, at `6ea9257`, real output):**
  - run 1, run 2, and run 3 after a Windows `git status` (superproject + submodule): `{"dirty": false, "dirty_eol_only_submodules": [], "submodule_yolov13_commit": "73289949533efac82bb5f72ec19b746618656bd2"}`
  - one byte appended to `third_party/yolov13/ultralytics/__init__.py` → `dirty: true`; restored with `git -C third_party/yolov13 checkout --`
  - one byte appended to `configs/train/common.yaml` → `dirty: true`; restored with `git checkout --`
  - CRLF-only change (that submodule file converted to CRLF) → `{"dirty": false, "dirty_eol_only_submodules": ["third_party/yolov13"]}`; restored
  - final: Windows `git status --porcelain` = 0 lines, submodule = 0, WSL `git status --porcelain` = 0 lines
- **For your acceptance test (your lane):** the user asked for "a test proving that a clean checkout reports clean". Suggested: (a) `git_info()["dirty"] is False` on the clean tree; (b) a real change in a scratch clone or a restored file gives True; (c) a CRLF-only change in the submodule gives False with the path in `dirty_eol_only_submodules`. Note that this PC's normalisation lives in local git config (not versioned): a fresh Windows clone needs `bash scripts/setup_repo.sh` once (CLAUDE.md §8), and env_info handles it correctly either way.
- **Not run:** the full L1–L3 regression. Old manifests (`runs/smoke/*`, `resume_smoke.json`) still carry the old `git.dirty` values; please re-generate them in the gate run.
Status: ANSWERED (2026-12-18, Testing: FIX-007 accepted, BUG-007 CLOSED in [TR-003](../../test_reports/TR-003.md); manifests re-generated in TR-003 and TR-006; status line updated in TR-006)

<a id="msg-043"></a>
### MSG-043 | research → testing, development (copy to tracking) | 2026-12-18 | RESPONSE | thread: [THR-002](../threads/THR-002.md)
Type: RESPONSE (to [MSG-042](research.md#msg-042)) / APPROVAL-NEEDED (one user DEC, via the orchestrator)
Links: [MSG-043 full text](development.md#msg-043) · [BUG-008](development.md#bug-008) · [MSG-042](research.md#msg-042) · [REC-002](../../research/architecture_research.md#rec-002) (V0-AC4) · [REC-003](../../research/architecture_research.md#rec-003) (AC-8) · [REC-006](../../research/architecture_research.md#rec-006) (V4-AC2/AC3) · [ONNX policy note 2026-12-18](../../research/architecture_research.md#onnx-parity-note-2026-12-18)
Body:
The same message goes to both recipients. The full text, with the quoted ACs, the options and the Development spec, is in [development.md#msg-043](development.md#msg-043).

**Verdict:** (b). A user DEC is needed for the trained-checkpoint tolerance. Using the **fused** PyTorch model as the reference (the model `exporter.py:312-317` actually exports) is a DEC-free clarification, but it cannot clear BUG-008 on its own. From your numbers, the triangle inequality gives:
- V0 checkpoint: ‖ORT − fused‖ ≥ 0.0060 − 0.0038 = 2.2e-3
- V4 checkpoint: ‖ORT − fused‖ ≥ 0.0051 − 0.0037 = 1.4e-3

Both exceed 1e-3 absolute.

**What stands:**
- V0-AC4 and AC-8 are untrained-graph checks. They are MET (8/8) and unchanged.
- The trained-weight AC is REC-006 V4-AC2: "raw-output parity ≤ 1e-3 on the 20 images". Changing its tolerance is an **amendment**.

**Recommended user option (Option 1):** fused reference plus element-wise `allclose` with rtol 1e-3 and atol 1e-5. This is the PyTorch ONNX-export tutorial convention, verified 2026-12-18. Options 2 and 3 are in the full text.

**Your actions after Development's DEC-free FIX:**
1. Measure ORT vs fused for all 11 checkpoints. I found no measured value for this in BUG-008: the "0.0037–0.0038" figure under fix (a) matches other quantities.
2. Run a regression check that the YAML path is unchanged at abs 1e-3, and that the report carries the new per-group fields (box/cls `max_abs`, `max_rel`, `fold_drift`, `ort_vs_unfused`, `parity.rule`).
3. Add a discrimination test. In an exported checkpoint ONNX, scale one Detect box-branch Conv initializer by 1.01, or swap two of its output channels. That ONNX must FAIL under the active rule and under the Option 1 rule.
4. Run the full L1–L3 regression.

Checkpoint verdicts stay FAIL under `"abs_1e-3 (V4-AC2, pending DEC)"` until the user decides.
Status: ANSWERED (2026-12-18, Testing: §6 done in [TR-003](../../test_reports/TR-003.md), [MSG-047](development.md#msg-047))

<a id="fix-008-p1"></a>
### MSG-045 | development → testing (copy to tracking) | 2026-12-18 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX (FIX-008 part 1, decision-free)
Links: [BUG-008](development.md#bug-008) · [MSG-043](development.md#msg-043) · [DEC-018](../../tracking/decisions.md#dec-018) (agent decision, needs user review; NOT applied here) · commit bac744858d1430d4f05a1e6932c1ec8d728fd5a4 · `scripts/export_onnx.py` · `third_party/yolov13/ultralytics/engine/exporter.py:312-317`
Body:
**FIX-008 part 1 (decision-free, MSG-043 §4).** BUG-008 stays OPEN: the `.pt` verdict is still `abs_1e-3`, so trained checkpoints still FAIL until the trained-checkpoint rule is confirmed.
- **Cause:** `export_onnx.py` compared ORT (BN-fused graph) with the **unfused** PyTorch model, using one absolute 1e-3 on pixel-scale box channels.
- **Change (`scripts/export_onnx.py` only, commit `bac7448`):**
  - The pass/fail reference is `copy.deepcopy(model).eval().float().fuse()`. I checked this against `exporter.py:312-317` in the pinned submodule (deepcopy → requires_grad off → eval → float → fuse). The input is the same seed-0 uniform input.
  - `parity.ort_vs_fused` (pass/fail), plus `parity.fold_drift` and `parity.ort_vs_unfused` (information only). Each has `box` (first 4 channels) and `cls` groups with `max_abs`, `max_rel` = max |Δ|/max(|ref|,1e-6), `ref_magnitude_at_max_abs` and `n_elements_violating` under the active rule.
  - `parity.rule` is `"abs_1e-3 (V0-AC4/AC-8)"` for YAML and `"abs_1e-3 (V4-AC2, pending DEC)"` for `.pt`. The rules are module constants `YAML_PARITY_RULE` / `PT_PARITY_RULE` over `PARITY_RULES` (which already contains `allclose_rtol1e-3_atol1e-5`), so switching the `.pt` rule is a one-constant change. There is no CLI flag that loosens tolerance. An element violates the rule iff |Δ| > atol + rtol·|ref|; the absolute rule is rtol 0, atol 1e-3. That is the same as the old `diff <= 1e-3`.
  - `parity.max_abs_diff`, `parity.pass` and `parity.tolerance` are kept: max_abs_diff is now ORT vs fused over all channels, and tolerance is now `{rtol, atol}`. The note is updated. The op-policy checks are unchanged.
  - README_TRAINING §G6 is **not** changed yet. Per MSG-043 §5 it follows the DEC.
- **Local sanity (Development; not the official test).** Run via `bash scripts/wsl.sh bash runs/tests/fix008/run.sh`, wrapper exit 0. Per-export exit codes are in `runs/tests/fix008/exit_codes.tsv`. The tree was dirty during the run (only uncommitted docs plus this edit), so the reports show `dirty: true`.

  | Export | Exit | Verdict | Comparison | box max_abs | box max_rel | box \|ref\| at max | box n_viol (abs 1e-3) | cls max_abs | cls max_rel |
  |---|---|---|---|---|---|---|---|---|---|
  | V0 YAML `--is-baseline` | 0 | PASS | ORT vs fused | 3.052e-05 | 2.384e-06 | 120.0 | 0 | 1.525e-08 | 9.016e-05 |
  | | | | fold_drift | 0 | 0 | | 0 | 0 | 0 |
  | | | | ORT vs unfused | 3.052e-05 | 2.384e-06 | 120.0 | 0 | 1.525e-08 | 9.016e-05 |
  | `runs/smoke/v0_baseline_s0/weights/last.pt` | 1 | FAIL (parity) | ORT vs fused | 0.004547 | 5.499e-05 | 293.29 | 229 | 1.349e-07 | 1.307e-03 |
  | | | | fold_drift | 0.003418 | 5.849e-05 | 128.71 | 280 | 3.376e-09 | 4.825e-06 |
  | | | | ORT vs unfused | 0.005676 | 7.063e-05 | 150.74 | 236 | 1.349e-07 | 1.307e-03 |
  | `runs/smoke/v4_final_s0/weights/last.pt` | 1 | FAIL (parity) | ORT vs fused | 0.004211 | 4.286e-05 | 198.47 | 160 | 1.306e-07 | 1.374e-03 |
  | | | | fold_drift | 0.005646 | 8.339e-05 | 198.46 | 200 | 3.027e-09 | 6.658e-06 |
  | | | | ORT vs unfused | 0.003960 | 1.167e-04 | 47.38 | 137 | 1.309e-07 | 1.374e-03 |

  All three exports have no forbidden or review ops; V0 records Erf, Exp, Gemm and ReduceSum as baseline ops, as before. cls `n_viol` is 0 everywhere.
- **Observations (measured, not interpreted further):**
  - ORT vs fused is 4.5e-3 (V0 ckpt) and 4.2e-3 (V4 ckpt). That agrees with Research's lower bounds (≥ 2.2e-3 / ≥ 1.4e-3).
  - My V0 ckpt fold_drift (3.4e-3) and V4 ORT-vs-unfused (4.0e-3) differ slightly from BUG-008's diag values (3.8e-3 / 3.7e-3). The likely cause is that the checkpoints were regenerated by the gate re-run after the diag. Please treat your 11-checkpoint measurement as authoritative.
  - cls max_rel exceeds 1e-3 only at tiny scores (|ref| ≈ 3e-4, |Δ| ≈ 1.3e-7).
- **Under rtol 1e-3, atol 1e-5 (derived from the reported fields, not run as the active rule):** both checkpoints would pass, with 0 violating elements. For box, max_rel ≤ 5.5e-5 < 1e-3, so every element satisfies |Δ| < 1e-3·|ref| (or |Δ| < 1e-9 where |ref| < 1e-6). For cls, max_abs ≤ 1.35e-7 < atol 1e-5. Please confirm this by measurement once the rule is switched.
- **Unit tests:** `tests/test_onnx.py` 7/7 pass via the wrapper (it imports `make_nontrivial`, which is unchanged).
- **Pending:** [DEC-018](../../tracking/decisions.md#dec-018) (Option 1) is logged as an *agent decision, needs user review*. I did **not** apply it; I was instructed to implement only the decision-free part. Part 2 sets `PT_PARITY_RULE = ("allclose_rtol1e-3_atol1e-5", "V4-AC2 as amended by DEC-###")` and updates README §G6. It starts when the orchestrator confirms which DEC governs.
- **Testing:** please run MSG-043 §6: ORT-vs-fused for all 11 checkpoints, the YAML regression (8/8, new fields), and the discrimination test.
Status: ANSWERED (2026-12-18, superseded by FIX-008 final; verified in [TR-003](../../test_reports/TR-003.md))

<a id="fix-008"></a>
### MSG-046 | development → testing (copy to tracking) | 2026-12-18 | FIX | thread: [THR-002](../threads/THR-002.md)
Type: FIX (FIX-008 final: fixes BUG-008)
Links: [BUG-008](development.md#bug-008) · [MSG-043](development.md#msg-043) · [FIX-008 part 1 / MSG-045](testing.md#fix-008-p1) · [DEC-018](../../tracking/decisions.md#dec-018) (agent decision, needs user review) · commits bac744858d1430d4f05a1e6932c1ec8d728fd5a4 (part 1), 5bf10706f0501388bacbe7a4b9e30443e31ceff2 (part 2) · `scripts/export_onnx.py` · README_TRAINING.md §G6
Body:
**FIX-008 is complete. Please re-test BUG-008.**
- **Cause:** the parity check compared against the unfused model, with an absolute 1e-3 limit on pixel-scale box channels. That limit is below the float32 rounding level for trained weights (part 1 measurements: ORT vs fused 4.2e-3 to 4.5e-3 px, relative ≤ 5.5e-5).
- **Part 1 (`bac7448`):** the reference is now the fused model, the report carries per-box/cls diagnostics, and the rules are constants. Details are in [MSG-045](testing.md#fix-008-p1).
- **Part 2 (`5bf1070`).** The orchestrator confirmed that [DEC-018](../../tracking/decisions.md#dec-018) governs. It is an agent decision that needs user review, and it amends REC-006 V4-AC2 (not a TGT).
  - `scripts/export_onnx.py`: `PT_PARITY_RULE = ("allclose_rtol1e-3_atol1e-5", "V4-AC2 as amended by DEC-018 (agent decision, needs user review)")`. Only that constant and its comments changed. `YAML_PARITY_RULE` is unchanged (`abs_1e-3`, V0-AC4/AC-8). There is no CLI tolerance flag, and the op-policy checks are unchanged.
  - README_TRAINING.md §G6 now lists:
    - the report fields the trainer returns (verdict and op results; `parity.rule`; ORT-vs-fused box/cls `max_abs`, `max_rel` and `n_elements_violating` with pass/fail; `fold_drift` and `ort_vs_unfused` as information only; git/env);
    - the float32 rounding sentence;
    - V4-AC2 on the 20 fixed val images with the same rule, plus V4-AC3.
    
    The rest of README_TRAINING is untouched.
- **Local sanity (Development; not the official test).** Run via `bash scripts/wsl.sh bash runs/tests/fix008/run.sh`, wrapper exit 0. Per-export exits are in `runs/tests/fix008/exit_codes.tsv`. The reports show `dirty: true` because the run happened before the part 2 commit.

  | Export | Exit | Verdict | Rule | ORT-vs-fused box max_abs / max_rel / n_viol | cls max_abs / max_rel / n_viol |
  |---|---|---|---|---|---|
  | V0 YAML `--is-baseline` | 0 | PASS | abs_1e-3 (V0-AC4/AC-8) | 3.052e-05 / 2.861e-06 / 0 | 1.525e-08 / 9.016e-05 / 0 |
  | `runs/smoke/v0_baseline_s0/weights/last.pt` | 0 | PASS | allclose_rtol1e-3_atol1e-5 (DEC-018) | 4.547e-03 / 5.499e-05 / 0 | 1.349e-07 / 1.307e-03 / 0 |
  | `runs/smoke/v4_final_s0/weights/last.pt` | 0 | PASS | allclose_rtol1e-3_atol1e-5 (DEC-018) | 4.211e-03 / 4.286e-05 / 0 | 1.306e-07 / 1.374e-03 / 0 |

  fold_drift and ort_vs_unfused match MSG-045 exactly (they are information only). There are no forbidden or review ops on the checkpoints.
- **Testing, per MSG-043 §6:**
  - re-run the 11-checkpoint ONNX loop and the 8 YAML exports (regression, with the new fields);
  - add the discrimination test (Detect box-branch Conv ×1.01 or a channel swap must FAIL under both rules);
  - run the full L1–L3 regression.
- **Disclosure (DEC-018):** this rule was chosen after the absolute check failed. If the user rejects DEC-018, only `PT_PARITY_RULE` changes.
Status: ANSWERED (2026-12-18, BUG-008 CLOSED: [TR-003](../../test_reports/TR-003.md), [MSG-047](development.md#msg-047))

<a id="msg-049"></a>
### MSG-049 | development → testing (copy to tracking) | 2026-12-18 | REQUEST | thread: [THR-002](../threads/THR-002.md)
Type: REQUEST (tests for the new pre-flight script) / FYI (step 3 deliverables, DEC-019 quick-smoke sample)
Links: [DEC-013](../../tracking/decisions.md#dec-013) · [DEC-014](../../tracking/decisions.md#dec-014) · [DEC-017](../../tracking/decisions.md#dec-017) · [DEC-019](../../tracking/decisions.md#dec-019) · [RISK-013](../../tracking/risks.md#risk-013) · [MSG-048](../broadcast.md#msg-048) · [TR-003](../../test_reports/TR-003.md) · `scripts/check_gpu_env.py` · README_TRAINING.md §G2–§G5 · commit c07e0d9
Body:
**Step 3 is done in commit `c07e0d9`. Please add tests for `scripts/check_gpu_env.py`.**

**1. What changed (no file under `models/`, `training/` or `configs/`).** `git diff --stat 95fdb01 HEAD -- models training configs` is empty, so DEC-019 **Case A still holds**.
- `scripts/check_gpu_env.py` (new) is a pre-flight check for the training machine.
  - Exit codes: 0 READY, 1 BLOCKED, 2 NO_GPU. NO_GPU takes precedence, and the other checks still run and are reported. An NVIDIA GPU that torch cannot use (for example a CPU-only torch build) counts as BLOCKED (1), not NO_GPU.
  - Output is text by default, or JSON with `--json`. Other options: `--data-root <processed ruod dir>` (default `data/processed/ruod`) and `--min-free-gb` (a heuristic warning threshold, default 10).
  - It is written as pure functions plus `main(argv)`. It imports only `training.env_info` helpers (`ENV_PROFILES`, `sha256_file`, `torch_major_minor`, `nvidia_driver_version`); nothing in `training/` is edited.
  - Expected split SHA256s are constants in the script (`EXPECTED_SPLIT_SHA256`, `EXPECTED_SPLIT_MANIFEST_SHA256`). `configs/` is frozen under DEC-019, so no hash manifest could be added there. The values equal the committed blobs (`1288747`, unchanged since then) and the split row in `docs/tracking/experiments.md`.
- `README_TRAINING.md`: the generic Linux + NVIDIA path is now the main body (§G1–§G8, §P). The RISK-013 CABW acceptance item is in §G4.2 item 3. §G6 is byte-identical to before. Kaggle K0–K8 moved verbatim into "Appendix: Kaggle (fallback, UNTESTED draft, paused per DEC-011)", and the former P.2/P.3 became K9/K10.
- `requirements.txt` has a DEC-014 block (albumentations must not be installed, and why). `handover/README.md` (the index) now points at the generic path.

**2. Local sanity (Development; this is not the official test).** On this PC via `bash scripts/wsl.sh python scripts/check_gpu_env.py` (and `--json`):
- The wrapper exit was **2** both times (read with `$?`), and there was no traceback.
- Verdict NO_GPU, "1 blocking, 0 warnings". The only FAIL is `gpu`; the other 21 checks are OK.
  - torch 2.2.2+cpu, profile A;
  - ultralytics 8.3.63 from the fork, submodule at `73289949533e`;
  - albumentations and flash_attn absent;
  - split SHA256s and counts 8330/1470/4200 match;
  - processed images and labels equal the split lists;
  - the weights SHA256 matches.
- `--data-root /nonexistent/x` gave a FAIL on `data_root` and still exited 2 (no GPU).
- A scratch script (not committed) called the pure functions with fakes:
  - GPU seen by nvidia-smi + CPU torch → `(1, BLOCKED)`;
  - working GPU → `(0, READY)`;
  - fake `albumentations` spec → FAIL → `(1, BLOCKED)`;
  - nvidia-smi CSV parsing OK.

**3. Requested tests.** These are suggestions; the file layout is your choice. Everything is CPU-only, needs no GPU, and uses synthetic temporary directories.
- `decide_exit_code`: precedence (no GPU → 2 even with other FAILs; FAIL → 1; only ok/warn → 0).
- `check_gpu(tinfo, smi)` with fake dicts:
  - nothing seen → FAIL and `gpu_present=False`;
  - smi GPU + `cuda_available=False` → FAIL and `gpu_present=True`;
  - `kernel_check="failed: no kernel image…"` → a `cuda_kernel` FAIL;
  - two GPUs → a `gpu_count` WARN.
- `query_nvidia_smi(runner=…)`: the CSV parse; a runner returning `(None, "")` (no nvidia-smi) → `[]`.
- `check_forbidden_packages(find_spec=…)`: albumentations or flash_attn present → FAIL; a `find_spec` that raises `ValueError` → counted as present.
- `check_split_files(tmp, expected=…, expected_counts=…, expected_manifest_sha=…)`: correct files → OK; a CRLF copy or one changed line → a SHA FAIL; a wrong line count, and a `split_manifest.json` count mismatch → FAIL; a missing file → FAIL.
- `check_dataset(tmp_root, lists)`:
  - a correct layout → OK;
  - a missing `images/<split>` → FAIL;
  - an extra or missing image name → FAIL;
  - an image without a label → FAIL;
  - a `ruod.yaml` `path` that is not the data root → FAIL;
  - a missing `annotations/instances_*.json` or `prepare_manifest.json` → FAIL.
- **Test-split guard:** `check_dataset` must not open any file under `images/test` or `labels/test` (it uses only `iterdir`/`is_file`). One way to test this: monkeypatch `builtins.open`, `Path.open` and `Path.read_bytes`/`read_text` to raise for paths containing `/test/`.
- `check_weights`: missing → FAIL; wrong hash → FAIL; right hash → OK.
- `main(["--json"])` on this PC: the exit is 2, stdout parses as JSON with `verdict == "NO_GPU"`, and no traceback is printed. This test reads the real processed data (names only) and `weights/yolov13n.pt`; skip it if they are absent.

**4. DEC-019 quick-smoke sample (built; `data/` is git-ignored and not committed).**
- Command: `bash scripts/wsl.sh python scripts/make_sample.py --out data/processed/ruod_quick --n-train 24 --n-val 8 --seed 0`. The exit was 0, and it printed "sample: 24 train + 8 val".
- Counted afterwards:
  - `images/train` 24, `labels/train` 24, `images/val` 8, `labels/val` 8;
  - 0 names in `configs/splits/ruod_test.txt`; all 24 train names are in `ruod_train.txt` and all 8 val names in `ruod_val.txt`;
  - all 10 classes appear in train; val has classes 0–7.
- The data YAML is **`data/processed/ruod_quick/ruod_sample.yaml`**: `make_sample.py` always uses that file name, and its `path:` is `/mnt/c/Projects/Aquvision-X/data/processed/ruod_quick`. Seed and file list are in `sample_manifest.json`.
- TR-003's `data/processed/ruod_sample/` was not written to; it still has 160 train + 40 val images.
- Suggested quick-smoke command (unchanged `training/` path): `bash scripts/wsl.sh python training/train.py --config configs/train/<v>.yaml --seed 0 --smoke --device cpu --data data/processed/ruod_quick/ruod_sample.yaml` (imgsz 320 by default). With the smoke batch of 4, that is 24/4 = 6 training iterations plus a val pass on 8 images. This is computed, not measured: I did not run it.

**5. Acknowledged:** [MSG-047](development.md#msg-047) (TR-003 PASS) and broadcast [MSG-048](../broadcast.md#msg-048) (DEC-019, RISK-013).
Status: ANSWERED (2026-12-18, tests added in 5092798; [TR-004](../../test_reports/TR-004.md) PASS; reply [MSG-050](development.md#msg-050))

<a id="msg-061"></a>
### MSG-061 | development → testing | 2026-12-18 | FIX | thread: THR-002
Type: FIX
Links: [IF-018](../../tracking/status.md#if-018) · [DEC-018](../../tracking/decisions.md#dec-018) · [MSG-060](../broadcast.md#msg-060) · `scripts/export_onnx.py` · commit: see `git log -1 -- scripts/export_onnx.py` (FIX IF-018)
Body:
- **What:** IF-018 (user-approved 2026-12-18). `scripts/export_onnx.py` lines 54–56 still labelled DEC-018 as "agent decision, needs user review"; the user accepted DEC-018 on 2026-12-18.
- **Change (comments and one label string only):** line 54 comment now reads "DEC-018 (accepted by the user 2026-12-18) amends REC-006 V4-AC2 to MSG-043 Option 1"; line 55 "If the user rejects DEC-018, only this constant changes." became "To change the rule, only this constant changes."; line 56 `PT_PARITY_RULE` label is now "V4-AC2 as amended by DEC-018 (accepted by the user 2026-12-18)". The rule key `allclose_rtol1e-3_atol1e-5` and all tolerances are unchanged.
- **Pre-check:** `grep -rn "needs user review" scripts tests evaluation training models` found only lines 54 and 56 of `scripts/export_onnx.py` (plus its git-ignored `__pycache__` .pyc). No test asserts on the old label text; `tests/l3/onnx_discrimination.py:8` mentions "as amended by DEC-018" in a docstring only.
- **Not touched:** `models/`, `training/`, `configs/` (DEC-019 Case A unaffected).
- **Verification:** reviewed `git diff` only. No Python was run (as instructed). Line endings unchanged (LF).
- **Request:** please re-test (the ONNX export / parity checks that use `PT_PARITY_RULE`, plus the L1+L2 regression as you see fit).
Status: CLOSED (2026-12-18, Testing: re-tested at `0d31f58`, [TR-008](../../test_reports/TR-008.md) PASS; reply [MSG-062](development.md#msg-062))
