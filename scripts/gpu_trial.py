"""Short timing / memory trial of one training config on a GPU. NOT a protocol run, NOT a result.

    python scripts/gpu_trial.py --config configs/train/v0_baseline.yaml --seed 0 --epochs 5

Runs training/train.py unchanged except for the epoch count (and, if given, batch / workers) and the
output folder runs/trial/. Every change is recorded in avx_manifest.json under
"deviations_from_common_recipe". Shared-GPU guard: PyTorch may use at most --max-gb of GPU memory
(it raises an out-of-memory error in THIS process instead of taking more).
Writes trial_summary.json (peak memory, seconds per epoch) next to the run.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import csv
import json
import os
import subprocess
import threading

import torch

from _bootstrap import REPO_ROOT
from training import train as T

TRIAL_PROJECT = REPO_ROOT / "runs" / "trial"


def process_gpu_mib() -> int | None:
    """This process's GPU memory as nvidia-smi reports it (includes the CUDA context)."""
    r = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True, timeout=30)
    for line in r.stdout.splitlines():
        pid, _, mem = line.partition(",")
        if pid.strip() == str(os.getpid()) and mem.strip().isdigit():
            return int(mem)
    return None


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--config", required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--epochs", type=int, default=5)
    p.add_argument("--batch", type=int, default=None)
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--max-gb", type=float, default=36.0, help="cap for PyTorch's own allocations")
    p.add_argument("--tag", default="trial")
    a = p.parse_args()
    if a.epochs > 10:
        raise SystemExit("trials are limited to 10 epochs; use training/train.py for real runs")

    total = torch.cuda.get_device_properties(0).total_memory
    torch.cuda.set_per_process_memory_fraction(min(1.0, a.max_gb * 1e9 / total), 0)

    load, run = T.load_run_config, {}

    def load_trial(cfg, seed):
        rc = load(cfg, seed)
        rc.name = f"{rc.name}_{a.tag}"
        rc.project = TRIAL_PROJECT
        rc.ultralytics["epochs"] = a.epochs
        rc.overrides.update({"epochs": a.epochs, "gpu_trial": True, "max_gb": a.max_gb})
        run["dir"] = TRIAL_PROJECT / rc.run_name
        if run["dir"].exists():
            raise SystemExit(f"{run['dir']} exists; choose another --tag")
        return rc

    T.load_run_config = load_trial
    peak, stop = [0], threading.Event()

    def poll():
        while not stop.wait(2):
            try:
                peak[0] = max(peak[0], process_gpu_mib() or 0)
            except (OSError, subprocess.SubprocessError):
                pass

    threading.Thread(target=poll, daemon=True).start()
    argv = ["--config", a.config, "--seed", str(a.seed), "--device", "0"]
    for k in ("batch", "workers"):
        if getattr(a, k) is not None:
            argv += [f"--{k}", str(getattr(a, k))]
    rc = T.main(argv)
    stop.set()

    rows = [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(open(run["dir"] / "results.csv"))]
    t = [float(r["time"]) for r in rows]  # cumulative seconds
    summary = {
        "config": a.config, "seed": a.seed, "epochs": len(t), "batch": a.batch, "workers": a.workers,
        "seconds_per_epoch_incl_val": [round(y - x, 1) for x, y in zip([0.0] + t, t)],
        "peak_process_mib_nvidia_smi": peak[0] or None,
        "peak_torch_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20),
        "peak_torch_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20),
        "note": "timing/memory trial only; metrics of this run are not results",
    }
    (run["dir"] / "trial_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
