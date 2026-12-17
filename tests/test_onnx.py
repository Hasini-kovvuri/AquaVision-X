"""L1/L2: ONNX checks that do not need the full export script.

* onnx_policy verdict logic on hand-built graphs (DEC-004 op policy);
* module-level ONNX parity <= 1e-4 for LACFM_DC and DC_EdgePrior with non-trivial weights (REC-003/004 AC-8);
* REC-005 L-4: the exported graph is identical with and without CABW attached.
The full-model exports (opset 17, 640, allowlist + ORT parity) are run by scripts/export_onnx.py (TR-001 §ONNX).
"""

from __future__ import annotations

import io

import numpy as np
import onnx
import pytest
import torch
from onnx import TensorProto, helper

from onnx_policy import ALLOWLIST, check

OPSET = 17


def _tiny_model(path, op_type, domain=""):
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 1, 4, 4])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 1, 4, 4])
    node = helper.make_node(op_type, ["x"], ["y"], domain=domain)
    imports = [helper.make_opsetid("", OPSET)]
    if domain:
        imports.append(helper.make_opsetid(domain, 1))
    model = helper.make_model(helper.make_graph([node], "g", [x], [y]), opset_imports=imports)
    onnx.save(model, str(path))
    return path


@pytest.mark.l1
def test_policy_pass_review_fail(tmp_path):
    assert check(_tiny_model(tmp_path / "a.onnx", "Relu"))["verdict"] == "PASS"
    r = check(_tiny_model(tmp_path / "b.onnx", "Erf"))
    assert r["verdict"] == "REVIEW" and r["ops_needing_review"] == ["Erf"]
    assert check(tmp_path / "b.onnx", baseline_ops={"Erf"})["verdict"] == "PASS"
    assert check(_tiny_model(tmp_path / "c.onnx", "Custom", domain="com.example"))["verdict"] == "FAIL"


@pytest.mark.l1
def test_policy_forbidden_ops_fail_even_if_in_baseline(tmp_path):
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 1, 4, 4])
    grid = helper.make_tensor_value_info("grid", TensorProto.FLOAT, [1, 4, 4, 2])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 1, 4, 4])
    node = helper.make_node("GridSample", ["x", "grid"], ["y"])
    m = helper.make_model(helper.make_graph([node], "g", [x, grid], [y]), opset_imports=[helper.make_opsetid("", 16)])
    onnx.save(m, str(tmp_path / "gs.onnx"))
    r = check(tmp_path / "gs.onnx", baseline_ops={"GridSample"})
    assert r["verdict"] == "FAIL" and r["forbidden_ops_found"] == ["GridSample"]


class _TwoIn(torch.nn.Module):
    def __init__(self, mod):
        super().__init__()
        self.mod = mod

    def forward(self, x, d):
        return self.mod([x, d])


def _export(module, inputs, path):
    torch.onnx.export(module, inputs, str(path), opset_version=OPSET, input_names=[f"i{k}" for k in range(len(inputs))],
                      output_names=["y"], do_constant_folding=True)
    return path


@pytest.mark.l1
@pytest.mark.parametrize("kind,c,h,cond", [("LACFM_DC", 128, 80, True), ("LACFM_DC", 256, 20, False),
                                            ("DC_EdgePrior", 64, 80, True), ("DC_EdgePrior", 128, 40, False)])
def test_module_onnx_parity_nontrivial(tmp_path, kind, c, h, cond):
    import onnxruntime as ort

    from export_onnx import make_nontrivial
    from models.modules import DC_EdgePrior, LACFM_DC

    torch.manual_seed(0)
    mod = (LACFM_DC if kind == "LACFM_DC" else DC_EdgePrior)(c, cond)
    wrapper = _TwoIn(mod)
    make_nontrivial(wrapper, lam=0.1)
    for bn in [m for m in mod.modules() if isinstance(m, torch.nn.BatchNorm2d)]:  # non-trivial BN stats
        bn.running_mean.uniform_(-0.5, 0.5)
        bn.running_var.uniform_(0.5, 1.5)
    wrapper.eval()
    f = 80 // h
    x, d = torch.randn(1, c, h, h), torch.rand(1, 5, h * f, h * f)
    path = _export(wrapper, (x, d), tmp_path / f"{kind}.onnx")
    rep = check(path)
    assert rep["verdict"] == "PASS", rep
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    feeds = {i.name: v for i, v in zip(sess.get_inputs(), (x.numpy(), d.numpy()))}
    y_ort = sess.run(None, feeds)[0]
    with torch.no_grad():
        y_pt = wrapper(x, d).numpy()
    diff = float(np.abs(y_ort - y_pt).max())
    assert diff <= 1e-4, f"{kind} module parity {diff}"
    assert set(rep["ops"]) <= ALLOWLIST


@pytest.mark.l2
def test_l4_onnx_identical_with_and_without_cabw(tmp_path):
    """REC-005 L-4: CABW is training-only; attaching it (and running it) must not change the exported graph."""
    from conftest import build_model, default_hyp, synthetic_batch
    from training.losses import CABWDetectionLoss

    def export_bytes(with_cabw):
        m = build_model("V2")
        m.args = default_hyp()
        if with_cabw:
            m.train()
            m.criterion = CABWDetectionLoss(m, beta=0.5, warmup_epochs=0)
            sd = {k: v.clone() for k, v in m.state_dict().items()}  # train-mode forward moves BN stats
            with torch.no_grad():
                m.loss(synthetic_batch(1, 64, n_per_image=4))  # exercise the criterion (updates its EMA)
            m.load_state_dict(sd)
            assert bool(m.criterion.cabw.seen.any())
        m.eval()
        for mod in m.modules():
            if hasattr(mod, "export"):
                mod.export = True
        buf = io.BytesIO()
        torch.onnx.export(m, torch.zeros(1, 3, 320, 320), buf, opset_version=OPSET, input_names=["images"],
                          output_names=["output0"], do_constant_folding=True)
        return buf.getvalue()

    a, b = export_bytes(False), export_bytes(True)
    ga, gb = onnx.load_from_string(a).graph, onnx.load_from_string(b).graph
    assert [n.op_type for n in ga.node] == [n.op_type for n in gb.node]
    assert len(ga.initializer) == len(gb.initializer)
    for ia, ib in zip(ga.initializer, gb.initializer):
        assert ia.name == ib.name
        assert np.array_equal(onnx.numpy_helper.to_array(ia), onnx.numpy_helper.to_array(ib)), ia.name
    assert a == b  # byte-identical
