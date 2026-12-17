"""Export a model (YAML or .pt) to ONNX, check the op allowlist, and check ORT parity.

REC-002 item 2 / REC-003 AC-8 / REC-006. Fixed settings: opset 17, static 1x3xHxW with
H = W = imgsz (multiple of 32; default 640), simplify on (onnxslim), CPU, FP32,
flash-attn disabled (by ``import models``).

Examples (repo root):

    # V0 reference export (its op set becomes the allowance for later versions)
    python scripts/export_onnx.py --model configs/baseline_yolov13n.yaml --out runs/onnx/v0.onnx --is-baseline
    # V1 with NON-TRIVIAL weights (lam = 0.1, random selection convs) so modules are not pass-through
    python scripts/export_onnx.py --model configs/aquavision_v1_lacfm_dc.yaml --out runs/onnx/v1.onnx \
        --nontrivial --baseline-ops runs/onnx/v0.onnx.report.json
    # trained checkpoint
    python scripts/export_onnx.py --model runs/train/v1_lacfm_dc_s0/weights/last.pt --out runs/onnx/v1_s0.onnx \
        --baseline-ops runs/onnx/v0.onnx.report.json

Writes ``<out>`` and ``<out>.report.json`` (ops, verdict, parity, size). Exit code: 0 PASS,
1 FAIL (forbidden op or parity above tolerance), 2 REVIEW.
Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import torch

import models  # noqa: F401  (registers AVX modules, disables flash-attn)
from models.modules import AVX_GATED_MODULE_TYPES, LACFM_DC
from onnx_policy import check
from training.env_info import env_info, git_info

PARITY_TOL_MODEL = 1e-3  # REC-002 V0-AC4 / REC-003 AC-8 (model level)


def make_nontrivial(model: torch.nn.Module, lam: float = 0.1, seed: int = 0) -> list[str]:
    """Set every AVX gate to ``lam`` and randomise selection/gate convs (export/parity tests only)."""
    g = torch.Generator().manual_seed(seed)
    changed = []
    for name, mod in model.named_modules():
        if isinstance(mod, AVX_GATED_MODULE_TYPES):
            with torch.no_grad():
                mod.lam.fill_(lam)
                conv = mod.select if isinstance(mod, LACFM_DC) else mod.gate_conv
                conv.weight.copy_(torch.randn(conv.weight.shape, generator=g) * 0.1)
                conv.bias.copy_(torch.randn(conv.bias.shape, generator=g) * 0.1)
            changed.append(name)
    return changed


def main() -> int:
    p = argparse.ArgumentParser(description="ONNX export + allowlist + ORT parity for AquaVision-X")
    p.add_argument("--model", required=True, help="model YAML or .pt checkpoint")
    p.add_argument("--out", required=True, help="output .onnx path")
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--opset", type=int, default=17)
    p.add_argument("--nc", type=int, default=10)
    p.add_argument("--nontrivial", action="store_true", help="lam=0.1 + random selection/gate convs (YAML models)")
    p.add_argument("--baseline-ops", default=None, help="report JSON of the V0 export")
    p.add_argument("--is-baseline", action="store_true", help="this is V0: record its ops; only forbidden ops fail")
    p.add_argument("--no-simplify", action="store_true")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()

    if a.imgsz % 32:
        raise SystemExit("--imgsz must be a multiple of 32")
    from ultralytics import YOLO

    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    yolo = YOLO(a.model)
    if a.model.endswith((".yaml", ".yml")) and yolo.model.yaml.get("nc") != a.nc:
        raise SystemExit(f"YAML nc {yolo.model.yaml.get('nc')} != --nc {a.nc}")
    changed = make_nontrivial(yolo.model, seed=a.seed) if a.nontrivial else []
    # Ultralytics writes <pt_path stem>.onnx: point it at the requested output location.
    yolo.model.pt_path = str(out.with_suffix(".pt"))
    yolo.model.eval()

    exported = yolo.export(
        format="onnx", opset=a.opset, imgsz=a.imgsz, dynamic=False, simplify=not a.no_simplify,
        half=False, device="cpu", batch=1,
    )
    exported = Path(exported)
    if exported.resolve() != out:
        shutil.move(str(exported), str(out))

    # Allowlist
    base = None
    if a.baseline_ops:
        base = set(json.loads(Path(a.baseline_ops).read_text(encoding="utf-8"))["ops"])
    rep = check(out, base)
    if a.is_baseline and rep["verdict"] == "REVIEW":
        rep["verdict"] = "PASS"
        rep["note"] = "baseline export: ops outside the static allowlist are recorded as V0 ops (policy)"

    # Parity: PyTorch eval (unfused copy) vs ONNX Runtime CPU on a fixed random input in [0, 1]
    import onnxruntime as ort

    rng = np.random.default_rng(a.seed)
    x = rng.random((1, 3, a.imgsz, a.imgsz), dtype=np.float32)
    model = yolo.model.float().cpu().eval()
    with torch.no_grad():
        y_pt = model(torch.from_numpy(x))
    y_pt = (y_pt[0] if isinstance(y_pt, (list, tuple)) else y_pt).numpy()
    sess = ort.InferenceSession(str(out), providers=["CPUExecutionProvider"])
    y_ort = sess.run(None, {sess.get_inputs()[0].name: x})[0]
    if y_pt.shape != y_ort.shape:
        diff = float("inf")
    else:
        diff = float(np.abs(y_pt - y_ort).max())
    rep["parity"] = {
        "input": f"uniform[0,1) random, seed {a.seed}, 1x3x{a.imgsz}x{a.imgsz}",
        "torch_shape": list(y_pt.shape),
        "onnx_shape": list(y_ort.shape),
        "max_abs_diff": diff,
        "tolerance": PARITY_TOL_MODEL,
        "pass": diff <= PARITY_TOL_MODEL,
        "note": "raw Detect output (boxes in pixels, class scores); PyTorch reference is unfused, ONNX is fused",
    }
    rep["export"] = {"source": a.model, "opset": a.opset, "imgsz": a.imgsz, "simplify": not a.no_simplify,
                     "nontrivial_modules": changed}
    rep["git"] = git_info()
    rep["env"] = env_info()
    if not rep["parity"]["pass"] and rep["verdict"] != "FAIL":
        rep["verdict"] = "FAIL"
    report_path = Path(str(out) + ".report.json")
    report_path.write_text(json.dumps(rep, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("verdict", "forbidden_ops_found", "ops_needing_review", "parity")}, indent=2))
    print(f"report: {report_path}")
    return {"PASS": 0, "FAIL": 1, "REVIEW": 2}[rep["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
