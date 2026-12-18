"""L2: the ONNX parity rules must detect real export errors (MSG-043 §6.3, BUG-008 / FIX-008, DEC-018).

A synthetic V0 model (YAML, seeded random init, CPU, no RUOD data) is exported through the same Ultralytics
path that scripts/export_onnx.py uses (opset 17, static, onnxslim). One Detect box-branch Conv initializer
in the ONNX is then corrupted (x1.01, or a swap of two output channels). ORT vs the fused PyTorch reference
must FAIL under both ``abs_1e-3`` (YAML rule) and ``allclose_rtol1e-3_atol1e-5`` (DEC-018 checkpoint rule);
the unmodified ONNX must PASS both. imgsz 320 keeps the test fast; the comparison does not depend on size.
The box head carries real trained weights: the COCO-pretrained YOLOv13n weights are remapped onto V0
(models.weight_remap, as in training; only the 80-class cls conv is skipped). A random-init head is not
used: its DFL softmax is flat (bias-only init) or, when randomised, saturated, and a x1.01 change was then
measured to be invisible (output identical to the control). Trained weights are the case the rule guards.
Skipped if weights/yolov13n.pt is missing. The same check on the real L3 checkpoint ONNXs is
tests/l3/onnx_discrimination.py (TR-003 gate).
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent / "l3"))
import onnx_discrimination as od  # noqa: E402

import export_onnx as eo  # noqa: E402

IMGSZ = 320


@pytest.fixture(scope="module")
def exported_v0(tmp_path_factory):
    from ultralytics import YOLO

    from conftest import COCO_WEIGHTS, MODEL_CONFIGS
    from models.weight_remap import load_remapped

    if not COCO_WEIGHTS.exists():
        pytest.skip("weights/yolov13n.pt missing (needed for a trained Detect box head)")
    torch.manual_seed(0)
    yolo = YOLO(str(MODEL_CONFIGS["V0"]))
    load_remapped(yolo.model, str(COCO_WEIGHTS), source_layout="baseline_yolov13n")
    out = tmp_path_factory.mktemp("onnx_disc") / "v0_disc.onnx"
    yolo.model.pt_path = str(out.with_suffix(".pt"))
    yolo.model.eval()
    p = Path(yolo.export(format="onnx", opset=17, imgsz=IMGSZ, dynamic=False, simplify=True,
                         half=False, device="cpu", batch=1))
    if p.resolve() != out.resolve():
        shutil.move(str(p), str(out))
    return yolo.model, out


@pytest.mark.l2
@pytest.mark.slow
def test_box_head_initializers_found(exported_v0):
    import onnx

    _, path = exported_v0
    names = od.box_head_initializers(onnx.load(str(path)))
    assert len(names) == 3, names  # one per Detect scale
    assert all(od.BOX_W.match(n) for n in names)


@pytest.mark.l2
@pytest.mark.slow
def test_rules_are_the_ones_in_export_onnx():
    assert set(od.RULES) <= set(eo.PARITY_RULES)
    assert eo.PARITY_RULES["abs_1e-3"] == {"rtol": 0.0, "atol": 1e-3}
    assert eo.PARITY_RULES["allclose_rtol1e-3_atol1e-5"] == {"rtol": 1e-3, "atol": 1e-5}
    assert eo.YAML_PARITY_RULE[0] == "abs_1e-3"
    assert eo.PT_PARITY_RULE[0] == "allclose_rtol1e-3_atol1e-5"


@pytest.mark.l2
@pytest.mark.slow
def test_corrupted_box_head_fails_both_rules(exported_v0, tmp_path):
    model, path = exported_v0
    res = od.run(model, path, tmp_path, active_rule=eo.YAML_PARITY_RULE[0], imgsz=IMGSZ)
    # positive control: the unmodified export passes BOTH rules (random weights)
    for rule in od.RULES:
        assert res["control"][rule]["pass"], (rule, res["control"])
    for kind in ("scale", "swap"):
        mut = res["mutations"][kind]
        assert mut["initializer"].endswith(".cv2.0.2.weight")
        if kind == "swap":
            assert not mut["weight_rows_identical_before_swap"]
            assert "bias_swapped" in mut
        for rule in od.RULES:
            r = mut["result"][rule]
            assert not r["pass"] and r["n_elements_violating"] > 0, (kind, rule, r)
    assert res["ok"]
