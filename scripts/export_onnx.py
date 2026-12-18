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
1 FAIL (forbidden op or parity rule violated), 2 REVIEW.

Parity (FIX-008 part 1, BUG-008 / MSG-043): the pass/fail reference is the BN-fused float model
that the Ultralytics exporter actually exports (``deepcopy -> eval -> float -> fuse``, mirroring
``third_party/yolov13/ultralytics/engine/exporter.py:312-317``), compared with ONNX Runtime on the
seed-``--seed`` uniform input. ``fold_drift`` (unfused vs fused) and ``ort_vs_unfused`` are logged as
information only. Each comparison is reported separately for the box channels (first 4 of the raw
1x(4+nc)xN Detect output) and the class channels. The active rule is a module constant per input kind
(``YAML_PARITY_RULE`` / ``PT_PARITY_RULE``); there is deliberately no CLI option to loosen it.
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

# Parity rules: an element violates a rule iff |delta| > atol + rtol * |ref| (rtol = 0 -> plain absolute).
PARITY_RULES: dict[str, dict[str, float]] = {
    "abs_1e-3": {"rtol": 0.0, "atol": 1e-3},  # REC-002 V0-AC4 / REC-003 AC-8 (untrained YAML graphs)
    "allclose_rtol1e-3_atol1e-5": {"rtol": 1e-3, "atol": 1e-5},  # MSG-043 Option 1; DEC-018 (REC-006 V4-AC2 amended)
}
# (rule key, spec label). YAML graphs (non-trivial random weights): unchanged spec number.
YAML_PARITY_RULE = ("abs_1e-3", "V0-AC4/AC-8")
# Trained checkpoints: DEC-018 (agent decision, needs user review) amends REC-006 V4-AC2 to MSG-043 Option 1.
# If the user rejects DEC-018, only this constant changes.
PT_PARITY_RULE = ("allclose_rtol1e-3_atol1e-5", "V4-AC2 as amended by DEC-018 (agent decision, needs user review)")
N_BOX_CHANNELS = 4  # raw Detect output is 1 x (4 + nc) x N: 4 box channels (pixels), then nc class scores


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


def compare(ref: np.ndarray, other: np.ndarray, rule: str) -> dict:
    """Compare two raw Detect outputs (1 x (4+nc) x N) per channel group under ``rule``.

    Returns {"box": {...}, "cls": {...}, "all_max_abs": float, "n_elements_violating": int}, where each
    group holds max_abs, max_rel (= max |delta| / max(|ref|, 1e-6)), ref_magnitude_at_max_abs and
    n_elements_violating (|delta| > atol + rtol * |ref|). A shape mismatch reports inf / all violating.
    """
    tol = PARITY_RULES[rule]
    if ref.shape != other.shape:
        inf = float("inf")
        grp = {"max_abs": inf, "max_rel": inf, "ref_magnitude_at_max_abs": None, "n_elements_violating": -1}
        return {"box": dict(grp), "cls": dict(grp), "all_max_abs": inf, "n_elements_violating": -1,
                "shape_mismatch": [list(ref.shape), list(other.shape)]}
    ref64, oth64 = ref.astype(np.float64), other.astype(np.float64)
    out: dict = {}
    total = 0
    for name, sl in (("box", slice(0, N_BOX_CHANNELS)), ("cls", slice(N_BOX_CHANNELS, None))):
        r, o = ref64[:, sl], oth64[:, sl]  # channel axis is dim 1
        d = np.abs(o - r)
        if d.size == 0:
            out[name] = {"max_abs": 0.0, "max_rel": 0.0, "ref_magnitude_at_max_abs": None, "n_elements_violating": 0}
            continue
        i = int(np.argmax(d))
        nviol = int((d > tol["atol"] + tol["rtol"] * np.abs(r)).sum())
        total += nviol
        out[name] = {
            "max_abs": float(d.flat[i]),
            "max_rel": float((d / np.maximum(np.abs(r), 1e-6)).max()),
            "ref_magnitude_at_max_abs": float(abs(r.flat[i])),
            "n_elements_violating": nviol,
        }
    out["all_max_abs"] = max(out["box"]["max_abs"], out["cls"]["max_abs"])
    out["n_elements_violating"] = total
    return out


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

    # Parity (FIX-008 part 1). Reference = what the exporter exports: deepcopy -> eval -> float -> fuse
    # (exporter.py:312-317). The unfused model is kept for the information-only comparisons.
    import copy

    import onnxruntime as ort

    is_pt = not a.model.endswith((".yaml", ".yml"))
    rule, rule_label = PT_PARITY_RULE if is_pt else YAML_PARITY_RULE
    rng = np.random.default_rng(a.seed)
    x = rng.random((1, 3, a.imgsz, a.imgsz), dtype=np.float32)
    unfused = yolo.model.float().cpu().eval()
    fused = copy.deepcopy(unfused).eval().float().fuse()

    def _raw(m: torch.nn.Module) -> np.ndarray:
        with torch.no_grad():
            y = m(torch.from_numpy(x))
        return (y[0] if isinstance(y, (list, tuple)) else y).numpy()

    y_unfused, y_fused = _raw(unfused), _raw(fused)
    sess = ort.InferenceSession(str(out), providers=["CPUExecutionProvider"])
    y_ort = sess.run(None, {sess.get_inputs()[0].name: x})[0]
    ort_vs_fused = compare(y_fused, y_ort, rule)
    fold_drift = compare(y_unfused, y_fused, rule)
    ort_vs_unfused = compare(y_unfused, y_ort, rule)
    for info in (fold_drift, ort_vs_unfused):  # information only: no verdict attached
        info["note"] = "information only, not used for pass/fail"
    passed = ort_vs_fused["n_elements_violating"] == 0
    rep["parity"] = {
        "input": f"uniform[0,1) random, seed {a.seed}, 1x3x{a.imgsz}x{a.imgsz}",
        "rule": f"{rule} ({rule_label})",
        "tolerance": PARITY_RULES[rule],
        "reference": "BN-fused float PyTorch model (deepcopy -> eval -> float -> fuse, as exporter.py:312-317)",
        "torch_shape": list(y_fused.shape),
        "onnx_shape": list(y_ort.shape),
        "max_abs_diff": ort_vs_fused["all_max_abs"],  # ORT vs fused reference, all channels
        "pass": passed,
        "ort_vs_fused": ort_vs_fused,
        "fold_drift": fold_drift,
        "ort_vs_unfused": ort_vs_unfused,
        "note": ("pass/fail = ORT vs the BN-fused PyTorch model under 'rule' (violation iff |delta| > atol + "
                 "rtol*|ref|), on the raw Detect output (box channels in pixels, then class scores). "
                 "fold_drift (unfused vs fused PyTorch) and ort_vs_unfused are information only; sub-pixel "
                 "box differences of ~1e-4 relative are float32 rounding from BN folding and ORT kernels."),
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
