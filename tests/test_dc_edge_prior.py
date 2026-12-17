"""L1: DC_EdgePrior unit tests (REC-004; AC-1, AC-4/5/6/7 module level, AC-11 Sobel sanity)."""

from __future__ import annotations

import pytest
import torch
import torch.nn.functional as F

from models.modules import DC_EdgePrior

pytestmark = pytest.mark.l1

LEVELS = [(64, 80), (128, 40)]  # YOLOv13n Detect inputs P3/P4 at 640


def _inputs(c, h, w=None, b=2, f=None, seed=0):
    w = w or h
    g = torch.Generator().manual_seed(seed)
    f = f or (80 // h if 80 % h == 0 else 1)
    return torch.randn(b, c, h, w, generator=g), torch.rand(b, 5, h * f, w * f, generator=g)


def _nontrivial(mod, lam=0.1, seed=1):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        mod.lam.fill_(lam)
        mod.gate_conv.weight.copy_(torch.randn(mod.gate_conv.weight.shape, generator=g) * 0.5)
        mod.gate_conv.bias.copy_(torch.randn(mod.gate_conv.bias.shape, generator=g) * 0.5)
    return mod


@pytest.mark.parametrize("c,h", LEVELS)
@pytest.mark.parametrize("cond", [True, False])
def test_shape_preserved(c, h, cond):
    m = DC_EdgePrior(c, cond).eval()
    x, d = _inputs(c, h)
    y = m([x, d])
    assert y.shape == x.shape and torch.isfinite(y).all()


@pytest.mark.parametrize("h,w,f", [(5, 7, 2), (1, 1, 4), (11, 13, 1)])
def test_odd_and_small_sizes_batch1(h, w, f):
    m = _nontrivial(DC_EdgePrior(16, True)).eval()
    x, d = _inputs(16, h, w, b=1, f=f)
    y = m([x, d])
    assert y.shape == (1, 16, h, w) and torch.isfinite(y).all()


@pytest.mark.parametrize("c,h", LEVELS)
def test_identity_at_init_exact(c, h):
    m = DC_EdgePrior(c, True)
    assert float(m.lam) == 0.0
    for mode in ("train", "eval"):
        getattr(m, mode)()
        x, d = _inputs(c, h)
        assert torch.equal(m([x, d]), x), mode


def test_mask_in_open_unit_interval():
    m = _nontrivial(DC_EdgePrior(32, True)).eval()
    m.collect_stats = True
    x, d = _inputs(32, 20)
    m([x, d])
    mask = m.last_mask
    assert mask.shape == (2, 1, 20, 20)
    assert (mask > 0).all() and (mask < 1).all()


def test_cond_true_depends_on_D_cond_false_does_not():
    mc = _nontrivial(DC_EdgePrior(32, True)).eval()
    mu = _nontrivial(DC_EdgePrior(32, False)).eval()
    mu.load_state_dict(mc.state_dict())
    x, d1 = _inputs(32, 20, seed=0)
    _, d2 = _inputs(32, 20, seed=5)
    assert not torch.equal(mc([x, d1]), mc([x, d2]))
    assert torch.equal(mu([x, d1]), mu([x, d2]))


@pytest.mark.parametrize("c", [16, 64, 128])
def test_param_count_formula(c):
    for cond in (True, False):
        n = sum(p.numel() for p in DC_EdgePrior(c, cond).parameters())
        assert n == DC_EdgePrior.expected_params(c) == c * c + 2 * c + 148


def test_v2_total_delta_formula():
    assert DC_EdgePrior.expected_params(64) + DC_EdgePrior.expected_params(128) == 21_160


def test_sobel_buffers_fixed_and_not_in_state_dict():
    m = DC_EdgePrior(8, True)
    sd = m.state_dict()
    assert "sobel_x" not in sd and "sobel_y" not in sd
    assert not m.sobel_x.requires_grad
    assert m.sobel_x.shape == (8, 1, 3, 3)
    torch.testing.assert_close(m.sobel_y[0, 0], m.sobel_x[0, 0].t())


def test_sobel_step_sanity_ac11():
    """AC-11: on a vertical step, G > 0 only at the step columns (interior of the map)."""
    c, h, w, step = 4, 12, 16, 8
    m = DC_EdgePrior(c, True)
    x = torch.zeros(1, c, h, w)
    x[..., step:] = 1.0
    g = F.conv2d(x, m.sobel_x, padding=1, groups=c).abs() + F.conv2d(x, m.sobel_y, padding=1, groups=c).abs()
    inner = g[:, :, 1:-1, 1:-1]  # drop the zero-padding border
    cols = torch.nonzero(inner.sum(dim=(0, 1, 2)) > 0).flatten() + 1
    assert cols.tolist() == [step - 1, step]
    torch.testing.assert_close(g[0, 0, 5, step], torch.tensor(4.0))  # |Sx| response = 1+2+1


def test_gradient_flow():
    m = DC_EdgePrior(32, True).train()
    x, d = _inputs(32, 20)
    m([x, d]).pow(2).mean().backward()
    assert m.lam.grad is not None and float(m.lam.grad.abs()) > 0
    m = _nontrivial(DC_EdgePrior(32, True)).train()
    m([x, d]).pow(2).mean().backward()
    for name, p in m.named_parameters():
        assert p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().sum() > 0, name
