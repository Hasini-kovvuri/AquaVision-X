"""L2: full-model shapes, measured channels, parameter deltas, GFLOPs (V0-AC1/2/3, REC-003/004 AC-1/AC-7).

Measured parameter counts and GFLOPs are also written to runs/tests/model_stats.json so the TR
can cite them (runs/ is git-ignored).
"""

from __future__ import annotations

import json

import pytest
import torch

from conftest import MODEL_CONFIGS, REPO_ROOT
from models.modules import DC_EdgePrior, LACFM_DC

pytestmark = pytest.mark.l2

STATS_FILE = REPO_ROOT / "runs" / "tests" / "model_stats.json"

# config -> layers whose output (C, stride) we measure at 640 (architecture.md §2 / HO-002 §2)
CHANNEL_PROBES = {
    "V0": {4: (128, 8), 6: (128, 16), 8: (256, 32), 9: (128, 16), 23: (64, 8), 27: (128, 16), 31: (256, 32)},
    "V1": {5: (128, 8), 7: (128, 16), 9: (256, 32), 10: (5, 8), 11: (128, 8), 12: (128, 16), 13: (256, 32),
           14: (128, 16), 28: (64, 8), 32: (128, 16), 36: (256, 32)},
    "V2": {10: (5, 8), 37: (64, 8), 38: (128, 16), 36: (256, 32)},
    "V2c": {10: (5, 8), 11: (128, 16), 34: (64, 8), 35: (128, 16), 33: (256, 32)},
}
CHANNEL_PROBES["V1u"] = CHANNEL_PROBES["V1"]
CHANNEL_PROBES["V2u"] = CHANNEL_PROBES["V4"] = CHANNEL_PROBES["V2"]
CHANNEL_PROBES["V2cu"] = CHANNEL_PROBES["V2c"]


def _nparams(m):
    return sum(p.numel() for p in m.parameters())


def _record(key, value):
    STATS_FILE.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(STATS_FILE.read_text()) if STATS_FILE.exists() else {}
    data[key] = value
    STATS_FILE.write_text(json.dumps(data, indent=2, sort_keys=True))


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
@pytest.mark.parametrize("imgsz", [640, 320, 352])
def test_eval_output_shape(model_factory, name, imgsz):
    m = model_factory(name).eval()
    with torch.no_grad():
        y = m(torch.rand(1, 3, imgsz, imgsz))
    out = y[0] if isinstance(y, (list, tuple)) else y
    n_anchors = sum((imgsz // s) ** 2 for s in (8, 16, 32))
    assert out.shape == (1, 4 + 10, n_anchors)
    assert torch.isfinite(out).all()


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_train_mode_raw_outputs_batch2(model_factory, name):
    m = model_factory(name).train()
    y = m(torch.rand(2, 3, 256, 256))
    assert [tuple(t.shape) for t in y] == [(2, 74, 32, 32), (2, 74, 16, 16), (2, 74, 8, 8)]
    assert all(torch.isfinite(t).all() for t in y)


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_measured_channels_at_640(model_factory, name):
    m = model_factory(name).eval()
    seen = {}
    hooks = [m.model[i].register_forward_hook(lambda mod, inp, out, i=i: seen.__setitem__(i, tuple(out.shape)))
             for i in CHANNEL_PROBES[name]]
    with torch.no_grad():
        m(torch.rand(1, 3, 640, 640))
    for h in hooks:
        h.remove()
    for i, (c, s) in CHANNEL_PROBES[name].items():
        assert seen[i] == (1, c, 640 // s, 640 // s), f"layer {i}: {seen[i]} vs C={c} stride={s}"


def test_parameter_counts_and_deltas(model_factory):
    n = {k: _nparams(model_factory(k)) for k in MODEL_CONFIGS}
    _record("params_nc10", n)
    d_v1 = sum(LACFM_DC.expected_params(c) for c in (128, 128, 256))
    d_ep = DC_EdgePrior.expected_params(64) + DC_EdgePrior.expected_params(128)
    assert n["V1"] - n["V0"] == d_v1 == 145_886
    assert n["V1u"] == n["V1"]
    assert n["V2"] - n["V1"] == d_ep == 21_160
    assert n["V2u"] == n["V2"] == n["V4"]
    assert n["V2c"] - n["V0"] == d_ep
    assert n["V2cu"] == n["V2c"]


def test_gflops_measured_nonzero(model_factory):
    """HO-002 risk 3: ultralytics get_flops (thop, 32x32 profile scaled to 640) must not silently return 0."""
    from ultralytics.utils.torch_utils import get_flops

    g = {}
    for k in MODEL_CONFIGS:
        g[k] = round(float(get_flops(model_factory(k), 640)), 4)
    _record("gflops_640_ultralytics_thop", g)
    assert all(v > 0 for v in g.values()), g
    assert g["V1"] >= g["V0"] and g["V2"] >= g["V1"]
    # thop counts the degradation-embedding conv only when cond=True (the -u controls feed zeros), so -u <= cond
    assert g["V1u"] <= g["V1"] and g["V2u"] <= g["V2"] and g["V2"] == g["V4"]


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_fuse_preserves_eval_output(model_factory, name):
    """BaseModel.fuse() (used by export) folds BN into the AVX convs without changing outputs."""
    from export_onnx import make_nontrivial

    m = model_factory(name).eval()
    make_nontrivial(m)
    x = torch.rand(1, 3, 320, 320)
    with torch.no_grad():
        y0 = m(x)[0].clone()
        y1 = m.fuse(verbose=False)(x)[0]
    assert (y0 - y1).abs().max() <= 1e-3
