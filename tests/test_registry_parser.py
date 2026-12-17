"""L2: parser wrapper and graph wiring (HO-002 §3 L2; Research D3; architecture.md §7-§8)."""

from __future__ import annotations

from copy import deepcopy

import pytest
import torch

from conftest import MODEL_CONFIGS, build_model

pytestmark = pytest.mark.l2

# config -> {layer: expected m.f} for the AVX two-input layers (D3)
TWO_INPUT = {
    "V1": {11: [5, 10], 12: [7, 10], 13: [9, 10]},
    "V1u": {11: [5, 10], 12: [7, 10], 13: [9, 10]},
    "V2": {11: [5, 10], 12: [7, 10], 13: [9, 10], 37: [28, 10], 38: [32, 10]},
    "V2u": {11: [5, 10], 12: [7, 10], 13: [9, 10], 37: [28, 10], 38: [32, 10]},
    "V4": {11: [5, 10], 12: [7, 10], 13: [9, 10], 37: [28, 10], 38: [32, 10]},
    "V2c": {34: [25, 10], 35: [29, 10]},
    "V2cu": {34: [25, 10], 35: [29, 10]},
}
N_LAYERS = {"V0": 33, "V1": 38, "V1u": 38, "V2": 40, "V2u": 40, "V4": 40, "V2c": 37, "V2cu": 37}
DETECT_FROM = {"V0": [23, 27, 31], "V1": [28, 32, 36], "V1u": [28, 32, 36], "V2": [37, 38, 36],
               "V2u": [37, 38, 36], "V4": [37, 38, 36], "V2c": [34, 35, 33], "V2cu": [34, 35, 33]}


def _yaml_layers(model):
    return model.yaml["backbone"] + model.yaml["head"]


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_layer_count_and_detect_inputs(model_factory, name):
    m = model_factory(name)
    assert len(m.model) == N_LAYERS[name]
    det = m.model[-1]
    assert type(det).__name__ == "Detect"
    assert list(det.f) == DETECT_FROM[name]
    assert det.reg_max == 16 and det.nc == 10
    assert det.stride.tolist() == [8.0, 16.0, 32.0]


@pytest.mark.parametrize("name", list(TWO_INPUT))
def test_two_input_layers_restored_and_yaml_kept(model_factory, name):
    m = model_factory(name)
    layers = _yaml_layers(m)
    for i, f in TWO_INPUT[name].items():
        assert list(m.model[i].f) == f, f"layer {i} m.f"
        assert list(layers[i][0]) == f, f"layer {i} model.yaml from"  # D3: yaml keeps [X, 10]
        assert all(x in m.save for x in f), f"layer {i} inputs missing from save list {m.save}"
    assert 10 in m.save and 0 in m.save  # DE output and ImageTap are saved


@pytest.mark.parametrize("name", list(TWO_INPUT))
def test_rebuild_from_model_yaml_is_stable(name):
    """D3: rebuilding from the (already parsed) model.yaml gives the same wiring (resume-path precondition)."""
    from ultralytics.nn.tasks import DetectionModel

    m1 = build_model(name)
    m2 = DetectionModel(deepcopy(m1.yaml), nc=10, verbose=False)
    m3 = DetectionModel(m2.yaml, nc=10, verbose=False)  # yaml dict passed by reference
    for m in (m2, m3):
        assert [list(x.f) if isinstance(x.f, list) else x.f for x in m.model] == \
               [list(x.f) if isinstance(x.f, list) else x.f for x in m1.model]
        assert m.save == m1.save
        for i, f in TWO_INPUT[name].items():
            assert list(_yaml_layers(m)[i][0]) == f


@pytest.mark.parametrize("name", list(TWO_INPUT))
def test_rebuild_via_checkpoint_resume_path(tmp_path, name):
    """D3: attempt_load_one_weight -> get_model(cfg=ckpt yaml, weights) keeps [X, 10] and the weights."""
    from ultralytics.nn.tasks import attempt_load_one_weight

    from training.trainer import AVXDetectionTrainer

    m = build_model(name)
    ckpt = tmp_path / "last.pt"
    torch.save({"epoch": 0, "model": None, "ema": deepcopy(m).half(), "train_args": {}}, ckpt)
    weights, _ = attempt_load_one_weight(str(ckpt))
    for i, f in TWO_INPUT[name].items():
        assert list(weights.model[i].f) == f
    fake_self = type("T", (), {"data": {"nc": 10}, "avx_pretrained": None, "save_dir": tmp_path})()
    rebuilt = AVXDetectionTrainer.get_model(fake_self, cfg=weights.yaml, weights=weights, verbose=False)
    for i, f in TWO_INPUT[name].items():
        assert list(rebuilt.model[i].f) == f, f"layer {i} m.f after resume rebuild"
        assert list(_yaml_layers(rebuilt)[i][0]) == f, f"layer {i} yaml after resume rebuild"
    sd_a, sd_b = m.half().float().state_dict(), rebuilt.state_dict()
    assert sd_a.keys() == sd_b.keys()
    assert all(torch.equal(sd_a[k], sd_b[k]) for k in sd_a)


@pytest.mark.parametrize("name", ["V1", "V1u", "V2", "V4"])
def test_v1_family_wiring(model_factory, name):
    m = model_factory(name)
    t = [type(x).__name__ for x in m.model]
    assert t[0] == "ImageTap" and t[10] == "DegradationEstimator"
    assert m.model[10].f == 0
    assert t[11:14] == ["LACFM_DC"] * 3
    assert t[14] == "HyperACE" and list(m.model[14].f) == [11, 12, 13]
    assert m.model[6].f == -1 and m.model[8].f == -1  # read unrefined 5 and 7 sequentially
    assert list(m.model[17].f) == [12, 14] and list(m.model[18].f) == [11, 15] and list(m.model[19].f) == [13, 16]
    cond = name != "V1u"
    assert all(m.model[i].cond is cond for i in (11, 12, 13))
    assert [m.model[i].c for i in (11, 12, 13)] == [128, 128, 256]


@pytest.mark.parametrize("name", ["V2", "V2u", "V4", "V2c", "V2cu"])
def test_v2_family_wiring(model_factory, name):
    m = model_factory(name)
    ep = [i for i, x in enumerate(m.model) if type(x).__name__ == "DC_EdgePrior"]
    assert len(ep) == 2
    assert [m.model[i].c for i in ep] == [64, 128]
    cond = not name.endswith("u")
    assert all(m.model[i].cond is cond for i in ep)
    if name in ("V2c", "V2cu"):
        assert not any(type(x).__name__ == "LACFM_DC" for x in m.model)
        assert type(m.model[11]).__name__ == "HyperACE" and list(m.model[11].f) == [5, 7, 9]


def test_v4_graph_identical_to_v2(model_factory):
    a, b = model_factory("V2"), model_factory("V4")
    assert [type(x).__name__ for x in a.model] == [type(x).__name__ for x in b.model]
    assert [x.f for x in a.model] == [x.f for x in b.model]
    assert {k: v.shape for k, v in a.state_dict().items()} == {k: v.shape for k, v in b.state_dict().items()}


def test_v0_wrapper_is_noop():
    """The wrapper must not change a YAML without AVX two-input modules (V0 untouched)."""
    import ultralytics.nn.tasks as tasks
    from ultralytics.nn.tasks import yaml_model_load

    d = yaml_model_load(str(MODEL_CONFIGS["V0"]))
    d["nc"] = 10
    d["channels"] = 3
    m_w, s_w = tasks.parse_model(deepcopy(d), ch=3, verbose=False)
    m_o, s_o = tasks.parse_model._avx_original(deepcopy(d), ch=3, verbose=False)
    assert s_w == sorted(set(s_o))
    assert [x.f for x in m_w] == [x.f for x in m_o]
    assert [type(x).__name__ for x in m_w] == [type(x).__name__ for x in m_o]


def test_v0_invariants(model_factory):
    m = model_factory("V0")
    tunnels = [x for x in m.model if type(x).__name__ == "FullPAD_Tunnel"]
    assert len(tunnels) == 7
    assert all(float(t.gate) == 0.0 for t in tunnels)
    hyper = m.model[9]
    assert type(hyper).__name__ == "HyperACE"
    gens = [x for x in hyper.modules() if type(x).__name__ == "AdaHyperedgeGen"]
    assert gens and all(g.num_hyperedges == 4 for g in gens)


def test_parser_rejects_bad_two_input_layers():
    from ultralytics.nn.tasks import DetectionModel, yaml_model_load

    d = yaml_model_load(str(MODEL_CONFIGS["V1"]))
    bad = deepcopy(d)
    bad["backbone"][11][0] = 5  # LACFM_DC without D
    with pytest.raises(ValueError, match="needs from"):
        DetectionModel(bad, nc=10, verbose=False)
    bad = deepcopy(d)
    bad["backbone"][11][1] = 2  # repeats != 1
    with pytest.raises(ValueError, match="repeats"):
        DetectionModel(bad, nc=10, verbose=False)
