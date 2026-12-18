# Experiment Log (EXP-###)

One section per registered experiment. Machine-readable copy: [experiment_registry.csv](experiment_registry.csv). Metrics are filled in only from a Testing report (TR-###) with a log path. Unknown values are `NR`. Failed and abandoned runs are kept.

**Registered 2026-12-16 by Tracking** from Research's designs ([research_methodology.md](../research/research_methodology.md), v0.2; provisional IDs requested in [MSG-009](../comms/inbox/tracking.md#msg-009)). All are **PLANNED**. None has run. No result exists.

- EXP-001 to EXP-007 are full training runs for the **external GPU trainer**. Under [DEC-004](decisions.md#dec-004), no full training happens on this PC.
- EXP-008 is local and inference-only. It is allowed under DEC-004 ([APR-010](approvals.md#apr-010)), but it is blocked until Python is available ([RISK-006](risks.md#risk-006)).

Common protocol for EXP-001 to EXP-007: the [frozen training protocol](targets_vs_results.md#frozen-protocol). That is 640 input; 300 epochs and batch 32 (orchestrator defaults, pending user confirmation); seeds 0, 1, 2; `last.pt` compared; flash-attn disabled; COCO `yolov13n.pt`; 15% val split; RUOD only. Targets are frozen ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)).

Planned budget: 24–27 full training runs, plus 1 test-set evaluation per closed version ([run budget](../research/research_methodology.md#run-budget)). Sequencing: V0 + V1 + V1-u are handed over first. V2 code follows only after V1 closes.

<a id="exp-001"></a>
## EXP-001 — V0: YOLOv13n baseline on RUOD
- **Status:** PLANNED (external trainer) · **Design:** [EXP-001](../research/research_methodology.md#exp-001) · **Spec:** [REC-002](../research/architecture_research.md#rec-002) · **Tests:** [RQ-001](../research/research_questions.md#rq-001), sanity vs [TGT-V0](../research/performance_targets.md#tgt-v0)
- **Runs:** 3 (seeds 0, 1, 2). Seed std feeds every later tally rule.
- **Results:** none. **TR:** none.

<a id="exp-002"></a>
## EXP-002 — V1: V0 + DE + LACFM-DC vs V0
- **Status:** PLANNED (external trainer) · **Design:** [EXP-002](../research/research_methodology.md#exp-002) · **Spec:** [REC-003](../research/architecture_research.md#rec-003) · **Tests:** [H-002](../research/research_questions.md#h-002) vs [TGT-V1](../research/performance_targets.md#tgt-v1) Part A
- **Runs:** 3, plus 3 more if V0 must be re-run. **Results:** none.

<a id="exp-003"></a>
## EXP-003 — V1-u: unconditioned control (`cond: false`), mandatory
- **Status:** PLANNED (external trainer) · **Design:** [EXP-003](../research/research_methodology.md#exp-003) · **Tests:** [H-003](../research/research_questions.md#h-003) vs [TGT-V1](../research/performance_targets.md#tgt-v1) Part B. This is the option-C claim test.
- **Runs:** 3. **Results:** none.

<a id="exp-004"></a>
## EXP-004 — V2: base + DC-EP vs base
- **Status:** PLANNED (external trainer; after V1 closes) · **Design:** [EXP-004](../research/research_methodology.md#exp-004) · **Spec:** [REC-004](../research/architecture_research.md#rec-004) · **Tests:** [H-004](../research/research_questions.md#h-004) vs [TGT-V2](../research/performance_targets.md#tgt-v2) Part A
- **Base:** the closed V1, or V0 + DE. The V1-close DEC decides which.
- **Runs:** 3, plus 3 more if the base is V0 + DE. **Results:** none.

<a id="exp-005"></a>
## EXP-005 — V2-u: unconditioned edge-gate control, mandatory
- **Status:** PLANNED (external trainer) · **Design:** [EXP-005](../research/research_methodology.md#exp-005) · **Tests:** [H-005](../research/research_questions.md#h-005) vs [TGT-V2](../research/performance_targets.md#tgt-v2) Part B
- **Runs:** 3. **Results:** none.

<a id="exp-006"></a>
## EXP-006 — V3: CABW (β = 0.5) vs baseline loss (β = 0), same architecture (replication-labelled)
- **Status:** PLANNED (external trainer) · **Design:** [EXP-006](../research/research_methodology.md#exp-006) · **Spec:** [REC-005](../research/architecture_research.md#rec-005) · **Tests:** [H-006](../research/research_questions.md#h-006) vs [TGT-V3](../research/performance_targets.md#tgt-v3)
- **Pre-step:** Tracking records H₃ in [targets_vs_results.md](targets_vs_results.md#v3-h3) before any β = 0.5 run.
- **Runs:** 3. The β = 0 runs are reused if unchanged. **Results:** none.

<a id="exp-007"></a>
## EXP-007 — V4: leave-one-out ablation of the final configuration
- **Status:** PLANNED (external trainer) · **Design:** [EXP-007](../research/research_methodology.md#exp-007) · **Spec:** [REC-006](../research/architecture_research.md#rec-006) · **Tests:** [H-007](../research/research_questions.md#h-007) vs [TGT-V4](../research/performance_targets.md#tgt-v4)
- **Runs:** up to 6 new. **Results:** none.

<a id="exp-008"></a>
## EXP-008 — Local efficiency and ONNX benchmark (every version; no training)
- **Status:** PLANNED (local, Testing, CPU only; blocked by [RISK-006](risks.md#risk-006)) · **Design:** [EXP-008](../research/research_methodology.md#exp-008) · **Tests:** the cost limits of TGT-V1 to TGT-V4, and the deployment part of [TGT-V4](../research/performance_targets.md#tgt-v4)
- **Authorisation:** inference-only ONNX export and CPU latency benchmarking on this PC are within DEC-004 ([APR-010](approvals.md#apr-010)).
- **Configs:** V0, V1, V1-u, V2, V2-u, V4. **Results:** none.

<a id="data-ruod-split"></a>
## Data record — RUOD frozen split ([DEC-003](decisions.md#dec-003)), generated 2026-12-17

Shared by EXP-001 to EXP-007 (and the val images used by EXP-008). Logged by Tracking 2026-12-17 from `configs/splits/split_manifest.json` and `runs/prepare_ruod_2026-12-17.log` (read-only).

| Field | Value |
|---|---|
| Generated by | `scripts/prepare_ruod.py` (Development), run 1, 2026-12-17 (~10:01–10:14) |
| Rule | [DEC-003](decisions.md#dec-003): val = 15% of the official train set, fixed seed; **near-duplicate-aware** (group-level: near-duplicate groups go entirely to train or val) |
| Seed | 0 |
| Near-duplicate grouping | dHash 9×8 grayscale (INTER_AREA), 64 bit, threshold 5 bits; 8,493 groups, 763 multi-image groups, largest group 63 images |
| Counts | **train 8,330 / val 1,470** (from the official 9,800 train); **test 4,200** (official, unchanged) |
| Boxes (run 1 log) | train 43,938 · val 7,996 · test 22,969; 0 images without boxes |
| Classes (by category id) | holothurian, echinus, scallop, starfish, fish, corals, diver, cuttlefish, turtle, jellyfish (10). Mapping as written by the script; formal G1 class-mapping check not yet done |
| Source JSON SHA256 | train `ec124c58…6310`, test `b5dee627…22fe` (full values in the manifest) |
| Split files (SHA256 at logging, working tree) | `ruod_train.txt` `79d474ae…ac2c` · `ruod_val.txt` `90335af9…b2fa` · `ruod_test.txt` `05821b3b…a6e876` · `split_manifest.json` `92cd51e3…db96` |
| Commit state | `configs/splits/` **untracked, to be committed** (orchestrator) |
| Leakage audit | **887 of 4,200 test images have a near-duplicate in train** (reported, split not changed) → [RISK-012](risks.md#risk-012) |
| Run 1 outcome | Stopped loudly on 1 JSON/image size mismatch (`008431.jpg`, EXIF orientation) → [DEC-006](decisions.md#dec-006) option A; implementation pending verification. Re-run must reproduce the split files above byte-for-byte (the split does not change under DEC-006) |
| G1 Data | ~~**NOT PASSED** (no L0 data-validation TR yet)~~ **PASSED 2026-12-18 (complete):** scoped L0 PASS in [TR-003 #l0-signoff](../test_reports/TR-003.md#l0-signoff), completed by [TR-009](../test_reports/TR-009.md) (decode 14,000/14,000; 0 label violations in 74,904 lines; 0 train–val exact/near pairs; per-class counts; licence record "licence unconfirmed") |
| Boxes (re-run r2, after DEC-006; measured by TR-009) | train **43,939** · val 7,996 · test 22,969 (`runs/prepare_ruod_r2.log`, independently confirmed by [TR-009](../test_reports/TR-009.md) Check 2). The run-1 train count 43,938 above was one box lower because run 1 dropped `008431.jpg`'s bottom box before the DEC-006 fix |
| Classes check | class IDs 0–9 in every label line, names from `ruod.yaml` ([TR-009](../test_reports/TR-009.md) Check 2–3); per-class counts: [TAB-12](../paper/figures_tables.md#tab-12) |

## Links

- Depends on: [research_methodology.md](../research/research_methodology.md), [performance_targets.md](../research/performance_targets.md), [targets_vs_results.md](targets_vs_results.md), [decisions.md](decisions.md) ([DEC-005](decisions.md#dec-005) COCO init, [DEC-006](decisions.md#dec-006) EXIF rule), [approvals.md](approvals.md), [risks.md](risks.md#risk-012), `configs/splits/`, Testing reports ([TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md): L1/L2 only, no EXP metrics)
- Used by: [experiment_registry.csv](experiment_registry.csv), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [reports/](reports/README.md), the handover package
