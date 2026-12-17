"""L2: gradient flow through full models with the stock v8DetectionLoss (REC-003/REC-004 AC-4)."""

from __future__ import annotations

import pytest
import torch

from conftest import default_hyp, synthetic_batch
from export_onnx import make_nontrivial
from models.modules import AVX_GATED_MODULE_TYPES, DegradationEstimator

pytestmark = pytest.mark.l2


def _loss_backward(m, imgsz=128, seed=0):
    m.args = default_hyp()
    m.train()
    batch = synthetic_batch(2, imgsz, seed=seed)
    loss, items = m.loss(batch)
    assert torch.isfinite(loss).all() and torch.isfinite(items).all()
    m.zero_grad(set_to_none=True)
    loss.sum().backward()
    return loss


@pytest.mark.parametrize("name", ["V1", "V1u", "V2", "V2u", "V2c", "V4"])
def test_lambda_grad_nonzero_at_init(model_factory, name):
    m = model_factory(name)
    _loss_backward(m)
    gated = [(i, x) for i, x in enumerate(m.model) if isinstance(x, AVX_GATED_MODULE_TYPES)]
    assert gated
    for i, x in gated:
        assert float(x.lam) == 0.0
        assert x.lam.grad is not None and float(x.lam.grad.abs()) > 0, f"layer {i} lam.grad == 0 at init"


@pytest.mark.parametrize("name", ["V1", "V2", "V2c", "V4"])
def test_all_avx_params_get_gradients_when_nontrivial(model_factory, name):
    m = model_factory(name)
    make_nontrivial(m, lam=0.1)
    bufs = {i: x.laplacian.clone() for i, x in enumerate(m.model) if isinstance(x, DegradationEstimator)}
    _loss_backward(m)
    for i, x in enumerate(m.model):
        if isinstance(x, AVX_GATED_MODULE_TYPES):
            for pn, p in x.named_parameters():
                assert p.requires_grad
                assert p.grad is not None and torch.isfinite(p.grad).all(), f"L{i}.{pn}"
                assert p.grad.abs().sum() > 0, f"L{i}.{pn} zero grad"
    # fixed kernels: no grad, unchanged
    for i, x in enumerate(m.model):
        if isinstance(x, DegradationEstimator):
            assert not x.laplacian.requires_grad and torch.equal(x.laplacian, bufs[i])
        if type(x).__name__ == "DC_EdgePrior":
            assert not x.sobel_x.requires_grad and not x.sobel_y.requires_grad


def test_no_nan_in_any_grad_v4(model_factory):
    m = model_factory("V4")
    make_nontrivial(m, lam=0.1)
    _loss_backward(m, imgsz=160, seed=3)
    for n, p in m.named_parameters():
        if p.grad is not None:
            assert torch.isfinite(p.grad).all(), n
