"""Crash-safe wrapper around training/train.py for ONE protocol run. Safe to call again after any crash.

    python scripts/run_protocol.py --config configs/train/v0_baseline.yaml --seed 0

The run directory decides what happens (``decide``):
  done    both avx_val_last.json and avx_val_best.json exist        -> exit 0
  fresh   no run directory (one that died before its first checkpoint is moved to runs/train/_aborted/)
  resume  weights/last.pt has epochs left                           -> train.py --resume
  eval    all epochs trained, killed before/while evaluating         -> validation of last.pt / best.pt only
          (upstream resume would train one extra epoch, or refuse a stripped checkpoint)
Upstream writes last.pt in place, so a kill during the write can leave a broken file. After every
save the checkpoint is copied atomically to weights/backup/; a broken last.pt is restored from it.
Other guards: one process per run (file lock), waits for a clean git tree, per-process GPU memory cap.
Training code, recipe and validation settings are those of training/train.py. Val split only.
Every start is appended to <run>/avx_sessions.jsonl.
``--rehearsal-epochs`` / ``--rehearsal-data``: crash tests on the sample data, output in runs/rehearsal/.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import csv
import fcntl
import json
import os
import shutil
import time
from pathlib import Path

import torch

from _bootstrap import REPO_ROOT
from training import train as T
from training.env_info import git_dirty, git_info

TAGS = ("last", "best")


def load_ckpt(path: Path) -> dict | None:
    """The checkpoint, or None if it is missing or unreadable (truncated by a kill)."""
    try:
        c = torch.load(path, map_location="cpu", weights_only=False)
        return c if isinstance(c, dict) and "epoch" in c else None
    except Exception:  # truncated zip / pickle errors have many types
        return None


def atomic_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".tmp")
    shutil.copyfile(src, tmp)
    with open(tmp, "rb+") as f:
        os.fsync(f.fileno())
    os.replace(tmp, dst)


def backup_checkpoint(wdir: Path) -> None:
    for name in ("cabw_state.pt", "last.pt"):
        if (wdir / name).exists():
            atomic_copy(wdir / name, wdir / "backup" / name)


def val_done(run_dir: Path, tag: str) -> bool:
    try:
        d = json.loads((run_dir / f"avx_val_{tag}.json").read_text(encoding="utf-8"))
        return d["metrics"]["map50_95"] is not None
    except (OSError, ValueError, KeyError):
        return False


def decide(run_dir: Path, epochs: int) -> tuple[str, int]:
    """(action, completed epochs). Restores last.pt from the backup if last.pt is unreadable."""
    if all(val_done(run_dir, t) for t in TAGS):
        return "done", epochs
    if not run_dir.exists():
        return "fresh", 0
    w = run_dir / "weights"
    ck = load_ckpt(w / "last.pt")
    if ck is None and load_ckpt(w / "backup" / "last.pt") is not None:
        if (w / "last.pt").exists():
            os.replace(w / "last.pt", w / "last_unreadable.pt")
        for name in ("last.pt", "cabw_state.pt"):
            if (w / "backup" / name).exists():
                atomic_copy(w / "backup" / name, w / name)
        ck = load_ckpt(w / "last.pt")
    if ck is None:
        return "fresh", 0
    done = int(ck["epoch"]) + 1
    if done <= 0 or done >= epochs:  # stripped (epoch -1) or fully trained
        return "eval", epochs
    return "resume", done


def trim_results(csv_path: Path, completed: int) -> int:
    """Drop rows of epochs that were logged but never checkpointed (they are trained again)."""
    if not csv_path.exists():
        return 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    keep = rows[:1] + [r for r in rows[1:] if r and int(float(r[0])) <= completed]
    if len(keep) == len(rows):
        return 0
    tmp = csv_path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(keep)
    os.replace(tmp, csv_path)
    return len(rows) - len(keep)


def post_eval(rc, run_dir: Path, device: str) -> None:
    """Same calls as the end of training/train.py; skips a checkpoint that is already evaluated."""
    from ultralytics.utils.torch_utils import strip_optimizer

    from training.metrics_io import evaluate_weights

    gt = rc.data_yaml.parent / "annotations" / "instances_val.json"
    for tag in TAGS:
        if val_done(run_dir, tag):
            continue
        w = run_dir / "weights" / f"{tag}.pt"
        ck = load_ckpt(w)
        if ck is None:
            raise SystemExit(f"{w} is missing or unreadable; needs a manual decision")
        if ck["epoch"] != -1:
            strip_optimizer(w)
        res = evaluate_weights(w, rc.data_yaml, split="val", device=device, batch=int(rc.ultralytics["batch"]),
                               project=run_dir, name=f"avx_val_{tag}", coco_gt=gt if gt.exists() else None)
        res.update({"run_name": rc.run_name, "version": rc.version, "seed": rc.seed, "checkpoint": tag})
        (run_dir / f"avx_val_{tag}.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--config", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--device", default="0")
    p.add_argument("--max-gb", type=float, default=12.4, help="cap for PyTorch's allocations (CUDA context adds ~0.8)")
    p.add_argument("--rehearsal-epochs", type=int, default=None)
    p.add_argument("--rehearsal-data", default=None)
    a = p.parse_args()
    if (a.rehearsal_epochs is None) != (a.rehearsal_data is None):
        raise SystemExit("--rehearsal-epochs and --rehearsal-data go together")

    load = T.load_run_config

    def load_cfg(cfg, seed):
        rc = load(cfg, seed)
        if a.rehearsal_epochs:
            rc.project = REPO_ROOT / "runs" / "rehearsal"
            rc.data_yaml = Path(a.rehearsal_data).resolve()
            rc.ultralytics["epochs"] = a.rehearsal_epochs
            rc.overrides.update({"epochs": a.rehearsal_epochs, "rehearsal": True})
        return rc

    T.load_run_config = load_cfg
    rc = load_cfg(a.config, a.seed)
    run_dir, epochs = rc.project / rc.run_name, int(rc.ultralytics["epochs"])

    (rc.project / ".locks").mkdir(parents=True, exist_ok=True)
    lock = open(rc.project / ".locks" / rc.run_name, "w")  # released by the kernel when the process dies
    fcntl.flock(lock, fcntl.LOCK_EX)

    action, completed = decide(run_dir, epochs)
    print(f"[run] {rc.run_name}: {action} ({completed}/{epochs} epochs done)", flush=True)
    if action == "done":
        return 0
    while git_dirty()[0]:
        print("[run] tracked files have uncommitted changes; waiting for a commit", flush=True)
        time.sleep(15)
    if a.device != "cpu":
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.max_gb * 1e9 / total), 0)

    if action == "fresh" and run_dir.exists():
        dest = rc.project / "_aborted" / f"{rc.run_name}_{time.strftime('%Y%m%d_%H%M%S')}"
        dest.parent.mkdir(exist_ok=True)
        run_dir.rename(dest)
        print(f"[run] no usable checkpoint; old directory moved to {dest}", flush=True)
    session = {"start": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "pid": os.getpid(), "action": action,
               "completed_epochs": completed, "commit": git_info()["commit"], "max_gb": a.max_gb}
    if action == "resume":
        session["results_rows_dropped"] = trim_results(run_dir / "results.csv", completed)

    def log_session(d: Path) -> None:
        with open(d / "avx_sessions.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(session) + "\n")

    if action == "eval":
        log_session(run_dir)
        post_eval(rc, run_dir, a.device)
        return 0

    from ultralytics.utils.callbacks import base

    base.default_callbacks["on_pretrain_routine_start"].append(lambda t: log_session(Path(t.save_dir)))
    base.default_callbacks["on_model_save"].append(lambda t: backup_checkpoint(Path(t.wdir)))
    argv = ["--config", a.config, "--seed", str(a.seed), "--device", a.device]
    if action == "resume":
        argv += ["--resume", str(run_dir / "weights" / "last.pt")]
    return T.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
