"""CPU latency benchmark (ONNX Runtime) + model size/complexity report.

Frozen measurement protocol (docs/research/performance_targets.md, REC-002 item 3):
ONNX Runtime CPU execution provider, FP32, batch 1, 1x3x640x640, fixed thread count,
50 warm-up + 200 timed runs; the **median** is the reported latency (mean, p90, std also
written). Model-only time: pre/post-processing (letterbox, NMS) is excluded.
Optional ``--pt`` / ``--yaml`` adds params and GFLOPs @640 from Ultralytics ``get_num_params``/``get_flops``.

    python scripts/benchmark.py --onnx runs/onnx/v0.onnx --yaml configs/baseline_yolov13n.yaml --out runs/bench/v0.json

Status: written, not executed (RISK-006). Allowed on the development PC under APR-010.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import json
import os
import platform
import time
from pathlib import Path

import numpy as np

from training.env_info import env_info, git_info, sha256_file


def bench_onnx(path: Path, imgsz: int, threads: int, warmup: int, iters: int, seed: int) -> dict:
    import onnxruntime as ort

    so = ort.SessionOptions()
    so.intra_op_num_threads = threads
    so.inter_op_num_threads = 1
    so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    sess = ort.InferenceSession(str(path), sess_options=so, providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0]
    x = np.random.default_rng(seed).random((1, 3, imgsz, imgsz), dtype=np.float32)
    for _ in range(warmup):
        sess.run(None, {inp.name: x})
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        sess.run(None, {inp.name: x})
        times.append((time.perf_counter() - t0) * 1000.0)
    t = np.asarray(times)
    return {
        "median_ms": float(np.median(t)),
        "mean_ms": float(t.mean()),
        "p90_ms": float(np.percentile(t, 90)),
        "std_ms": float(t.std(ddof=1)),
        "min_ms": float(t.min()),
        "max_ms": float(t.max()),
        "warmup": warmup,
        "iters": iters,
        "threads_intra": threads,
        "threads_inter": 1,
        "onnxruntime": ort.__version__,
        "provider": "CPUExecutionProvider",
        "precision": "FP32",
        "input": f"1x3x{imgsz}x{imgsz}",
    }


def model_complexity(model_path: str, nc: int) -> dict:
    import models  # noqa: F401
    from ultralytics import YOLO

    y = YOLO(model_path)
    from training.metrics_io import model_complexity as _mc

    params, gflops = _mc(y.model)  # Model.info(verbose=False) returns None upstream (BUG-002)
    return {"source": model_path, "params": int(params), "gflops_640": float(gflops) if gflops else None,
            "note": "unfused, Ultralytics get_num_params/get_flops; GFLOPs via thop (may not count pooling/elementwise ops)"}


def main() -> int:
    p = argparse.ArgumentParser(description="ORT CPU latency + size benchmark")
    p.add_argument("--onnx", required=True)
    p.add_argument("--yaml", default=None, help="model YAML for params/GFLOPs")
    p.add_argument("--pt", default=None, help="checkpoint for params/GFLOPs (instead of --yaml)")
    p.add_argument("--nc", type=int, default=10)
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--threads", type=int, default=4, help="fixed intra-op threads (record; keep equal across versions)")
    p.add_argument("--warmup", type=int, default=50)
    p.add_argument("--iters", type=int, default=200)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    onnx_path = Path(a.onnx)
    res = {
        "onnx": str(onnx_path),
        "onnx_size_bytes": onnx_path.stat().st_size,
        "onnx_sha256": sha256_file(onnx_path),
        "latency": bench_onnx(onnx_path, a.imgsz, a.threads, a.warmup, a.iters, a.seed),
        "machine": {"cpu": platform.processor(), "logical_cpus": os.cpu_count(), "platform": platform.platform()},
        "git": git_info(),
        "env": env_info(),
    }
    src = a.pt or a.yaml
    res["complexity"] = model_complexity(src, a.nc) if src else "not measured"
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps({"median_ms": res["latency"]["median_ms"], "onnx_size_bytes": res["onnx_size_bytes"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
