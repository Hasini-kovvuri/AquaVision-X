"""Paired CPU latency on a shared machine: all models in one process, on the same fixed cores, interleaved.

    python scripts/benchmark_paired.py --out runs/bench/paired_1.json v0=a.onnx v1=b.onnx ...

Same settings as scripts/benchmark.py (ONNX Runtime CPU, FP32, batch 1, 640, 4 threads, 50 warm-up + 200 timed
runs, median), but separate benchmark.py processes on a loaded server see different cores and load: V2, a
superset of V1, once measured faster than V1. Short alternating blocks give every model the same conditions.
Picks the 4 least busy cores of one CPU socket at start unless --cores is given.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import psutil

BLOCK, WARMUP, ITERS, THREADS = 10, 50, 200, 4


def quiet_cores() -> list[int]:
    busy = np.array(psutil.cpu_percent(interval=2, percpu=True))
    best = None
    for node in Path("/sys/devices/system/node").glob("node[0-9]*"):
        cores = set()
        for part in (node / "cpulist").read_text().strip().split(","):
            lo, _, hi = part.partition("-")
            cores |= set(range(int(lo), int(hi or lo) + 1))
        load = {}
        for c in sorted(cores):  # one entry per physical core, load of the busiest sibling
            sib = (Path(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read_text().strip())
            ids = [int(x) for x in sib.replace("-", ",").split(",")]
            load[min(ids)] = max(busy[i] for i in ids)
        pick = sorted(load, key=load.get)[:THREADS]
        score = sum(load[c] for c in pick)
        if best is None or score < best[0]:
            best = (score, pick)
    return sorted(best[1])


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("models", nargs="+", help="name=path.onnx")
    p.add_argument("--cores", default=None)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    cores = [int(c) for c in a.cores.split(",")] if a.cores else quiet_cores()
    os.sched_setaffinity(0, cores)
    import onnxruntime as ort

    x = np.random.default_rng(0).random((1, 3, 640, 640), dtype=np.float32)
    sess, times = {}, {}
    for m in a.models:
        name, _, path = m.partition("=")
        so = ort.SessionOptions()
        so.intra_op_num_threads, so.inter_op_num_threads = THREADS, 1
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        so.add_session_config_entry("session.force_spinning_stop", "1")  # idle sessions must not use the cores
        sess[name] = ort.InferenceSession(path, sess_options=so, providers=["CPUExecutionProvider"])
        times[name] = []
    names = list(sess)
    for b in range((WARMUP + ITERS) // BLOCK):
        for name in names[b % len(names):] + names[:b % len(names)]:
            for _ in range(BLOCK):
                t0 = time.perf_counter()
                sess[name].run(None, {sess[name].get_inputs()[0].name: x})
                if b * BLOCK >= WARMUP:
                    times[name].append((time.perf_counter() - t0) * 1000)
    base = float(np.median(times[names[0]]))
    out = {"cores": cores, "load_avg": os.getloadavg(), "threads": THREADS, "onnxruntime": ort.__version__,
           "models": {n: {"median_ms": float(np.median(t)), "p10_ms": float(np.percentile(t, 10)),
                          "p90_ms": float(np.percentile(t, 90)), "iters": len(t),
                          "ratio_to_first": float(np.median(t)) / base} for n, t in times.items()}}
    Path(a.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("cores", cores, " ".join(f"{n}: {d['median_ms']:.1f} ms (x{d['ratio_to_first']:.3f})" for n, d in out["models"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
