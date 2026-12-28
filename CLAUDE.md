# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# AquaVision-X — Team Operating Guide

AquaVision-X is an academic underwater object-detection project built on YOLOv13n.
**`PROJECT_DIRECTION.md` is the authoritative project specification.** Read it before any work. If anything conflicts with it, follow it and flag the conflict.

**Scope decisions:** RUOD is the only dataset, with no cross-dataset evaluation ([DEC-001](docs/tracking/decisions.md#dec-001)). No full training on this PC: the current deliverable is a clean, tested codebase plus a training handover package; full training, L4 and the final test evaluation are run later by an external GPU trainer ([DEC-004](docs/tracking/decisions.md#dec-004), replaces DEC-002). Every version must export to ONNX (no flash-attn, FFT or deformable conv) (DEC-004). Raspberry Pi deployment and the demo app are out of scope for now; the ONNX-export rule is kept ([DEC-007](docs/tracking/decisions.md#dec-007)). Current goal: "Phase 1 complete" (§5, [DEC-008](docs/tracking/decisions.md#dec-008)), amended by [DEC-011](docs/tracking/decisions.md#dec-011): Kaggle work paused; current gate "model build & test complete" (§5). Licence: AGPL-3.0 ([DEC-010](docs/tracking/decisions.md#dec-010)). Tracking keeps paper-ready records in `docs/paper/` ([DEC-009](docs/tracking/decisions.md#dec-009)).

---

## 1. The Team

The main Claude Code session is the **orchestrator**. It runs the pipeline below, delivers messages between agents, relays every question or approval to the user, and never skips a gate. Subagents cannot call each other or the user directly. All communication goes through the shared message system (§3) and the orchestrator.

| Agent | Role | Writes to | Never does |
|---|---|---|---|
| `research` | Literature, overlap analysis, **performance targets**, hypotheses, experiment design, root-cause analysis when targets are missed | `docs/research/` | Edit code, run training |
| `development` | Recon, baseline, approved modules, **bug fixes**, configs, inference, demo (demo out of scope for now, DEC-007) | `models/`, `configs/`, `training/`, `datasets/`, `inference/`, `app/`, `docs/architecture.md` | Long training, report results, change splits or metrics |
| `testing` | Data validation, tests, controlled runs, evaluation, **comparison against targets**, bug trace-back | `tests/`, `evaluation/`, `runs/`, `docs/test_reports/` | Edit model code |
| `tracking` | Records **everything**: activity, messages, loops, decisions, tools, environment, traceability, reports | `docs/tracking/` | Edit code, run experiments |

---

## 2. Pipeline (strict order)

```
STAGE 1  RESEARCH     analysis → overlap verdicts → REC (spec) → H (hypothesis)
                      → TGT (performance targets, FROZEN) → EXP design
            │  gate: user approves REC + TGT (tracking logs DEC)
            ▼
STAGE 2  DEVELOPMENT  implement exactly the approved spec → sanity check → HO to testing
            │
            ▼
STAGE 3  TESTING      L1 unit → L2 graph → L3 smoke ──FAIL──► LOOP A (defect loop)
                      │ PASS
                      ▼ (user approves the long run)
                      L4 controlled run on VALIDATION → compare with TGT
                      │
              ┌───────┴────────┐
          TGT MET          TGT NOT MET ──► LOOP B (performance loop)
              │
              ▼
STAGE 4  CLOSE        final test-set evaluation (ONCE) → tracking records → next version
```

Each version (V0 → V1 → V2 → V3 → V4) goes through Stages 1–4. **Development on a version stops only when its version-close condition (§5) is met.**

**(DEC-004) Handover mode:** on this PC Stage 3 ends after L1–L3 (CPU smoke tests on ≤ 200 RUOD images) plus an ONNX export check for every version. The **L4 controlled run and Loop B are DEFERRED** until the external GPU trainer returns logs and metrics in the results template; they are then compared against the targets frozen before handover. Stage 4's test-set evaluation is run **once per version by the external trainer**.

### LOOP A — Defect loop (tests fail)

```
testing  ─BUG-###─►  development  ─FIX (new commit)─►  testing
   ▲                                                      │
   └──────────── re-run ALL of L1–L3 (regression) ◄───────┘
```
- Testing writes a **BUG report with a full trace** (§4): failing test, command, error or stack trace, commit, and the suspected file or line.
- Development fixes **only** that bug, commits, and replies with `FIX-###` linked to the bug.
- Testing re-runs **every** L1–L3 test, not just the failed one. **(DEC-019)** For L3 in bug-fix reruns this means *quick smoke* (32-image sample, imgsz 320, a few iterations) on the affected configs only; the full 11-config L3 runs once, as the final gate (TR-003's full L3 counts as that run if nothing under `models/`, `training/` or `configs/` changes after it).
- The loop repeats until all tests pass. **After 5 cycles on the same bug**, the orchestrator escalates to the user.

### LOOP B — Performance loop (target missed)

```
testing  ─GAP-REPORT─►  research (root-cause analysis)
                           │
          ┌────────────────┴─────────────────┐
   implementation fault                design limitation
          │                                  │
   ─BUG-###─► development ─► testing     propose revision ─► USER decides (DEC)
```
- Comparisons use the **validation split only**. The test split is never used inside a loop.
- Research classifies the cause: an implementation fault goes back into Loop A. A design limitation becomes a revision proposal, which needs the user's approval.
- **Maximum 3 performance iterations per version.** Hyperparameter changes count as iterations and must be the same for any baseline they are compared against.
- If the target is still missed after 3 iterations, the orchestrator presents the user with three options: **accept as a documented negative result**, **revise the design**, or **drop the module**. The user decides, and Tracking logs it.

---

## 3. Communication System (parallel, linked)

All agents can send messages to each other at any stage, not just in pipeline order.

```
docs/comms/
├── inbox/research.md       ← messages TO research
├── inbox/development.md    ← messages TO development
├── inbox/testing.md        ← messages TO testing
├── inbox/tracking.md       ← messages TO tracking
├── broadcast.md            ← messages to ALL agents
└── threads/THR-###.md      ← one file per conversation topic
```

**Every agent, at the start of every task:** read its own inbox and `broadcast.md`, and act on or reply to unanswered messages.
**Every agent, at the end of every task:** post its outputs as messages, and copy every message to `docs/comms/inbox/tracking.md`, so Tracking sees all traffic.

Message format (append to the receiver's inbox):
```markdown
### MSG-### | <from> → <to> | <date time> | <TYPE> | thread: THR-###
Type: REQUEST / RESPONSE / BUG / FIX / GAP-REPORT / TARGET / QUESTION / FYI / APPROVAL-NEEDED
Links: [REC-001](../research/architecture_research.md#rec-001) · [TR-004](../test_reports/TR-004.md) · commit abc123
Body:
Status: OPEN / ANSWERED / CLOSED
```

The orchestrator delivers messages. When an agent posts a REQUEST, BUG or GAP-REPORT, the orchestrator invokes the receiving agent next.

### Internal linking rules
- Every ID is a **clickable Markdown link** to the file and anchor where it is defined, for example `[TGT-V1](../research/performance_targets.md#tgt-v1)`.
- Every document ends with a **Links** section listing what it depends on and what depends on it.
- Tracking maintains the **traceability matrix** (`docs/tracking/traceability.md`), which follows each requirement through to its result: `GAP → RQ → H → REC → TGT → DEC → commit → TR → EXP → result → DEC(close)`.

---

## 4. Shared IDs

| ID | Meaning | Issued by |
|---|---|---|
| `REC-###` | Research recommendation / module spec | Research |
| `H-###` | Hypothesis | Research |
| `TGT-V#` | **Frozen performance target for a version** | Research (frozen by Tracking after the user's DEC) |
| `GAPR-###` | Gap report: target missed | Testing |
| `RCA-###` | Root-cause analysis | Research |
| `BUG-###` | Defect, with trace | Testing |
| `FIX-###` | Fix commit linked to a bug | Development |
| `TR-###` | Test report | Testing |
| `EXP-###` | Registered experiment | Tracking |
| `DEC-###` | User decision | Tracking |
| `MSG-###`, `THR-###` | Message, thread | Any agent / Tracking |
| `LOOP-V#-A#`, `LOOP-V#-B#` | Loop iteration record | Tracking |
| `RPT-###` | Tracking report | Tracking |

---

## 5. Stop Conditions

**A version is closed when all of these hold:**
1. All L1–L3 tests pass (no open BUG).
2. Either (a) the L4 validation results meet the frozen `TGT-V#`, using the rule in the Testing Agent's §10, **or** (b) the user has made a recorded DEC after Loop B ran out (accept the negative result, revise, or drop).
3. The final test-set evaluation has been run **once** and its TR is filed.
4. Tracking has logged the version-close DEC and updated the traceability matrix.

**(DEC-004)** Conditions 2 and 3 can only be met after the external trainer returns results. Until then a version can reach at most "handover-ready": condition 1 met, ONNX export passes, and its TGT frozen.

**(DEC-008) Phase 1 complete** (the current goal) requires, with evidence: L1–L3 pass for every version (no open BUG); the ONNX export check passes for every version; TGT-V0…V4 frozen (together: "handover-ready" above); the handover package complete in `handover/` plus `README_TRAINING.md`; the root `README.md` cleaned; RESEARCH_SUMMARY and the guide PDFs updated; everything committed and pushed, with GitHub matching local.

**(DEC-011 amendment, 2026-12-17) Current gate: "model build & test complete".** Gate items: L1–L3 pass for every version and all 11 training configs (1-epoch CPU smoke), the resume test, ONNX checks for every version, a full L1+L2+L3 regression with no open BUG (Loop A for every defect), TGT-V0…V4 frozen; then commit, push and verify GitHub == local. **All Kaggle work is paused** (no Kaggle datasets, kernel pushes or Kaggle API use); the handover package stays as an **untested draft** and is not a gate item; the README / RESEARCH_SUMMARY / guide-PDF refresh is not a gate item now. Deferred: epochs/batch, Kaggle accounts, the RUOD Kaggle dataset ([DEC-011](docs/tracking/decisions.md#dec-011); DEC-008 history kept in [decisions.md](docs/tracking/decisions.md#dec-008-amendment)).

**Development stops for the project when:** V4 (or the last approved version) is closed, every item in PROJECT_DIRECTION §15 is checked, and Tracking has issued the final project report.

---

## 6. Rules for Every Agent

1. Never fabricate results, citations, equations or metrics. A value you didn't measure or verify is "not measured" or "unverified".
2. Paper numbers are never AquaVision-X results. Label them "reported by <paper>".
3. Proposed does not mean validated.
4. **Targets are frozen before code is written** and can change only through a user DEC. Never lower or raise a target after seeing results.
5. **The test split is touched once per version**, at close. All loops use validation data. (DEC-004: the external trainer runs that single test evaluation; smoke tests here use train/val samples only.)
6. Ask before: large downloads, long training, deleting anything, replacing the YOLO code, changing scope, architecture, splits or metrics, or system-level installs.
7. Never claim a command succeeded without checking its output.
8. Stay in your lane. If another agent's file needs a change, send a message.
9. **Every action is reported to Tracking** through its inbox.

---

## 7. How the User Starts Things

- "Tracking agent: initialize the project docs, comms folders and risk register."
- "Research agent: activate. Run Stage 1 for V0 and V1 using `sources/papers/`."
- "Development agent: run the reconnaissance from PROJECT_DIRECTION §16."
- "Orchestrate V1 through the full pipeline."
- "Tracking agent: show status." / "Generate the weekly report." / "Run an integrity audit."

---

## 8. Technical Reference (commands and code architecture)

Details: [docs/architecture.md](docs/architecture.md) (Development's notes), [README_TRAINING.md](README_TRAINING.md) (the handover recipe), [TR-001](docs/test_reports/TR-001.md) (the latest test run).

### Environment
- **All Python runs inside WSL2 (Ubuntu 26.04), not on Windows.** The project environment is the git-ignored Linux venv `.venv-linux` in the repo root (uv, Python 3.11.18, torch 2.2.2+cpu, from `requirements.txt`; rebuilt 2026-12-17 after the repo moved out of OneDrive, see `docs/tracking/tech_inventory.md`). There is no Windows Python environment for the project.
- **Run pattern: `scripts/wsl.sh` is the ONLY supported way for agents to run commands in WSL** (FIX-006, BUG-006). From Git Bash, in any directory: `bash scripts/wsl.sh python <args>` (`python` maps to `.venv-linux/bin/python`); any other command runs as given, e.g. `bash scripts/wsl.sh git status`. It runs `wsl.exe --cd <repo> --exec env GLIBC_TUNABLES=glibc.rtld.execstack=2 <cmd> <args>`: there is no intermediate shell, so arguments arrive unchanged, and the wrapper's exit status is the Linux command's exit status. Read it with `$?` in Git Bash after the wrapper returns. Put multi-step work in a script file and run `bash scripts/wsl.sh bash <script>`. The `GLIBC_TUNABLES` setting is required for `onnxruntime==1.15.1` on glibc ≥ 2.41. There is no PowerShell variant: Windows PowerShell 5.1 does not pass embedded quotes to native programs faithfully, so use Git Bash.
- **Never** read `$?`, `${PIPESTATUS[...]}` or `$VAR` inside a `wsl -- bash -c '...'` string, and never use `wsl -- <cmd>` for commands with quoted arguments. wsl.exe re-parses the joined string in another Linux shell, which expands variables too early and strips quotes and backslashes (BUG-006: it printed `CHECK_RC=0` when the real exit was 1).
- **Line endings (FIX-007, BUG-007):** after a fresh clone on Windows, run `bash scripts/setup_repo.sh` once. It sets `core.autocrlf=false` for the `third_party/yolov13` submodule and rewrites its CRLF working files as LF from the index. It refuses to run if the submodule has real content changes, and it is safe to re-run; on Linux and Kaggle clones it only sets the config. Without it, Windows git and WSL git disagree about the submodule. `training/env_info.py` ignores CR-at-EOL-only submodule differences anyway (`git.dirty_method` in the manifest), and real content changes still report `dirty: true`.
- Install order is torch first (CPU or CUDA index), then `pip install -r requirements.txt`, which installs `third_party/yolov13` (a git submodule pinned at `7328994`) in editable mode. Never install `flash-attn`, the PyPI `ultralytics` package, `albumentations` (if it is importable it silently changes the augmentation recipe) or `third_party/yolov13/requirements.txt`.
- Always run from the repo root: checkpoints pickle `models.modules.*`, and a missing `models` package makes Ultralytics report a misleading "YOLOv5 model" error.

### GPU server (college DGX, from 2026-12-28)
The WSL notes above describe the laptop only. On the server (Ubuntu 24.04, one NVIDIA B200, **shared with other users**), run Python directly, with **no `scripts/wsl.sh`**:
```bash
source scripts/gpu_env.sh      # from the repo root, in every new shell: activates .venv and keeps all caches in .tools/
python <args>
```
- **Environment:** `.venv` (uv, Python 3.11), install Profile B: `torch==2.7.1` / `torchvision==0.22.1` from the cu128 index (the same build for every run), then `uv pip install -r requirements.txt`. All other pins are unchanged. torch 2.2.2 has no kernels for the B200 (sm_100). `uv`, its cache and Python live in the git-ignored `.tools/`; nothing is installed outside the repo.
- **Pre-flight:** `python scripts/check_gpu_env.py` must exit 0 before any training.
- **Shared GPU:** run `nvidia-smi` first, use at most ~40 GB, and never stop or change another user's process.
- **Short trials (≤ 10 epochs, timing and memory only):** `python scripts/gpu_trial.py --config configs/train/<v>.yaml --seed 0 --epochs 5`; output goes to `runs/trial/`. These are not results.
- **Quick smoke on the GPU:** `AVX_PY=.venv/bin/python AVX_DEVICE=0 bash tests/l3/run_quick_final.sh`.
- Full training, deleting data, pushing to GitHub and anything outside this folder need the user's approval.

### Tests (pytest, CPU, synthetic data only)
```bash
bash scripts/wsl.sh python -m pytest tests/ -p no:cacheprovider -rA     # full L1+L2 suite
bash scripts/wsl.sh python -m pytest tests/ -m l1                       # L1 unit;  -m l2 = graph tests; marker "slow" also exists
bash scripts/wsl.sh python -m pytest tests/test_lacfm.py::<test_name>   # a single test
```
(Inside WSL, or on Linux/Kaggle, drop the `bash scripts/wsl.sh` prefix and use the venv's `python`.)
`tests/conftest.py` imports `models` before any model is built and provides `build_model("V1")`, `model_factory` (a session-cached deepcopy) and `synthetic_batch()`. Tests must never read RUOD's test split.

### Main entry points
- `training/train.py --config configs/train/<v>.yaml --seed {0,1,2} --device 0`. For L3 on this PC use `--smoke --device cpu` (1 epoch at imgsz 320 on `data/processed/ruod_sample/`; `--data` is allowed only together with `--smoke`). It refuses a dirty git tree (unless `--allow-dirty`, which is recorded), multi-GPU, CPU without `--smoke`, and a wrong `weights/yolov13n.pt` SHA256.
- `scripts/download_ruod.py` → `scripts/prepare_ruod.py` (COCO→YOLO, reuses `configs/splits/`; `--recompute-split` needs a DEC) → `scripts/make_sample.py` (a ≤ 200-image smoke sample from train/val).
- `scripts/export_onnx.py` (with `--is-baseline` for V0, otherwise `--baseline-ops <v0 report>`) checks ops against `scripts/onnx_policy.py`. `scripts/benchmark.py` measures CPU latency.
- `scripts/evaluate.py`: `--split test` needs `--confirm-test-close` and is blocked from repeating by `runs/test_eval_ledger.json`.

### Architecture (the big picture)
- **There are no edits to upstream YOLOv13** (the AVX-PATCH register is empty). Everything hooks in at runtime when `import models` runs, in `models/registry.py`:
  - it injects the custom module classes into `ultralytics.nn.tasks` so that YAML names resolve;
  - it wraps `parse_model` so two-input modules (`LACFM_DC`, `DC_EdgePrior`, with `from: [X, D]`) parse;
  - it forces `USE_FLASH_ATTN = False` and `YOLO_AUTOINSTALL=False`.
  Every script and test must `import models` before building a model.
- **Model versions are YAMLs** in `configs/` (V0 = upstream plus `nc: 10`). `ImageTap` at index 0 exposes the input image to `DegradationEstimator`, whose 5-channel output D feeds the LACFM-DC (V1) and DC-EP (V2) layers. Inserting layers shifts indices: every YAML line comments its V0 index, and each YAML's `avx_remap` block maps COCO weights onto the new indices through `models/weight_remap.py`, which fails loudly on any mismatch.
- **Training recipe split:** `configs/train/common.yaml` is the single shared recipe. Version files may set only the model, seeds, pretrained layout and CABW, and `training/config.py` enforces that. `training/trainer.py` (`AVXDetectionTrainer`) adds remapped init and CABW (V3, a training-only loss reweighting in `training/losses.py`, with a resume side-car `weights/cabw_state.pt`).
- **ONNX constraints:** use a static image size (a multiple of 32), and no flash-attn, FFT, deformable conv or `grid_sample`. Fixed kernels are non-persistent buffers, and conv blocks use Ultralytics `Conv` so BN folds at export.
