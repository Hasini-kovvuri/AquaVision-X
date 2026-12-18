"""ONNX parity discrimination check (Testing agent; MSG-043 §6.3, BUG-008 / FIX-008, DEC-018).

Shows that the parity rules in ``scripts/export_onnx.py`` still detect real export errors. It takes an
exported ONNX and its PyTorch model, corrupts ONE Detect box-branch Conv initializer in the ONNX
(``model.<D>.cv2.<scale>.2.weight``, the final 1x1 conv that produces the 4*reg_max DFL logits), and
requires that ORT-vs-fused-PyTorch then FAILS under BOTH rules:
  * ``abs_1e-3``                     (YAML rule, REC-002 V0-AC4 / REC-003 AC-8)
  * ``allclose_rtol1e-3_atol1e-5``   (trained-checkpoint rule, REC-006 V4-AC2 as amended by DEC-018)
Mutations: ``scale`` (weight x 1.01) and ``swap`` (swap output channels 0 and reg_max of weight AND bias,
i.e. a bin of the left-side distance with a bin of the top-side distance). The unmodified ONNX is the
positive control: it must PASS the rule that export_onnx.py applies to that kind of input.

The reference, input and comparison are exactly those of export_onnx.py (fused deepcopy, seed-0 uniform
input, ``export_onnx.compare``). The library functions are reused by tests/test_onnx_discrimination.py (L2).

CLI (checkpoint ONNXs already exported by tests/l3/run_onnx_all.sh), from Git Bash:
    bash scripts/wsl.sh python tests/l3/onnx_discrimination.py \
        --model runs/smoke/v0_baseline_s0/weights/last.pt --onnx runs/onnx_tr003/ckpt_v0_baseline.onnx \
        --json runs/onnx_tr003/discrimination_ckpt_v0_baseline.json
Exit 0 iff the control passes its active rule and every mutation fails both rules.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
for p in (REPO, REPO / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import models  # noqa: E402,F401  (registers AVX modules before any model build)
import onnx  # noqa: E402
import torch  # noqa: E402
from onnx import numpy_helper  # noqa: E402

import export_onnx as eo  # noqa: E402  (compare, PARITY_RULES, YAML_PARITY_RULE, PT_PARITY_RULE)

RULES = ("abs_1e-3", "allclose_rtol1e-3_atol1e-5")
BOX_W = re.compile(r"^model\.(\d+)\.cv2\.(\d+)\.2\.weight$")


def box_head_initializers(m: onnx.ModelProto) -> list[str]:
    """Names of the Detect box-branch final conv weights that are consumed by a Conv node."""
    conv_inputs = {i for n in m.graph.node if n.op_type == "Conv" for i in n.input}
    names = [i.name for i in m.graph.initializer if BOX_W.match(i.name) and i.name in conv_inputs]
    return sorted(names, key=lambda s: int(BOX_W.match(s).group(2)))


def mutate(src: Path, dst: Path, kind: str, scale_index: int = 0) -> dict:
    m = onnx.load(str(src))
    names = box_head_initializers(m)
    if not names:
        raise RuntimeError(f"no Detect box-branch conv initializer (model.<D>.cv2.<i>.2.weight) in {src}")
    wname = names[scale_index]
    bname = wname[: -len("weight")] + "bias"
    inits = {i.name: i for i in m.graph.initializer}
    w = numpy_helper.to_array(inits[wname]).copy()
    info = {"kind": kind, "initializer": wname, "shape": list(w.shape)}
    if kind == "scale":
        w = (w * np.float32(1.01)).astype(w.dtype)
        info["factor"] = 1.01
    elif kind == "swap":
        reg_max = w.shape[0] // 4
        a, b = 0, reg_max
        w[[a, b]] = w[[b, a]]
        info["channels_swapped"] = [a, b]
        info["weight_rows_identical_before_swap"] = bool(np.array_equal(w[a], w[b]))
        if bname in inits:
            bias = numpy_helper.to_array(inits[bname]).copy()
            bias[[a, b]] = bias[[b, a]]
            inits[bname].CopyFrom(numpy_helper.from_array(bias, bname))
            info["bias_swapped"] = bname
    else:
        raise ValueError(kind)
    inits[wname].CopyFrom(numpy_helper.from_array(w, wname))
    onnx.save(m, str(dst))
    return info


def reference_input(imgsz: int, seed: int = 0) -> np.ndarray:
    return np.random.default_rng(seed).random((1, 3, imgsz, imgsz), dtype=np.float32)


def fused_reference(model: torch.nn.Module, x: np.ndarray) -> np.ndarray:
    """Same reference as export_onnx.py: deepcopy -> eval -> float -> fuse, raw Detect output."""
    fused = copy.deepcopy(model.float().cpu().eval()).eval().float().fuse()
    with torch.no_grad():
        y = fused(torch.from_numpy(x))
    return (y[0] if isinstance(y, (list, tuple)) else y).numpy()


def ort_output(path: Path, x: np.ndarray) -> np.ndarray:
    import onnxruntime as ort

    s = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return s.run(None, {s.get_inputs()[0].name: x})[0]


def judge(ref: np.ndarray, y: np.ndarray) -> dict:
    out = {}
    for rule in RULES:
        c = eo.compare(ref, y, rule)
        out[rule] = {"n_elements_violating": c["n_elements_violating"], "pass": c["n_elements_violating"] == 0,
                     "box_max_abs": c["box"]["max_abs"], "box_max_rel": c["box"]["max_rel"],
                     "cls_max_abs": c["cls"]["max_abs"]}
    return out


def run(model: torch.nn.Module, onnx_path: Path, workdir: Path, active_rule: str, imgsz: int, seed: int = 0) -> dict:
    """Control + 2 mutations. ``ok`` iff control passes ``active_rule`` and each mutation fails both rules."""
    x = reference_input(imgsz, seed)
    ref = fused_reference(model, x)
    res = {"onnx": str(onnx_path), "imgsz": imgsz, "seed": seed, "active_rule_for_control": active_rule,
           "control": judge(ref, ort_output(onnx_path, x)), "mutations": {}}
    ok = res["control"][active_rule]["pass"]
    workdir.mkdir(parents=True, exist_ok=True)
    for kind in ("scale", "swap"):
        dst = workdir / f"{onnx_path.stem}.mut_{kind}.onnx"
        info = mutate(onnx_path, dst, kind)
        info["result"] = judge(ref, ort_output(dst, x))
        info["fails_all_rules"] = all(not r["pass"] for r in info["result"].values())
        res["mutations"][kind] = info
        ok = ok and info["fails_all_rules"]
        dst.unlink()  # our own temporary file
    res["ok"] = bool(ok)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", required=True, help=".pt checkpoint or YAML the ONNX was exported from")
    ap.add_argument("--onnx", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    from ultralytics import YOLO

    if a.model.endswith((".yaml", ".yml")):
        raise SystemExit("YAML sources are covered by tests/test_onnx_discrimination.py (random weights).")
    yolo = YOLO(a.model)
    active = eo.PT_PARITY_RULE[0]
    res = run(yolo.model, Path(a.onnx), Path(a.json).parent / "_discrimination_tmp", active, a.imgsz, a.seed)
    res["model"] = a.model
    Path(a.json).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
