"""L2: pretrained-weight remapper and identity at init (V0-AC6, REC-003 AC-2/AC-3, REC-004 AC-2/AC-3, D6).

Uses the COCO checkpoint weights/yolov13n.pt (SHA256 6653...b7). Synthetic inputs only.
"""

from __future__ import annotations

import re
import subprocess
import sys

import pytest
import torch

from conftest import COCO_WEIGHTS, REPO_ROOT, build_model

pytestmark = [pytest.mark.l2, pytest.mark.skipif(not COCO_WEIGHTS.exists(), reason="weights/yolov13n.pt missing")]

TOL_IDENTITY = 1e-5  # AC-2
_NC_KEY = re.compile(r"^model\.(\d+)\.cv3\.\d+\.2\.(weight|bias)$")


@pytest.fixture(scope="module")
def coco_model():
    from ultralytics.nn.tasks import attempt_load_one_weight

    m, _ = attempt_load_one_weight(str(COCO_WEIGHTS))
    return m


def _remapped(name, src, layout="baseline_yolov13n"):
    from models.weight_remap import load_remapped

    m = build_model(name)
    rep = load_remapped(m, src, source_layout=layout)
    return m, rep


def _copy_nc_heads(src, dst):
    """Copy the nc-dependent Detect cls output convs (random init, not transferred) from src to dst."""
    s_det, d_det = len(src.model) - 1, len(dst.model) - 1
    ssd = src.state_dict()
    upd = {}
    for k, v in ssd.items():
        mm = _NC_KEY.match(k)
        if mm and int(mm.group(1)) == s_det:
            upd[k.replace(f"model.{s_det}.", f"model.{d_det}.", 1)] = v.clone()
    assert len(upd) == 6
    missing, unexpected = dst.load_state_dict(upd, strict=False)
    assert not unexpected


def _raw(m, x):
    m.eval()
    with torch.no_grad():
        y = m(x)
    return y[0], y[1]


@pytest.fixture(scope="module")
def v0_remapped(coco_model):
    return _remapped("V0", coco_model)


def test_v0_remap_transfers_all_but_nc_heads(v0_remapped):
    _, rep = v0_remapped
    assert len(rep["skipped_nc_dependent"]) == 6
    assert all(_NC_KEY.match(k) for k in rep["skipped_nc_dependent"])
    assert rep["transferred_tensors"] == rep["source_tensors"] - 6
    assert rep["avx_layers_left_at_init"] == {}
    assert rep["source_layers"] == rep["target_layers"] == 33


@pytest.mark.parametrize("name", ["V1", "V1u", "V2", "V2u", "V2c", "V2cu", "V4"])
def test_remap_tensor_count_equals_v0(coco_model, v0_remapped, name):
    """AC-3: same transferred tensor count as V0; bit identity is asserted inside load_remapped."""
    _, rep0 = v0_remapped
    _, rep = _remapped(name, coco_model)
    assert rep["transferred_tensors"] == rep0["transferred_tensors"]
    assert rep["source_tensors"] == rep0["source_tensors"]
    assert len(rep["skipped_nc_dependent"]) == 6
    avx = set(rep["avx_layers_left_at_init"].values())
    assert avx <= {"ImageTap", "DegradationEstimator", "LACFM_DC", "DC_EdgePrior"}


@pytest.mark.parametrize("name", ["V1", "V1u", "V2c", "V2cu", "V2", "V4"])
def test_identity_at_init_vs_v0_with_coco_weights(coco_model, v0_remapped, name):
    """AC-2 (V1/V1-u), D6 (V2c vs V0), and V2 vs V0 transitively: raw Detect outputs within 1e-5."""
    v0, _ = v0_remapped
    m, _ = _remapped(name, coco_model)
    _copy_nc_heads(v0, m)
    x = torch.rand(2, 3, 320, 320, generator=torch.Generator().manual_seed(0))
    y0, f0 = _raw(v0, x)
    y1, f1 = _raw(m, x)
    diff = float((y0 - y1).abs().max())
    assert diff <= TOL_IDENTITY, f"{name}: max abs diff {diff}"
    for a, b in zip(f0, f1):
        assert float((a - b).abs().max()) <= TOL_IDENTITY


@pytest.mark.parametrize("name", ["V2", "V2u", "V4"])
def test_v1_to_v2_remap_identity(coco_model, name):
    """REC-004 AC-2/AC-3: a (COCO-initialised) V1 checkpoint maps into V2 with every tensor and same outputs."""
    v1, _ = _remapped("V1", coco_model)
    m, rep = _remapped(name, v1, layout="aquavision_v1_lacfm_dc")
    assert rep["skipped_nc_dependent"] == []
    assert rep["transferred_tensors"] == rep["source_tensors"]
    assert set(rep["avx_layers_left_at_init"].values()) == {"DC_EdgePrior"}
    x = torch.rand(1, 3, 320, 320, generator=torch.Generator().manual_seed(1))
    assert float((_raw(v1, x)[0] - _raw(m, x)[0]).abs().max()) <= TOL_IDENTITY


def test_remap_fails_loudly():
    from models.weight_remap import RemapError, build_index_map, load_remapped

    src = build_model("V0")
    with pytest.raises(RemapError, match="no avx_remap entry"):
        load_remapped(build_model("V1"), src, source_layout="does_not_exist")
    with pytest.raises(RemapError):
        load_remapped(build_model("V1"), src, index_map={i: i for i in range(33)})  # wrong (identity) map
    with pytest.raises(RemapError, match="twice"):
        build_index_map([[0, 5, 0], [5, 6, 1]])
    with pytest.raises(RemapError, match="injective"):
        build_index_map([[0, 1, 1], [2, 2, -1]])


def test_remap_cli_v0_self_test(tmp_path):
    """V0-AC6 via the documented CLI."""
    rep = tmp_path / "remap_v0.json"
    r = subprocess.run(
        [sys.executable, "-m", "models.weight_remap", "--src", str(COCO_WEIGHTS),
         "--cfg", "configs/baseline_yolov13n.yaml", "--report", str(rep)],
        cwd=REPO_ROOT, capture_output=True, text=True, timeout=600,
    )
    assert r.returncode == 0, r.stderr[-3000:]
    import json

    d = json.loads(rep.read_text())
    assert len(d["skipped_nc_dependent"]) == 6
    assert d["transferred_tensors"] == d["source_tensors"] - 6


# ---- AC-2 evidence independent of BUG-001: at the COCO head width (nc = 80) every tensor transfers ----
@pytest.fixture(scope="module")
def v0_nc80(coco_model):
    from models.weight_remap import load_remapped

    m = build_model("V0", nc=80)
    rep = load_remapped(m, coco_model, source_layout="baseline_yolov13n")
    return m, rep


def test_v0_nc80_remap_transfers_every_tensor(v0_nc80):
    _, rep = v0_nc80
    assert rep["skipped_nc_dependent"] == [] and rep["transferred_tensors"] == rep["source_tensors"]


@pytest.mark.parametrize("name", ["V1", "V1u", "V2", "V2u", "V2c", "V2cu", "V4"])
def test_identity_at_init_vs_v0_coco_nc80(coco_model, v0_nc80, name):
    """AC-2 / D6 with full COCO weights (nc = 80, so no tensor is left at random init)."""
    from models.weight_remap import load_remapped

    v0, rep0 = v0_nc80
    m = build_model(name, nc=80)
    rep = load_remapped(m, coco_model, source_layout="baseline_yolov13n")
    assert rep["transferred_tensors"] == rep0["transferred_tensors"]  # AC-3
    x = torch.rand(2, 3, 320, 320, generator=torch.Generator().manual_seed(0))
    y0, f0 = _raw(v0, x)
    y1, f1 = _raw(m, x)
    diff = float((y0 - y1).abs().max())
    assert diff <= TOL_IDENTITY, f"{name}: max abs diff {diff}"
    assert all(float((a - b).abs().max()) <= TOL_IDENTITY for a, b in zip(f0, f1))


@pytest.mark.parametrize("name", ["V2", "V2u", "V4"])
def test_v1_to_v2_remap_identity_nc80(coco_model, name):
    from models.weight_remap import load_remapped

    v1 = build_model("V1", nc=80)
    load_remapped(v1, coco_model, source_layout="baseline_yolov13n")
    m = build_model(name, nc=80)
    rep = load_remapped(m, v1, source_layout="aquavision_v1_lacfm_dc")
    assert rep["transferred_tensors"] == rep["source_tensors"]
    assert set(rep["avx_layers_left_at_init"].values()) == {"DC_EdgePrior"}
    x = torch.rand(1, 3, 320, 320, generator=torch.Generator().manual_seed(1))
    assert float((_raw(v1, x)[0] - _raw(m, x)[0]).abs().max()) <= TOL_IDENTITY
