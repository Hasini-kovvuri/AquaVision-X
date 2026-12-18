"""CABW end-to-end smoke test (Testing agent, TR-007; DEC-020 rejected by the user 2026-12-18).

Why: CABW's default warm-up is 3 epochs, so every 1-epoch smoke run (TR-003 full L3, TR-006
quick smoke) logged w_c == 1 for every class and never exercised the class weights (RISK-013).
This file closes that gap WITHOUT touching models/, training/ or configs/: it writes a COPY of
the real version config into pytest's tmp_path, changes only ``name`` (so runs/smoke/<name>_s0
never overwrites TR-003's outputs) and, for the CABW arms, ``cabw.warmup_epochs: 0``. Then it
runs the unmodified entry point:

    training/train.py --config <copy> --seed 0 --smoke --device cpu \
        --data data/processed/ruod_quick/ruod_sample.yaml

(DEC-019 quick sample: 24 train + 8 val images, imgsz 320, batch 4, one epoch; no test split.)

Cases (each one training subprocess, about 1-2 min on CPU):
  * v3_cabw  warm-up 0 -> exit 0, cabw_log.csv written, some |w_c - 1| > 1e-6, log says warmup=0
  * v4_final warm-up 0 -> same
  * v3_cabw  warm-up 3 (unchanged) -> all w_c == 1 (documents why smoke never caught a gap)
  * v0_baseline, v1_lacfm_dc, v2_dcep (unchanged except name) -> exit 0, NO cabw_log.csv,
    no "CABW attached" log line, manifest cabw.beta == 0
Plus a fast config-level check (no training) that every V0-V2-family config loads with
beta == 0 and every CABW config with beta == 0.5.

How to run (L3 tests are skipped unless --run-l3 is given; commit first so the manifests
record dirty=false):

    bash scripts/wsl.sh python -m pytest tests/test_cabw_e2e.py -p no:cacheprovider -rA --run-l3

Outputs: runs/smoke/<name>_e2e*_s0/ (git-ignored). A pre-existing dir of the same name is moved
aside to <dir>.prev-<timestamp> (never deleted). Smoke metrics are NOT results.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
TRAIN_CFG = REPO_ROOT / "configs" / "train"
QUICK_DATA = REPO_ROOT / "data" / "processed" / "ruod_quick" / "ruod_sample.yaml"
WEIGHTS = REPO_ROOT / "weights" / "yolov13n.pt"
SMOKE_ROOT = REPO_ROOT / "runs" / "smoke"
TOL = 1e-6

NO_CABW_FAMILY = [
    "v0_baseline", "v1_lacfm_dc", "v1u_lacfm_dc_uncond", "v2_dcep",
    "v2c_v0base_dcep", "v2cu_v0base_dcep_uncond", "v2u_dcep_uncond",
]
CABW_FAMILY = ["v3_cabw", "v4_final", "v4_loo_minus_dcep", "v4_loo_minus_lacfm"]


# ---- fast config-level check (no training) --------------------------------------------------
@pytest.mark.l2
def test_cabw_beta_per_config():
    from training.config import load_run_config

    for c in NO_CABW_FAMILY:
        rc = load_run_config(TRAIN_CFG / f"{c}.yaml", 0)
        assert rc.cabw.beta == 0.0 and not rc.cabw.enabled, c
    for c in CABW_FAMILY:
        rc = load_run_config(TRAIN_CFG / f"{c}.yaml", 0)
        assert rc.cabw.beta == 0.5 and rc.cabw.enabled, c
        assert rc.cabw.warmup_epochs == 3, c  # the shipped default the e2e test overrides in a copy


# ---- end-to-end smoke runs ------------------------------------------------------------------
def _write_copy(tmp_path: Path, cfg: str, new_name: str, warmup: int | None) -> Path:
    d = yaml.safe_load((TRAIN_CFG / f"{cfg}.yaml").read_text(encoding="utf-8"))
    d["name"] = new_name
    if warmup is not None:
        d["cabw"]["warmup_epochs"] = warmup
    out = tmp_path / f"{new_name}.yaml"
    out.write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8")
    return out


def _run(tmp_path: Path, cfg: str, new_name: str, warmup: int | None):
    if not QUICK_DATA.exists():
        pytest.skip(f"quick sample missing: {QUICK_DATA} (scripts/make_sample.py, DEC-019)")
    if not WEIGHTS.exists():
        pytest.skip(f"pretrained weights missing: {WEIGHTS}")
    copy = _write_copy(tmp_path, cfg, new_name, warmup)
    run_dir = SMOKE_ROOT / f"{new_name}_s0"
    if run_dir.exists():  # move aside, never delete
        run_dir.rename(run_dir.with_name(f"{run_dir.name}.prev-{time.strftime('%Y%m%dT%H%M%S')}"))
    cmd = [sys.executable, "training/train.py", "--config", str(copy), "--seed", "0",
           "--smoke", "--device", "cpu", "--data", str(QUICK_DATA.relative_to(REPO_ROOT))]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, timeout=1800)
    out = p.stdout + p.stderr
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "e2e_stdout.log").write_text(
        f"$ {' '.join(cmd)}\n# copy of configs/train/{cfg}.yaml: name={new_name} warmup={warmup}\n"
        f"# exit {p.returncode} after {time.time() - t0:.1f} s\n{out}",
        encoding="utf-8",
    )
    assert p.returncode == 0, f"{cfg} exit {p.returncode}\n{out[-4000:]}"
    manifest = json.loads((run_dir / "avx_manifest.json").read_text(encoding="utf-8"))
    return run_dir, out, manifest


def _read_weights(path: Path) -> list[dict[str, float]]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [{k[2:]: float(v) for k, v in r.items() if k.startswith("w_")} for r in rows]


@pytest.mark.l3
@pytest.mark.slow
@pytest.mark.parametrize("cfg", ["v3_cabw", "v4_final"])
def test_cabw_weights_move_with_warmup0(tmp_path, cfg):
    run_dir, out, manifest = _run(tmp_path, cfg, f"{cfg}_e2e_w0", warmup=0)
    assert manifest["cabw"] == {"beta": 0.5, "ema": 0.99, "warmup_epochs": 0}
    assert "CABW attached (beta=0.5, ema=0.99, warmup=0)" in out
    log = run_dir / "cabw_log.csv"
    assert log.exists(), f"{log} missing"
    rows = _read_weights(log)
    assert len(rows) == 1, f"expected one epoch row, got {len(rows)}"
    w = rows[0]
    assert len(w) == 10
    dev = {c: abs(v - 1.0) for c, v in w.items()}
    print(f"[TR-007] {cfg} warmup=0 w_c: " + ", ".join(f"{c}={v:.6f}" for c, v in w.items()))
    print(f"[TR-007] {cfg} min w_c={min(w.values()):.6f} max w_c={max(w.values()):.6f} "
          f"n(|w-1|>{TOL})={sum(d > TOL for d in dev.values())}")
    assert max(dev.values()) > TOL, f"all class weights stayed 1.0: {w}"
    assert all(0.5 - TOL <= v <= 1.5 + TOL for v in w.values()), f"w_c outside [1-beta, 1+beta]: {w}"
    assert (run_dir / "weights" / "cabw_state.pt").exists()


@pytest.mark.l3
@pytest.mark.slow
def test_cabw_default_warmup_keeps_weights_at_one(tmp_path):
    run_dir, out, manifest = _run(tmp_path, "v3_cabw", "v3_cabw_e2e_w3", warmup=None)
    assert manifest["cabw"]["warmup_epochs"] == 3
    assert "CABW attached (beta=0.5, ema=0.99, warmup=3)" in out
    rows = _read_weights(run_dir / "cabw_log.csv")
    assert len(rows) == 1
    print(f"[TR-007] v3_cabw warmup=3 w_c: {rows[0]}")
    assert all(v == 1.0 for v in rows[0].values()), rows[0]


@pytest.mark.l3
@pytest.mark.slow
@pytest.mark.parametrize("cfg", ["v0_baseline", "v1_lacfm_dc", "v2_dcep"])
def test_no_cabw_log_for_v0_v2(tmp_path, cfg):
    run_dir, out, manifest = _run(tmp_path, cfg, f"{cfg}_e2e", warmup=None)
    assert manifest["cabw"]["beta"] == 0.0
    assert "CABW attached" not in out
    assert not (run_dir / "cabw_log.csv").exists()
    assert not (run_dir / "weights" / "cabw_state.pt").exists()
    print(f"[TR-007] {cfg}: no cabw_log.csv, no cabw_state.pt, no 'CABW attached' line")
