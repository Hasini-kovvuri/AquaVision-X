"""ONNX op-allowlist checker (DEC-004; policy: docs/research/architecture_research.md#onnx-policy).

Library + CLI:

    python scripts/onnx_policy.py runs/onnx/v1.onnx [--baseline-ops runs/onnx/v0_ops.json] [--report out.json]

Verdict:
  * FAIL   (exit 1): a forbidden op (DFT, STFT, DeformConv, GridSample, flash-attn ...), or any
             node in a non-default domain (custom op).
  * REVIEW (exit 2): an op outside the allowlist and outside the V0 baseline op set
             (needs Research review before acceptance).
  * PASS   (exit 0): everything else.
Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

ALLOWLIST = {
    "Conv", "BatchNormalization", "Relu", "Sigmoid", "Mul", "Add", "Sub", "Div", "Abs", "Sqrt", "Pow",
    "AveragePool", "MaxPool", "GlobalAveragePool", "ReduceMean", "ReduceMax", "Softmax", "Concat",
    "Split", "Slice", "Gather", "Reshape", "Transpose", "Resize", "MatMul", "Constant", "Shape",
    "Unsqueeze", "Squeeze", "Cast", "Expand", "Where", "Equal", "ConstantOfShape", "Range", "Clip",
}
FORBIDDEN = {"DFT", "STFT", "DeformConv", "GridSample", "FlashAttention", "MultiHeadAttention"}
FORBIDDEN_SUBSTRINGS = ("flash", "deform", "fft")
DEFAULT_DOMAINS = {"", "ai.onnx"}


def collect_ops(model_path: str | Path) -> dict[str, Any]:
    """Return op counts and non-default-domain nodes (walks subgraphs too)."""
    import onnx

    model = onnx.load(str(model_path))
    onnx.checker.check_model(model)
    ops: Counter = Counter()
    custom: list[str] = []

    def walk(graph):
        for node in graph.node:
            ops[node.op_type] += 1
            if node.domain not in DEFAULT_DOMAINS:
                custom.append(f"{node.domain}::{node.op_type}")
            for attr in node.attribute:
                if attr.g is not None and len(attr.g.node):
                    walk(attr.g)
                for g in attr.graphs:
                    walk(g)

    walk(model.graph)
    opset = {imp.domain or "ai.onnx": imp.version for imp in model.opset_import}
    return {"ops": dict(sorted(ops.items())), "custom_domain_nodes": sorted(set(custom)), "opset_import": opset}


def check(model_path: str | Path, baseline_ops: set[str] | None = None) -> dict[str, Any]:
    info = collect_ops(model_path)
    op_set = set(info["ops"])
    forbidden = sorted(
        o for o in op_set if o in FORBIDDEN or any(s in o.lower() for s in FORBIDDEN_SUBSTRINGS)
    )
    baseline_ops = baseline_ops or set()
    review = sorted(op_set - ALLOWLIST - baseline_ops - set(forbidden))
    if forbidden or info["custom_domain_nodes"]:
        verdict = "FAIL"
    elif review:
        verdict = "REVIEW"
    else:
        verdict = "PASS"
    return {
        **info,
        "model": str(model_path),
        "file_size_bytes": Path(model_path).stat().st_size,
        "forbidden_ops_found": forbidden,
        "ops_needing_review": review,
        "baseline_ops_used_for_allowance": sorted(baseline_ops),
        "verdict": verdict,
    }


def _main() -> int:
    p = argparse.ArgumentParser(description="Check an ONNX file against the AquaVision-X op allowlist.")
    p.add_argument("onnx")
    p.add_argument("--baseline-ops", default=None, help="JSON report of the V0 export (its ops are allowed)")
    p.add_argument("--report", default=None)
    a = p.parse_args()
    base = None
    if a.baseline_ops:
        base = set(json.loads(Path(a.baseline_ops).read_text(encoding="utf-8"))["ops"])
    rep = check(a.onnx, base)
    text = json.dumps(rep, indent=2)
    print(text)
    if a.report:
        Path(a.report).write_text(text, encoding="utf-8")
    return {"PASS": 0, "FAIL": 1, "REVIEW": 2}[rep["verdict"]]


if __name__ == "__main__":
    raise SystemExit(_main())
