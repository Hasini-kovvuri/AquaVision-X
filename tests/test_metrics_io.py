"""L2 regression tests for BUG-002 / FIX-002: training/metrics_io.evaluate_weights (Testing, TR-003).

BUG-002: ``evaluate_weights`` unpacked ``Model.info(verbose=False)``, which upstream returns None, so every
train.py post-eval and scripts/evaluate.py crashed. FIX-002 uses ``model_complexity`` and a deterministic
``<project>/<name>`` output directory. Synthetic images + a freshly built V0 (nc = 10) checkpoint only;
no RUOD data, never the test split. CPU, FP32.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch

from conftest import build_model

pytestmark = [pytest.mark.l2, pytest.mark.slow]

# V0 (configs/baseline_yolov13n.yaml, nc = 10), unfused: TR-001 measured 2,461,861 params, 6.3824 GFLOPs @ 640.
V0_PARAMS = 2_461_861
V0_GFLOPS_640 = 6.3824


@pytest.fixture(scope="module")
def synth_data(tmp_path_factory):
    import cv2

    root = tmp_path_factory.mktemp("synth_eval_ds")
    rng = np.random.default_rng(0)
    for split, n in (("train", 2), ("val", 2)):
        (root / "images" / split).mkdir(parents=True)
        (root / "labels" / split).mkdir(parents=True)
        for k in range(n):
            cv2.imwrite(str(root / "images" / split / f"{split}{k}.jpg"), (rng.random((64, 64, 3)) * 255).astype(np.uint8))
            (root / "labels" / split / f"{split}{k}.txt").write_text(f"{k % 10} 0.5 0.5 0.3 0.3\n")
    names = "\n".join(f"  {i}: c{i}" for i in range(10))
    data = root / "synth.yaml"
    data.write_text(f"path: {root.as_posix()}\ntrain: images/train\nval: images/val\nnames:\n{names}\n")
    return data


@pytest.fixture(scope="module")
def tiny_pt(tmp_path_factory):
    """A minimal Ultralytics-style checkpoint of a freshly built (seed 0) V0 nc = 10 model."""
    model = build_model("V0")
    path = tmp_path_factory.mktemp("ckpt") / "last.pt"
    torch.save({"model": model, "train_args": {}, "epoch": -1}, path)
    return path, sum(p.numel() for p in model.parameters())


def test_model_complexity_returns_values(tiny_pt):
    from ultralytics import YOLO

    from training.metrics_io import model_complexity

    path, n_params = tiny_pt
    params, gflops = model_complexity(YOLO(str(path)).model)
    assert isinstance(params, int) and params == n_params == V0_PARAMS
    assert gflops is not None and gflops > 0 and abs(gflops - V0_GFLOPS_640) < 0.01


def test_benchmark_model_complexity(tiny_pt):
    import benchmark  # scripts/ is on sys.path (conftest)

    path, _ = tiny_pt
    d = benchmark.model_complexity(str(path), 10)
    assert d["params"] == V0_PARAMS and d["gflops_640"] is not None and abs(d["gflops_640"] - V0_GFLOPS_640) < 0.01


def test_evaluate_weights_returns_complexity_and_deterministic_dir(tmp_path, tiny_pt, synth_data):
    """BUG-002: no crash; params/gflops filled; avx_val_<tag>/predictions.json, never avx_val_<tag>2."""
    from training.metrics_io import evaluate_weights

    path, _ = tiny_pt
    kw = dict(split="val", device="cpu", batch=2, project=tmp_path, name="avx_val_last")
    res = evaluate_weights(path, synth_data, **kw)
    mi = res["model_info"]
    assert mi["params"] == V0_PARAMS and mi["gflops_640"] is not None and mi["gflops_640"] > 0
    pred = tmp_path / "avx_val_last" / "predictions.json"
    assert pred.is_file() and Path(res["save_dir"]) == tmp_path / "avx_val_last"
    for k in ("map50_95", "map50", "map75", "precision", "recall"):
        assert k in res["metrics"]

    # second call into the same name: same dir, no numeric suffix, a stale predictions.json is replaced
    pred.write_text('"STALE"', encoding="utf-8")
    res2 = evaluate_weights(path, synth_data, **kw)
    assert Path(res2["save_dir"]) == tmp_path / "avx_val_last"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["avx_val_last"]
    assert isinstance(json.loads(pred.read_text(encoding="utf-8")), list)  # fresh COCO-format detections
    assert res2["model_info"] == mi
