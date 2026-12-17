"""L3 resume smoke (Testing agent, TR-003): interrupt a 2-epoch CPU smoke after epoch 1, resume it with train.py.

Run inside WSL from the repo root (venv python, GLIBC_TUNABLES set):
    python tests/l3/resume_smoke.py [--config configs/train/v3_cabw.yaml]

Why a harness: ``train.py --smoke`` fixes epochs = 1, and a finished checkpoint cannot be resumed
(Ultralytics strips it: epoch = -1). So phase A runs ``training.train.main`` in a subprocess with two
in-memory test changes only (no repo file is edited):
  * SMOKE_SETTINGS["epochs"] = 2 (recorded by train.py as a smoke deviation in avx_manifest.json);
  * the run name gets the suffix ``_resume`` (run dir runs/smoke/<name>_resume_s0), so the regular L3
    run directory is never touched;
and an ``on_model_save`` callback raises KeyboardInterrupt after epoch 1's last.pt is saved (the same
state as a SIGINT between epochs). Phase B is the unmodified CLI:
    training/train.py --config <cfg> --seed 0 --smoke --device cpu --resume <run>/weights/last.pt
Results -> runs/tests/l3/resume_smoke.json (+ resume_phase_a.log, resume_phase_b.log). Exit 0 = all checks pass.
Smoke metrics are not results.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "runs" / "tests" / "l3"
SUFFIX = "_resume"


def phase_a(config: str) -> int:
    sys.path.insert(0, str(REPO))
    import training.train as T
    from ultralytics.utils.callbacks import base

    T.SMOKE_SETTINGS["epochs"] = 2
    orig = T.load_run_config

    def lrc(cfg, seed):
        rc = orig(cfg, seed)
        rc.name = rc.name + SUFFIX
        return rc

    T.load_run_config = lrc

    def stop(trainer):
        if int(trainer.epoch) == 0:
            raise KeyboardInterrupt("L3 resume smoke: simulated interruption after the epoch-1 save")

    base.default_callbacks["on_model_save"].append(stop)
    try:
        T.main(["--config", config, "--seed", "0", "--smoke", "--device", "cpu"])
    except KeyboardInterrupt as e:
        print(f"[resume-smoke] phase A interrupted as planned: {e}", flush=True)
        return 130
    print("[resume-smoke] phase A was NOT interrupted", flush=True)
    return 1


def run(cmd, log: Path) -> int:
    env = {**os.environ, "PYTHONUNBUFFERED": "1"}
    with open(log, "w", encoding="utf-8") as f:
        f.write("$ " + " ".join(cmd) + "\n")
        f.flush()
        rc = subprocess.run(cmd, cwd=REPO, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
        f.write(f"[exit {rc}]\n")
    return rc


def ckpt_info(p: Path) -> dict:
    import torch

    sys.path.insert(0, str(REPO))
    import models  # noqa: F401

    c = torch.load(p, map_location="cpu")
    ta = c.get("train_args") or {}
    return {"epoch": c.get("epoch"), "has_optimizer": c.get("optimizer") is not None,
            "save_dir": ta.get("save_dir"), "epochs": ta.get("epochs")}


def rows(p: Path) -> int:
    if not p.exists():
        return -1
    with open(p, newline="", encoding="utf-8") as f:
        return max(0, sum(1 for _ in csv.reader(f)) - 1)


def sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/train/v3_cabw.yaml")
    ap.add_argument("--phase-a", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.phase_a:
        return phase_a(a.config)

    import yaml

    name = yaml.safe_load((REPO / a.config).read_text())["name"]
    run_dir = REPO / "runs" / "smoke" / f"{name}{SUFFIX}_s0"
    if run_dir.exists():
        print(f"{run_dir} exists; move it aside first (never deleted by this harness)")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    smoke_before = sorted(p.name for p in (REPO / "runs" / "smoke").iterdir()) if (REPO / "runs" / "smoke").exists() else []
    py = sys.executable
    res: dict = {"config": a.config, "run_dir": str(run_dir), "checks": {}}
    chk = res["checks"]

    rc_a = run([py, str(Path(__file__).resolve()), "--config", a.config, "--phase-a"], OUT / "resume_phase_a.log")
    res["phase_a_exit"] = rc_a
    chk["A_interrupted_as_planned"] = rc_a == 130
    last = run_dir / "weights" / "last.pt"
    if last.exists():
        ia = ckpt_info(last)
        res["phase_a_last"] = ia
        chk["A_last_epoch_index_0"] = ia["epoch"] == 0
        chk["A_last_has_optimizer"] = ia["has_optimizer"]
        chk["A_last_save_dir_is_run_dir"] = ia["save_dir"] is not None and Path(ia["save_dir"]) == run_dir
        chk["A_last_epochs_2"] = ia["epochs"] == 2
    else:
        chk["A_last_pt_exists"] = False
    chk["A_results_rows_1"] = rows(run_dir / "results.csv") == 1
    cabw_side = run_dir / "weights" / "cabw_state.pt"
    res["phase_a_cabw_state_sha256"] = sha(cabw_side)
    chk["A_cabw_state_written"] = cabw_side.exists()
    chk["A_no_post_eval"] = not (run_dir / "avx_val_last.json").exists()

    rc_b = run([py, "training/train.py", "--config", a.config, "--seed", "0", "--smoke", "--device", "cpu",
                "--resume", str(last)], OUT / "resume_phase_b.log")
    res["phase_b_exit"] = rc_b
    log_b = (OUT / "resume_phase_b.log").read_text(encoding="utf-8", errors="replace")
    chk["B_exit_0"] = rc_b == 0
    chk["B_resumed_from_epoch_2_of_2"] = "from epoch 2 to 2 total epochs" in log_b
    chk["B_cabw_state_restored"] = "AVX: CABW state restored" in log_b
    chk["B_results_rows_2"] = rows(run_dir / "results.csv") == 2
    chk["B_cabw_log_rows_2"] = rows(run_dir / "cabw_log.csv") == 2
    chk["B_lambda_log_rows_2"] = rows(run_dir / "avx_lambda_log.csv") == 2
    chk["B_manifest_resume_written"] = (run_dir / "avx_manifest_resume.json").exists()
    if (run_dir / "avx_manifest_resume.json").exists():
        m = json.loads((run_dir / "avx_manifest_resume.json").read_text())
        chk["B_manifest_resumed_from"] = bool(m.get("resumed_from")) and Path(m["resumed_from"]) == last
        res["phase_b_git"] = m.get("git")
    for tag in ("last", "best"):
        chk[f"B_avx_val_{tag}_json"] = (run_dir / f"avx_val_{tag}.json").exists()
        chk[f"B_avx_val_{tag}_predictions"] = (run_dir / f"avx_val_{tag}" / "predictions.json").exists()
    if last.exists():
        ib = ckpt_info(last)
        res["phase_b_last"] = ib
        chk["B_final_last_stripped"] = ib["epoch"] == -1
    res["phase_b_cabw_state_sha256"] = sha(cabw_side)  # informational (EMA may not move during CABW warmup)
    chk["B_cabw_state_present"] = cabw_side.exists()
    smoke_after = sorted(p.name for p in (REPO / "runs" / "smoke").iterdir())
    res["new_dirs_in_runs_smoke"] = sorted(set(smoke_after) - set(smoke_before))
    chk["no_extra_run_dirs"] = res["new_dirs_in_runs_smoke"] == [run_dir.name]
    res["pass"] = all(chk.values())
    (OUT / "resume_smoke.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps(res, indent=2, default=str))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
