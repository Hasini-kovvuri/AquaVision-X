"""Validation/test evaluation into the AquaVision-X results schema (handover/results_template).

Used by ``training/train.py`` (post-training val of last.pt / best.pt) and
``scripts/evaluate.py``. Evaluation settings are fixed here so every version is scored the
same way: conf 0.001, NMS IoU 0.7, max_det 300, imgsz 640, FP32 (half=False), Ultralytics
default rect batching. Metric code is Ultralytics' own (utils/metrics.py), not modified.

COCO size metrics (AP_S/M/L) use pycocotools on Ultralytics' predictions.json and the GT
JSON written by scripts/prepare_ruod.py (area = box w*h in pixels; documented there).

Status: written, not executed (RISK-006). No value produced by this module has been observed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import models  # noqa: F401  (registers AVX modules, disables flash-attn)
from training.env_info import env_info, git_info, sha256_file

EVAL_SETTINGS = {"conf": 0.001, "iou": 0.7, "max_det": 300, "imgsz": 640, "half": False}


def _f(x) -> float | None:
    try:
        return round(float(x), 6)
    except (TypeError, ValueError):
        return None


def model_complexity(yolo_model) -> tuple[int, float | None]:
    """Parameter count and thop GFLOPs @ imgsz 640 of an (unfused) ``torch.nn.Module``.

    Calls Ultralytics' ``get_num_params`` / ``get_flops`` directly. ``Model.info(verbose=False)``
    must not be used: upstream ``model_info`` returns None when ``verbose=False`` (BUG-002).
    ``get_flops`` returns 0.0 when thop fails; that is reported as None ("not measured").
    """
    from ultralytics.utils.torch_utils import get_flops, get_num_params

    params = int(get_num_params(yolo_model))
    gflops = float(get_flops(yolo_model, EVAL_SETTINGS["imgsz"]))
    return params, (gflops if gflops > 0 else None)


def coco_size_metrics(pred_json: Path, gt_json: Path) -> dict[str, Any]:
    """AP/AP50/AP75/AP_S/AP_M/AP_L from pycocotools. Returns {'error': ...} on failure."""
    try:
        from pycocotools.coco import COCO
        from pycocotools.cocoeval import COCOeval
    except ImportError as e:
        return {"error": f"pycocotools not installed: {e}"}
    try:
        preds = json.loads(Path(pred_json).read_text(encoding="utf-8"))
        if not preds:
            return {"error": "predictions.json is empty"}
        gt = COCO(str(gt_json))
        dt = gt.loadRes(str(pred_json))
        ev = COCOeval(gt, dt, "bbox")
        ev.evaluate()
        ev.accumulate()
        ev.summarize()
        s = ev.stats
        return {
            "coco_AP": _f(s[0]), "coco_AP50": _f(s[1]), "coco_AP75": _f(s[2]),
            "coco_AP_small": _f(s[3]), "coco_AP_medium": _f(s[4]), "coco_AP_large": _f(s[5]),
            "note": "pycocotools; area = bbox w*h from the original RUOD COCO annotations",
        }
    except Exception as e:  # report, never hide
        return {"error": f"{type(e).__name__}: {e}"}


def evaluate_weights(
    weights: str | Path,
    data: str | Path,
    split: str = "val",
    device: str = "0",
    batch: int = 32,
    project: str | Path = "runs/eval",
    name: str = "eval",
    coco_gt: str | Path | None = None,
) -> dict[str, Any]:
    """Run Ultralytics validation and return a results-schema dict (see handover/results_template)."""
    from ultralytics import YOLO

    weights = Path(weights)
    yolo = YOLO(str(weights))
    is_pt = weights.suffix == ".pt"
    params = gflops = None
    if is_pt:
        params, gflops = model_complexity(yolo.model)  # unfused, imgsz 640 (BUG-002)
    # The output dir is reused (exist_ok=True below). Drop only a stale predictions.json from an
    # earlier (possibly interrupted) evaluation so the COCO metrics can never read old detections.
    stale = Path(project) / name / "predictions.json"
    if stale.is_file():
        stale.unlink()
    m = yolo.val(
        data=str(data),
        split=split,
        batch=batch if is_pt else 1,  # static ONNX graphs have batch 1
        device=device,
        save_json=True,
        plots=False,
        project=str(project),
        name=name,
        exist_ok=True,  # deterministic avx_val_<tag>/ dir, never <name>2 (BUG-002)
        **EVAL_SETTINGS,
    )
    box = m.box
    names = m.names if hasattr(m, "names") else yolo.names
    per_class = []
    for i, c in enumerate(box.ap_class_index):
        c = int(c)
        per_class.append(
            {
                "class_id": c,
                "class_name": names.get(c, str(c)) if isinstance(names, dict) else str(c),
                "precision": _f(box.p[i]),
                "recall": _f(box.r[i]),
                "f1": _f(box.f1[i]),
                "ap50": _f(box.ap50[i]),
                "ap75": _f(box.all_ap[i, 5]),
                "ap50_95": _f(box.ap[i]),
            }
        )
    f1s = [pc["f1"] for pc in per_class if pc["f1"] is not None]
    out: dict[str, Any] = {
        "split": split,
        "weights": str(weights),
        "weights_sha256": sha256_file(weights),
        "data_yaml": str(data),
        "eval_settings": {**EVAL_SETTINGS, "batch": batch if is_pt else 1},
        "metrics": {
            "map50_95": _f(box.map),
            "map50": _f(box.map50),
            "map75": _f(box.map75),
            "precision": _f(box.mp),
            "recall": _f(box.mr),
            "f1_mean_over_classes": _f(sum(f1s) / len(f1s)) if f1s else None,
        },
        "per_class": per_class,
        "speed_ms_per_image": {k: _f(v) for k, v in (m.speed or {}).items()},
        "model_info": {"params": params, "gflops_640": _f(gflops), "note": "unfused model, Ultralytics get_num_params/get_flops (thop @640)"},
        "save_dir": str(m.save_dir),
        "git": git_info(),
        "env": env_info(),
    }
    pred_json = Path(m.save_dir) / "predictions.json"
    if coco_gt and Path(coco_gt).exists() and pred_json.exists():
        out["coco"] = coco_size_metrics(pred_json, Path(coco_gt))
    else:
        out["coco"] = {"error": "not measured (missing GT json or predictions.json)"}
    return out
