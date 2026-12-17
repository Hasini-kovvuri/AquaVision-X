"""Pretrained-weight remapper with an explicit old -> new layer-index map (REC-002 item 1).

Why: every AVX YAML inserts layers, so YAML indices shift. Ultralytics' default transfer
(``intersect_dicts`` by key name and shape) would then silently skip, or worse
mis-assign, pretrained tensors. This remapper renames ``model.<old>.*`` keys to
``model.<new>.*`` with an explicit map and **fails loudly** if anything is unaccounted for.

Index maps live in each model YAML under the top-level key ``avx_remap`` (ignored by the
Ultralytics parser):

    avx_remap:
      baseline_yolov13n:          # source layout name (COCO yolov13n.pt uses this layout)
        - [0, 8, 1]               # old 0..8   -> new old+1
        - [9, 32, 5]              # old 9..32  -> new old+5

Checks (all must hold, else ``RemapError``):
  * every source layer index is mapped, and the mapped target layer has the same type name;
  * every source tensor lands on an existing target key with the same shape, except the
    nc-dependent tensors of the Detect classification branch (DEC-005, fixes BUG-001; see below);
  * every target layer that is not an image of the map is an AVX module (so no stock layer
    is left at random init), and every target tensor in a mapped layer is filled, except the
    skipped nc-dependent keys;
  * after ``load_state_dict`` every transferred tensor is bit-identical in the target.

nc-dependent skip (DEC-005, FIX-001 for BUG-001). Upstream ``Detect`` (head.py:42) sets the cls-branch
width ``c3 = max(ch[0], min(nc, 100))``: 80 for COCO (nc = 80) but 64 for RUOD (nc = 10). So
``cv3.<i>.0.1.*`` (Conv x->c3), ``cv3.<i>.1.*`` (DWConv c3 + Conv c3->c3) and ``cv3.<i>.2.*``
(Conv2d c3->nc) change shape with nc; only ``cv3.<i>.0.0.*`` (DWConv on ch[i]) does not.
A source tensor is skipped (left at the target's fresh init) only if ALL hold:
  * its shape differs from the target's;
  * it is in the target ``Detect`` layer and matches ``_NC_DEPENDENT_RE`` (the keys above);
  * source and target ``Detect.nc`` differ.
Everything with a matching shape is loaded, including shape-matching tensors inside the cv3
branch (e.g. ``cv3.<i>.0.0.*`` and the scalar BN ``num_batches_tracked``). With equal nc (V0 -> V1,
V1 -> V2, or nc = 80) no skip is allowed and every tensor must transfer. Loaded and skipped
counts and the skipped keys are logged to the console and returned in the report.

Status: written, not executed (RISK-006).

CLI self-test (V0-AC6 / AC-3), run from the repo root::

    python -m models.weight_remap --src weights/yolov13n.pt --cfg configs/baseline_yolov13n.yaml --layout baseline_yolov13n
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn

import models  # noqa: F401  (registers AVX modules)
from models.modules import AVX_MODULE_TYPES

_KEY_RE = re.compile(r"^model\.(\d+)\.(.+)$")
# Detect cls-branch tensors whose shape depends on nc through c3 (head.py:42) or nc itself:
# cv3.<i>.0.1.* (Conv x->c3), cv3.<i>.1.* (DWConv c3, Conv c3->c3), cv3.<i>.2.* (Conv2d c3->nc).
_NC_DEPENDENT_RE = re.compile(r"^cv3\.\d+\.(0\.1|1|2)\.")


class RemapError(RuntimeError):
    """Raised when pretrained weights cannot be transferred completely and unambiguously."""


def build_index_map(segments: list[list[int]]) -> dict[int, int]:
    """Expand ``[[start, end, offset], ...]`` (inclusive) into ``{old: new}``."""
    index_map: dict[int, int] = {}
    for seg in segments:
        if len(seg) != 3:
            raise RemapError(f"bad remap segment {seg!r}; expected [start, end, offset]")
        start, end, offset = (int(v) for v in seg)
        if end < start:
            raise RemapError(f"bad remap segment {seg!r}; end < start")
        for old in range(start, end + 1):
            if old in index_map:
                raise RemapError(f"old index {old} mapped twice")
            index_map[old] = old + offset
    news = list(index_map.values())
    if len(news) != len(set(news)):
        raise RemapError("remap is not injective (two old layers map to one new layer)")
    return index_map


def index_map_from_yaml(model_yaml: dict, source_layout: str) -> dict[int, int]:
    """Read ``avx_remap[source_layout]`` from a model YAML dict."""
    table = (model_yaml or {}).get("avx_remap") or {}
    if source_layout not in table:
        raise RemapError(
            f"model YAML has no avx_remap entry for source layout '{source_layout}'. "
            f"Available: {sorted(table)}"
        )
    return build_index_map(table[source_layout])


def _load_source_model(src: str | Path | nn.Module) -> nn.Module:
    if isinstance(src, nn.Module):
        return src
    from ultralytics.nn.tasks import attempt_load_one_weight

    model, _ = attempt_load_one_weight(str(src))  # FP32, eval, not fused
    return model


def _layer_type(model: nn.Module, i: int) -> str:
    return type(model.model[i]).__name__


def _detect_nc(model: nn.Module) -> int | None:
    """``nc`` of the model's last layer if it is a Detect head, else None."""
    head = model.model[-1]
    return int(head.nc) if type(head).__name__ == "Detect" and hasattr(head, "nc") else None


def load_remapped(
    dst: nn.Module,
    src: str | Path | nn.Module,
    source_layout: str | None = None,
    index_map: dict[int, int] | None = None,
    verbose: bool = True,
) -> dict[str, Any]:
    """Transfer all source tensors into ``dst`` via the index map. Returns a report dict.

    Args:
        dst: target ``DetectionModel`` (built from an AVX or baseline YAML).
        src: path to a ``.pt`` checkpoint or a source ``DetectionModel``.
        source_layout: key into ``dst.yaml['avx_remap']`` (ignored if ``index_map`` given).
        index_map: explicit ``{old: new}`` map.
        verbose: log the loaded/skipped summary (and the skipped keys) to the console.
    """
    if index_map is None:
        if source_layout is None:
            raise RemapError("give source_layout or index_map")
        index_map = index_map_from_yaml(getattr(dst, "yaml", {}), source_layout)
    src_model = _load_source_model(src)
    src_sd = src_model.float().state_dict()
    dst_sd = dst.state_dict()
    n_src_layers, n_dst_layers = len(src_model.model), len(dst.model)
    src_nc, dst_nc = _detect_nc(src_model), _detect_nc(dst)
    nc_differs = src_nc is not None and dst_nc is not None and src_nc != dst_nc

    errors: list[str] = []
    # 1) layer coverage and type correspondence
    for old in range(n_src_layers):
        if old not in index_map:
            errors.append(f"source layer {old} ({_layer_type(src_model, old)}) is not in the index map")
            continue
        new = index_map[old]
        if not 0 <= new < n_dst_layers:
            errors.append(f"source layer {old} maps to {new}, outside target (0..{n_dst_layers - 1})")
            continue
        ts, td = _layer_type(src_model, old), _layer_type(dst, new)
        if ts != td:
            errors.append(f"type mismatch: source {old} {ts} -> target {new} {td}")
    image = {index_map[o] for o in range(n_src_layers) if o in index_map}
    avx_names = {t.__name__ for t in AVX_MODULE_TYPES}
    for new in range(n_dst_layers):
        if new not in image and _layer_type(dst, new) not in avx_names:
            errors.append(f"target layer {new} ({_layer_type(dst, new)}) receives no weights and is not an AVX module")

    # 2) tensor transfer
    new_sd: dict[str, torch.Tensor] = {}
    skipped_nc: list[str] = []
    for key, val in src_sd.items():
        m = _KEY_RE.match(key)
        if not m:
            errors.append(f"unexpected source key {key}")
            continue
        old, rest = int(m.group(1)), m.group(2)
        if old not in index_map:
            continue  # already reported above
        new_key = f"model.{index_map[old]}.{rest}"
        if new_key not in dst_sd:
            errors.append(f"{key} -> {new_key}: target key missing")
            continue
        if dst_sd[new_key].shape != val.shape:
            if (
                nc_differs
                and _NC_DEPENDENT_RE.match(rest)
                and _layer_type(dst, index_map[old]) == "Detect"
                and index_map[old] == n_dst_layers - 1
            ):
                skipped_nc.append(new_key)
                continue
            errors.append(
                f"{key} -> {new_key}: shape {tuple(val.shape)} vs {tuple(dst_sd[new_key].shape)}"
                f" (source nc={src_nc}, target nc={dst_nc})"
            )
            continue
        new_sd[new_key] = val

    # 3) target keys in mapped layers that stay unfilled (other than nc-dependent ones)
    unfilled = []
    for key in dst_sd:
        m = _KEY_RE.match(key)
        if m and int(m.group(1)) in image and key not in new_sd and key not in skipped_nc:
            unfilled.append(key)
    if unfilled:
        errors.append(f"{len(unfilled)} target tensors in mapped layers were not filled, e.g. {unfilled[:5]}")

    if errors:
        raise RemapError("weight remap failed:\n  " + "\n  ".join(errors))

    missing, unexpected = dst.load_state_dict(new_sd, strict=False)
    if unexpected:
        raise RemapError(f"unexpected keys on load: {unexpected[:5]}")

    # 4) bit-identity check after loading
    after = dst.state_dict()
    not_identical = [k for k, v in new_sd.items() if not torch.equal(after[k].to(v.device, v.dtype), v)]
    if not_identical:
        raise RemapError(f"{len(not_identical)} tensors not bit-identical after load, e.g. {not_identical[:5]}")

    avx_layers = sorted(set(range(n_dst_layers)) - image)
    if verbose:
        from ultralytics.utils import LOGGER

        LOGGER.info(
            f"AVX remap: loaded {len(new_sd)}/{len(src_sd)} source tensors, skipped {len(skipped_nc)} "
            f"nc-dependent Detect cls-branch tensors (source nc={src_nc}, target nc={dst_nc}; left at fresh init)"
        )
        if skipped_nc:
            LOGGER.info("AVX remap: skipped keys: " + ", ".join(skipped_nc))
    return {
        "source_layers": n_src_layers,
        "target_layers": n_dst_layers,
        "source_nc": src_nc,
        "target_nc": dst_nc,
        "source_tensors": len(src_sd),
        "transferred_tensors": len(new_sd),
        "loaded_tensors": len(new_sd),
        "skipped_tensors": len(skipped_nc),
        "skipped_nc_dependent": skipped_nc,
        "target_tensors": len(dst_sd),
        "target_tensors_left_at_init": len(missing),
        "avx_layers_left_at_init": {i: _layer_type(dst, i) for i in avx_layers},
        "index_map": {str(k): v for k, v in sorted(index_map.items())},
    }


def _main() -> None:
    p = argparse.ArgumentParser(description="Remap pretrained YOLOv13n weights into an AVX model and report.")
    p.add_argument("--src", required=True, help="source checkpoint, e.g. weights/yolov13n.pt")
    p.add_argument("--cfg", required=True, help="target model YAML, e.g. configs/aquavision_v1_lacfm_dc.yaml")
    p.add_argument("--layout", default="baseline_yolov13n", help="source layout key in the target avx_remap")
    p.add_argument("--nc", type=int, default=10)
    p.add_argument("--report", default=None, help="optional JSON report path")
    a = p.parse_args()
    from ultralytics.nn.tasks import DetectionModel

    dst = DetectionModel(a.cfg, nc=a.nc, verbose=False)
    rep = load_remapped(dst, a.src, source_layout=a.layout)
    text = json.dumps(rep, indent=2)
    print(text)
    if a.report:
        Path(a.report).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    _main()
