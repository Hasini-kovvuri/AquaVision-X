"""Shared fixtures for the AquaVision-X L1/L2 test suite (Testing agent, TR-001).

Rules (CLAUDE.md, testing agent §3/§8):
  * synthetic tensors and synthetic images only; no RUOD data, never the test split;
  * CPU only; ``import models`` happens before any model is built (registers AVX modules,
    disables flash-attn, sets YOLO_AUTOINSTALL=False);
  * markers: ``l1`` (unit) and ``l2`` (graph). Run a level with ``-m l1`` / ``-m l2``.
"""

from __future__ import annotations

import os
import sys
from copy import deepcopy
from pathlib import Path

import pytest
import torch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
SCRIPTS = REPO_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

os.environ.setdefault("YOLO_AUTOINSTALL", "False")
import models  # noqa: E402,F401  (must precede any model build)

COCO_WEIGHTS = REPO_ROOT / "weights" / "yolov13n.pt"
CFG = REPO_ROOT / "configs"
MODEL_CONFIGS = {
    "V0": CFG / "baseline_yolov13n.yaml",
    "V1": CFG / "aquavision_v1_lacfm_dc.yaml",
    "V1u": CFG / "aquavision_v1u_lacfm_dc_uncond.yaml",
    "V2": CFG / "aquavision_v2_dcep.yaml",
    "V2u": CFG / "aquavision_v2u_dcep_uncond.yaml",
    "V2c": CFG / "aquavision_v2c_v0base_dcep.yaml",
    "V2cu": CFG / "aquavision_v2cu_v0base_dcep_uncond.yaml",
    "V4": CFG / "aquavision_v4_final.yaml",
}
NC = 10

torch.set_num_threads(min(8, os.cpu_count() or 1))


def pytest_configure(config):
    config.addinivalue_line("markers", "l1: L1 unit tests (module level)")
    config.addinivalue_line("markers", "l2: L2 graph tests (full model from config)")
    config.addinivalue_line("markers", "slow: tests that take more than ~20 s on CPU")
    config.addinivalue_line(
        "markers",
        "l3: L3 end-to-end smoke tests (real training subprocess on the quick sample); "
        "skipped unless --run-l3 is given",
    )


def pytest_addoption(parser):
    parser.addoption(
        "--run-l3",
        action="store_true",
        default=False,
        help="run L3 end-to-end smoke tests (tests marked l3; several minutes on CPU, writes runs/smoke/)",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-l3"):
        return
    skip = pytest.mark.skip(reason="L3 end-to-end test: pass --run-l3 to run (DEC-020 rejection, TR-007)")
    for item in items:
        if "l3" in item.keywords:
            item.add_marker(skip)


def build_model(name_or_path, nc: int = NC, seed: int = 0):
    """Build a DetectionModel from a config name in MODEL_CONFIGS (or a path), CPU, FP32, seeded."""
    from ultralytics.nn.tasks import DetectionModel

    path = MODEL_CONFIGS.get(name_or_path, name_or_path)
    torch.manual_seed(seed)
    return DetectionModel(str(path), nc=nc, verbose=False)


_MODEL_CACHE: dict = {}


@pytest.fixture(scope="session")
def model_factory():
    """Session cache of freshly built (seed 0) models; tests get a deepcopy so they can mutate it."""

    def get(name):
        if name not in _MODEL_CACHE:
            _MODEL_CACHE[name] = build_model(name)
        return deepcopy(_MODEL_CACHE[name])

    return get


def default_hyp():
    """Ultralytics default hyperparameters as an IterableSimpleNamespace (box/cls/dfl gains)."""
    from ultralytics.cfg import get_cfg
    from ultralytics.utils import DEFAULT_CFG

    return get_cfg(DEFAULT_CFG)


def synthetic_batch(batch_size: int = 2, imgsz: int = 128, n_per_image: int = 3, nc: int = NC, seed: int = 0,
                    classes=None):
    """A synthetic Ultralytics detection batch: image in [0, 1], normalised xywh boxes."""
    g = torch.Generator().manual_seed(seed)
    img = torch.rand(batch_size, 3, imgsz, imgsz, generator=g)
    bidx, cls, boxes = [], [], []
    for b in range(batch_size):
        for j in range(n_per_image):
            bidx.append(b)
            c = classes[(b * n_per_image + j) % len(classes)] if classes is not None else int(
                torch.randint(0, nc, (1,), generator=g))
            cls.append(c)
            cxcy = 0.25 + 0.5 * torch.rand(2, generator=g)
            wh = 0.1 + 0.3 * torch.rand(2, generator=g)
            boxes.append(torch.cat([cxcy, wh]))
    return {
        "img": img,
        "batch_idx": torch.tensor(bidx, dtype=torch.float32),
        "cls": torch.tensor(cls, dtype=torch.float32).view(-1, 1),
        "bboxes": torch.stack(boxes) if boxes else torch.zeros(0, 4),
    }
