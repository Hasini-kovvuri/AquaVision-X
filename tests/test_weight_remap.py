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

# DEC-005 / FIX-001 (supersedes the old "skip only cv3.*.2" rule): at nc 80 -> 10 the Detect cls-branch
# width c3 = max(ch[0], min(nc, 100)) changes 80 -> 64, so every cv3 tensor except the DWConv on ch[i]
# (cv3.<i>.0.0.*) and the scalar BN num_batches_tracked changes shape and is skipped. Per scale:
# cv3.<i>.0.1 (Conv x->c3: conv.weight + 4 BN) 5, cv3.<i>.1.0 (DWConv c3) 5, cv3.<i>.1.1 (Conv c3->c3) 5,
# cv3.<i>.2 (Conv2d c3->nc: weight, bias) 2  => 17 per scale x 3 scales = 51.
# This pattern is written independently of models/weight_remap._NC_DEPENDENT_RE and is deliberately
# stricter (exact leaf names, no num_batches_tracked, never cv3.<i>.0.0).
_NC_KEY = re.compile(
    r"^model\.(\d+)\.cv3\.(\d+)\."
    r"(?:(?:0\.1|1\.[01])\.(?:conv\.weight|bn\.(?:weight|bias|running_mean|running_var))|2\.(?:weight|bias))$"
)
N_SCALES = 3
N_SKIP_PER_SCALE = 17
N_SKIP_NC80_TO_10 = N_SCALES * N_SKIP_PER_SCALE  # 51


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


def _strip_layer(key):
    """'model.32.cv3.0.2.weight' -> 'cv3.0.2.weight' (layer-index independent key)."""
    return key.split(".", 2)[2]


def _assert_dec005_skip_set(rep, model):
    """The skipped set is exactly the 51 nc-dependent cv3 tensors of the target's last (Detect) layer."""
    det = len(model.model) - 1
    assert type(model.model[det]).__name__ == "Detect"
    skipped = rep["skipped_nc_dependent"]
    assert len(skipped) == len(set(skipped)) == N_SKIP_NC80_TO_10
    assert rep["skipped_tensors"] == N_SKIP_NC80_TO_10
    for k in skipped:
        mm = _NC_KEY.match(k)
        assert mm, f"skipped key outside the DEC-005 nc-dependent pattern: {k}"
        assert int(mm.group(1)) == det, f"skipped key not in the Detect layer {det}: {k}"
    per_scale = {s: sum(1 for k in skipped if _NC_KEY.match(k).group(2) == str(s)) for s in range(N_SCALES)}
    assert per_scale == {s: N_SKIP_PER_SCALE for s in range(N_SCALES)}
    assert rep["source_nc"] == 80 and rep["target_nc"] == 10
    assert rep["loaded_tensors"] == rep["transferred_tensors"] == rep["source_tensors"] - N_SKIP_NC80_TO_10
    assert rep["target_tensors_left_at_init"] == N_SKIP_NC80_TO_10 + _avx_tensor_count(model, rep)


def _avx_tensor_count(model, rep):
    """Number of target state_dict tensors in AVX layers (not images of the index map) that load_state_dict
    reports as missing. BN ``num_batches_tracked`` is excluded: torch's BatchNorm._load_from_state_dict
    inserts it when absent, so it never appears in ``missing_keys``."""
    avx = {int(i) for i in rep["avx_layers_left_at_init"]}
    return sum(
        1 for k in model.state_dict() if int(k.split(".")[1]) in avx and not k.endswith("num_batches_tracked")
    )


def _copy_skipped(src, src_rep, dst, dst_rep):
    """Copy exactly the tensors listed in the reports' skipped_nc_dependent lists (fresh init) from src to dst."""
    s_keys, d_keys = src_rep["skipped_nc_dependent"], dst_rep["skipped_nc_dependent"]
    assert {_strip_layer(k) for k in s_keys} == {_strip_layer(k) for k in d_keys}
    d_by_rest = {_strip_layer(k): k for k in d_keys}
    ssd = src.state_dict()
    upd = {d_by_rest[_strip_layer(k)]: ssd[k].clone() for k in s_keys}
    assert len(upd) == N_SKIP_NC80_TO_10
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


def test_v0_remap_transfers_all_but_nc_heads(coco_model, v0_remapped):
    """DEC-005: every shape-matching COCO tensor loads; exactly the 51 nc-dependent cv3 tensors are skipped."""
    v0, rep = v0_remapped
    assert rep["avx_layers_left_at_init"] == {}
    assert rep["source_layers"] == rep["target_layers"] == 33
    _assert_dec005_skip_set(rep, v0)
    # Independent of the remapper: V0 keeps COCO's key layout, so the skipped set must equal the set of
    # COCO keys whose shape differs in V0 (nc = 10), and every other tensor must be bit-identical to COCO.
    csd, vsd = coco_model.float().state_dict(), v0.state_dict()
    assert set(csd) == set(vsd)
    mismatched = {k for k in csd if csd[k].shape != vsd[k].shape}
    assert set(rep["skipped_nc_dependent"]) == mismatched
    assert not any(re.search(r"\.cv3\.\d+\.0\.0\.", k) or k.endswith("num_batches_tracked") for k in mismatched)
    not_loaded = [k for k in csd if k not in mismatched and not torch.equal(csd[k], vsd[k])]
    assert not_loaded == [], f"{len(not_loaded)} shape-matching tensors not loaded, e.g. {not_loaded[:5]}"


@pytest.mark.parametrize("name", ["V1", "V1u", "V2", "V2u", "V2c", "V2cu", "V4"])
def test_remap_tensor_count_equals_v0(coco_model, v0_remapped, name):
    """AC-3: same transferred tensor count and same skipped set as V0; bit identity is asserted inside load_remapped."""
    _, rep0 = v0_remapped
    m, rep = _remapped(name, coco_model)
    assert rep["transferred_tensors"] == rep0["transferred_tensors"]
    assert rep["loaded_tensors"] == rep0["loaded_tensors"]
    assert rep["source_tensors"] == rep0["source_tensors"]
    _assert_dec005_skip_set(rep, m)
    assert {_strip_layer(k) for k in rep["skipped_nc_dependent"]} == {
        _strip_layer(k) for k in rep0["skipped_nc_dependent"]
    }
    avx = set(rep["avx_layers_left_at_init"].values())
    assert avx <= {"ImageTap", "DegradationEstimator", "LACFM_DC", "DC_EdgePrior"}


@pytest.mark.parametrize("name", ["V1", "V1u", "V2c", "V2cu", "V2", "V4"])
def test_identity_at_init_vs_v0_with_coco_weights(coco_model, v0_remapped, name):
    """AC-2 (V1/V1-u), D6 (V2c vs V0), and V2 vs V0 transitively: raw Detect outputs within 1e-5.

    The 51 skipped tensors stay at each model's own fresh init (DEC-005), so exactly the keys in the
    reports' skipped lists are copied from V0 before comparing; nothing else is copied.
    """
    v0, rep0 = v0_remapped
    m, rep = _remapped(name, coco_model)
    _copy_skipped(v0, rep0, m, rep)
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
    assert rep["skipped_nc_dependent"] == [] and rep["skipped_tensors"] == 0  # equal nc (10 -> 10)
    assert rep["source_nc"] == rep["target_nc"] == 10
    assert rep["transferred_tensors"] == rep["loaded_tensors"] == rep["source_tensors"]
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
    assert len(d["skipped_nc_dependent"]) == d["skipped_tensors"] == N_SKIP_NC80_TO_10
    assert all(_NC_KEY.match(k) and int(_NC_KEY.match(k).group(1)) == 32 for k in d["skipped_nc_dependent"])
    assert d["transferred_tensors"] == d["loaded_tensors"] == d["source_tensors"] - N_SKIP_NC80_TO_10
    assert d["source_nc"] == 80 and d["target_nc"] == 10
    out = r.stdout + r.stderr
    assert f"loaded {d['loaded_tensors']}/{d['source_tensors']}" in out
    assert f"skipped {N_SKIP_NC80_TO_10} nc-dependent" in out


def _capture_avx_log(fn):
    """Run fn() with a handler on the Ultralytics LOGGER; return (result, list of 'AVX remap' messages)."""
    import logging

    from ultralytics.utils import LOGGER

    msgs: list[str] = []

    class _H(logging.Handler):
        def emit(self, record):
            msgs.append(record.getMessage())

    h = _H(level=logging.DEBUG)
    old_level = LOGGER.level
    LOGGER.addHandler(h)
    LOGGER.setLevel(logging.INFO)
    try:
        res = fn()
    finally:
        LOGGER.removeHandler(h)
        LOGGER.setLevel(old_level)
    return res, [m for m in msgs if m.startswith("AVX remap")]


def test_remap_logs_loaded_and_skipped_counts(coco_model):
    """DEC-005: loaded/skipped counts and the skipped key list are logged (verbose=True) and reported."""
    from models.weight_remap import load_remapped

    m = build_model("V0")
    rep, msgs = _capture_avx_log(lambda: load_remapped(m, coco_model, source_layout="baseline_yolov13n"))
    n_src = rep["source_tensors"]
    assert rep["loaded_tensors"] == n_src - N_SKIP_NC80_TO_10 and rep["skipped_tensors"] == N_SKIP_NC80_TO_10
    summary = [s for s in msgs if "loaded" in s]
    assert len(summary) == 1
    assert f"loaded {n_src - N_SKIP_NC80_TO_10}/{n_src}" in summary[0]
    assert f"skipped {N_SKIP_NC80_TO_10} " in summary[0]
    assert "source nc=80" in summary[0] and "target nc=10" in summary[0]
    keyline = [s for s in msgs if s.startswith("AVX remap: skipped keys:")]
    assert len(keyline) == 1
    logged = set(keyline[0].split(":", 2)[2].strip().split(", "))
    assert logged == set(rep["skipped_nc_dependent"])
    # verbose=False: same report, nothing logged
    m2 = build_model("V0")
    rep2, msgs2 = _capture_avx_log(
        lambda: load_remapped(m2, coco_model, source_layout="baseline_yolov13n", verbose=False)
    )
    assert msgs2 == []
    assert rep2["loaded_tensors"] == rep["loaded_tensors"] and rep2["skipped_tensors"] == rep["skipped_tensors"]


def test_remap_equal_nc_shape_mismatch_raises(coco_model):
    """DEC-005: the skip applies only when source and target Detect.nc differ; else every mismatch is an error."""
    from models.weight_remap import RemapError, load_remapped

    m = build_model("V0")  # nc = 10 head shapes
    m.model[-1].nc = 80  # pretend the target nc equals the source nc: the 51 cv3 mismatches must now raise
    with pytest.raises(RemapError, match=r"source nc=80, target nc=80") as ei:
        load_remapped(m, coco_model, source_layout="baseline_yolov13n", verbose=False)
    assert str(ei.value).count("shape ") == N_SKIP_NC80_TO_10


def test_remap_non_cv3_shape_mismatch_raises_even_if_nc_differs(coco_model):
    """DEC-005: with differing nc, a shape mismatch outside the nc-dependent cv3 pattern is still an error."""
    from copy import deepcopy

    import torch.nn as nn

    from models.weight_remap import RemapError, load_remapped

    src = deepcopy(coco_model).float()
    head = src.model[-1]
    old = head.cv2[0][2]
    head.cv2[0][2] = nn.Conv2d(old.in_channels, old.out_channels // 2, 1)  # box-branch output, nc-independent
    with pytest.raises(RemapError, match=r"cv2\.0\.2\.weight"):
        load_remapped(build_model("V0"), src, source_layout="baseline_yolov13n", verbose=False)


# ---- AC-2 evidence independent of BUG-001: at the COCO head width (nc = 80) every tensor transfers ----
@pytest.fixture(scope="module")
def v0_nc80(coco_model):
    from models.weight_remap import load_remapped

    m = build_model("V0", nc=80)
    rep = load_remapped(m, coco_model, source_layout="baseline_yolov13n")
    return m, rep


def test_v0_nc80_remap_transfers_every_tensor(v0_nc80):
    _, rep = v0_nc80
    assert rep["skipped_nc_dependent"] == [] and rep["skipped_tensors"] == 0  # equal nc: 0 skipped
    assert rep["source_nc"] == rep["target_nc"] == 80
    assert rep["transferred_tensors"] == rep["loaded_tensors"] == rep["source_tensors"]
    assert rep["target_tensors_left_at_init"] == 0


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
