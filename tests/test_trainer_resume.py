"""L2: AVXDetectionTrainer resume behaviour (Research D3, D5; REC-005 L-5) on a SYNTHETIC dataset.

The dataset is generated in a temp dir (random images + random boxes; no RUOD). Nothing is trained:
each case builds the trainer, runs ``_setup_train`` (dataloaders, optimizer, EMA, CABW attach),
optionally ``save_model`` / ``validate``, and checks the state. CPU only, imgsz 64.
"""

from __future__ import annotations

import numpy as np
import pytest
import torch

from conftest import COCO_WEIGHTS, MODEL_CONFIGS, synthetic_batch
from training.config import CABWOptions

pytestmark = [pytest.mark.l2, pytest.mark.slow]

V2_TWO_INPUT = {11: [5, 10], 12: [7, 10], 13: [9, 10], 37: [28, 10], 38: [32, 10]}


@pytest.fixture(scope="module")
def synth_data(tmp_path_factory):
    import cv2

    root = tmp_path_factory.mktemp("synth_ds")
    rng = np.random.default_rng(0)
    for split, n in (("train", 4), ("val", 2)):
        (root / "images" / split).mkdir(parents=True)
        (root / "labels" / split).mkdir(parents=True)
        for k in range(n):
            cv2.imwrite(str(root / "images" / split / f"{split}{k}.jpg"), (rng.random((64, 64, 3)) * 255).astype(np.uint8))
            lines = []
            for _ in range(3):
                c = int(rng.integers(0, 10))
                cx, cy = rng.uniform(0.3, 0.7, 2)
                w, h = rng.uniform(0.15, 0.4, 2)
                lines.append(f"{c} {cx:.4f} {cy:.4f} {w:.4f} {h:.4f}")
            (root / "labels" / split / f"{split}{k}.txt").write_text("\n".join(lines) + "\n")
    names = "\n".join(f"  {i}: c{i}" for i in range(10))
    data = root / "synth.yaml"
    data.write_text(f"path: {root.as_posix()}\ntrain: images/train\nval: images/val\nnames:\n{names}\n")
    return data


def _trainer(project, name, data, beta, resume=None, pretrained=None):
    from training.trainer import AVXDetectionTrainer

    ov = dict(model=str(MODEL_CONFIGS["V2"]), data=str(data), epochs=2, batch=2, imgsz=64, workers=0, device="cpu",
              amp=False, plots=False, val=True, project=str(project), name=name, exist_ok=True, seed=0,
              pretrained=False, deterministic=False, close_mosaic=0, verbose=False, cache=False)
    if resume:
        ov.update(model=str(resume), resume=str(resume))
    return AVXDetectionTrainer(overrides=ov, avx_pretrained=pretrained,
                               avx_pretrained_layout="baseline_yolov13n" if pretrained else None,
                               cabw=CABWOptions(beta=beta))


def _fresh_run(project, name, data, beta, pretrained=None):
    """Set up a run, push one synthetic batch through the training criterion, save last.pt (+ side-car)."""
    tr = _trainer(project, name, data, beta, pretrained=pretrained)
    tr._setup_train(world_size=1)
    tr.epoch = 0
    m = tr.model
    m.train()
    with torch.no_grad():
        m.loss(synthetic_batch(2, 64, n_per_image=4, seed=1))
    tr.metrics, tr.fitness, tr.best_fitness = {"metrics/mAP50-95(B)": 0.0}, 0.0, 0.0
    tr.read_results_csv = lambda: {}  # no results.csv in this no-training setup
    tr.save_model()
    return tr


def _assert_v2_wiring(model):
    layers = model.yaml["backbone"] + model.yaml["head"]
    for i, f in V2_TWO_INPUT.items():
        assert list(model.model[i].f) == f, f"m.f layer {i}"
        assert list(layers[i][0]) == f, f"model.yaml layer {i}"


def test_d5_case_b_sidecar_present_restores_ema_and_d3_wiring(tmp_path, synth_data):
    tr = _fresh_run(tmp_path, "cabw_ok", synth_data, beta=0.5)
    st = tr.cabw_state()
    assert st is not None and bool(st.seen.any())
    saved_ema, saved_seen = st.ema.clone(), st.seen.clone()
    side = tr.wdir / "cabw_state.pt"
    assert side.exists() and tr.last.exists()

    tr2 = _trainer(tmp_path, "ignored", synth_data, beta=0.5, resume=tr.last)
    assert tr2.resume and tr2.wdir == tr.wdir
    tr2._setup_train(world_size=1)
    st2 = tr2.cabw_state()
    assert st2 is not None
    assert torch.equal(st2.ema, saved_ema) and torch.equal(st2.seen, saved_seen)
    assert tr2.start_epoch == 1
    _assert_v2_wiring(tr2.model)  # D3 via the real resume path (attempt_load_one_weight -> get_model)
    _assert_v2_wiring(tr2.ema.ema)


def test_d5_case_a_sidecar_missing_refuses(tmp_path, synth_data):
    tr = _fresh_run(tmp_path, "cabw_missing", synth_data, beta=0.5)
    side = tr.wdir / "cabw_state.pt"
    side.unlink()
    with pytest.raises(FileNotFoundError, match="refusing to resume a CABW run"):
        _trainer(tmp_path, "ignored", synth_data, beta=0.5, resume=tr.last)


def test_d5_case_c_beta0_resume_without_sidecar_proceeds(tmp_path, synth_data):
    tr = _fresh_run(tmp_path, "nocabw", synth_data, beta=0.0)
    assert tr.cabw_state() is None
    assert not (tr.wdir / "cabw_state.pt").exists()
    tr2 = _trainer(tmp_path, "ignored", synth_data, beta=0.0, resume=tr.last)
    tr2._setup_train(world_size=1)
    assert tr2.cabw_state() is None
    _assert_v2_wiring(tr2.model)


def test_d5_validation_pass_leaves_cabw_ema_unchanged(tmp_path, synth_data):
    tr = _fresh_run(tmp_path, "cabw_val", synth_data, beta=0.5)
    st = tr.cabw_state()
    ema0, seen0, w0 = st.ema.clone(), st.seen.clone(), st.last_weights.clone()
    tr.loss = torch.tensor(0.0)
    tr.loss_items = torch.zeros(3)
    metrics, _ = tr.validate()
    assert "val/box_loss" in metrics or any(k.startswith("metrics/") for k in metrics)
    assert torch.equal(st.ema, ema0) and torch.equal(st.seen, seen0) and torch.equal(st.last_weights, w0)
    from training.losses import CABWDetectionLoss

    assert not isinstance(getattr(tr.ema.ema, "criterion", None), CABWDetectionLoss)
    assert isinstance(tr.model.criterion, CABWDetectionLoss)


@pytest.mark.skipif(not COCO_WEIGHTS.exists(), reason="weights/yolov13n.pt missing")
def test_trainer_get_model_coco_remap_nc10(tmp_path, synth_data):
    """The frozen-protocol init path: AVXDetectionTrainer.get_model with COCO yolov13n.pt into an nc=10 model."""
    tr = _trainer(tmp_path, "coco_init", synth_data, beta=0.0, pretrained=COCO_WEIGHTS)
    model = tr.get_model(cfg=str(MODEL_CONFIGS["V2"]), weights=None, verbose=False)
    assert (tr.save_dir / "avx_remap_report.json").exists()
    _assert_v2_wiring(model)


@pytest.mark.skipif(not COCO_WEIGHTS.exists(), reason="weights/yolov13n.pt missing")
@pytest.mark.parametrize("name", ["V0", "V2"])
def test_trainer_get_model_writes_remap_counts(tmp_path, synth_data, name):
    """BUG-001 / DEC-005 regression (TR-003): the trainer's report carries the loaded/skipped counts and keys.

    Expected values come from DEC-005 (847 loaded / 51 skipped of 898, COCO nc=80 -> nc=10) and must match
    the model actually returned (the skipped tensors are exactly the report's key list).
    """
    import json

    tr = _trainer(tmp_path, f"coco_counts_{name}", synth_data, beta=0.0, pretrained=COCO_WEIGHTS)
    model = tr.get_model(cfg=str(MODEL_CONFIGS[name]), weights=None, verbose=False)
    rep = json.loads((tr.save_dir / "avx_remap_report.json").read_text(encoding="utf-8"))
    assert (rep["source_tensors"], rep["loaded_tensors"], rep["skipped_tensors"]) == (898, 847, 51)
    assert rep["transferred_tensors"] == rep["loaded_tensors"]
    assert (rep["source_nc"], rep["target_nc"]) == (80, 10)
    assert len(rep["skipped_nc_dependent"]) == len(set(rep["skipped_nc_dependent"])) == 51
    sd = model.state_dict()
    assert all(k in sd for k in rep["skipped_nc_dependent"])
    if name == "V0":
        assert rep["avx_layers_left_at_init"] == {}  # V0 has no AVX layers
    else:
        assert rep["avx_layers_left_at_init"]  # V2's new layers have no COCO source and stay at init
