"""L1: LACFM_DC unit tests (REC-003 part B; AC-1, AC-4 (module level), AC-5, AC-6, AC-7)."""

from __future__ import annotations

import pytest
import torch

from models.modules import LACFM_DC

pytestmark = pytest.mark.l1

# YOLOv13n tap shapes at 640 (C, H) with D at stride 8 (80x80) -> pooling factor f = 80 / H
TAPS = [(128, 80), (128, 40), (256, 20)]


def _inputs(c, h, w=None, b=2, f=None, seed=0):
    w = w or h
    g = torch.Generator().manual_seed(seed)
    f = f or (80 // h if 80 % h == 0 else 1)
    return torch.randn(b, c, h, w, generator=g), torch.rand(b, 5, h * f, w * f, generator=g)


def _nontrivial(mod: LACFM_DC, lam=0.1, seed=1):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        mod.lam.fill_(lam)
        mod.select.weight.copy_(torch.randn(mod.select.weight.shape, generator=g) * 0.5)
        mod.select.bias.copy_(torch.randn(mod.select.bias.shape, generator=g) * 0.5)
    return mod


@pytest.mark.parametrize("c,h", TAPS)
@pytest.mark.parametrize("cond", [True, False])
def test_shape_preserved_at_taps(c, h, cond):
    m = LACFM_DC(c, cond).eval()
    x, d = _inputs(c, h)
    y = m([x, d])
    assert y.shape == x.shape
    assert torch.isfinite(y).all()


@pytest.mark.parametrize("h,w,f", [(5, 7, 2), (3, 3, 4), (1, 1, 4), (11, 13, 1)])
def test_odd_and_small_sizes_batch1(h, w, f):
    m = _nontrivial(LACFM_DC(16, True)).eval()
    x, d = _inputs(16, h, w, b=1, f=f)
    y = m([x, d])
    assert y.shape == (1, 16, h, w)
    assert torch.isfinite(y).all()


@pytest.mark.parametrize("c,h", TAPS)
def test_identity_at_init_exact(c, h):
    m = LACFM_DC(c, True)
    assert float(m.lam) == 0.0
    for mode in ("train", "eval"):
        getattr(m, mode)()
        x, d = _inputs(c, h)
        assert torch.equal(m([x, d]), x), mode


def test_selection_zero_init_and_softmax_sums_to_one():
    m = LACFM_DC(32, True).eval()
    assert torch.count_nonzero(m.select.weight) == 0 and torch.count_nonzero(m.select.bias) == 0
    m.collect_stats = True
    x, d = _inputs(32, 20)
    m([x, d])
    a = m.last_selection
    assert a.shape == (2, 3, 20, 20)
    torch.testing.assert_close(a, torch.full_like(a, 1 / 3), rtol=0, atol=1e-7)
    _nontrivial(m)
    m([x, d])
    a = m.last_selection
    assert (a.sum(1) - 1).abs().max() <= 1e-6
    assert (a > 0).all() and (a < 1).all()
    assert a.std() > 0  # selection is no longer uniform


def test_collect_stats_off_by_default_has_no_effect():
    m = _nontrivial(LACFM_DC(32, True)).eval()
    x, d = _inputs(32, 20)
    y0 = m([x, d])
    assert m.last_selection is None
    m.collect_stats = True
    assert torch.equal(m([x, d]), y0)


def test_cond_true_depends_on_D_cond_false_does_not():
    torch.manual_seed(0)
    mc = _nontrivial(LACFM_DC(32, True)).eval()
    mu = _nontrivial(LACFM_DC(32, False)).eval()
    mu.load_state_dict(mc.state_dict())  # identical weights; only `cond` differs
    x, d1 = _inputs(32, 20, seed=0)
    _, d2 = _inputs(32, 20, seed=5)
    assert not torch.equal(mc([x, d1]), mc([x, d2]))  # AC-5: conditioned output follows D
    assert torch.equal(mu([x, d1]), mu([x, d2]))  # AC-5: V1-u output is exactly independent of D
    assert not torch.equal(mc([x, d1]), mu([x, d1]))


@pytest.mark.parametrize("c", [16, 64, 128, 256])
def test_param_count_formula(c):
    for cond in (True, False):
        m = LACFM_DC(c, cond)
        n = sum(p.numel() for p in m.parameters())
        assert n == LACFM_DC.expected_params(c) == c * c + 91 * c + 330


def test_v1_total_delta_formula():
    assert sum(LACFM_DC.expected_params(c) for c, _ in TAPS) == 145_886


def test_gradient_flow_lambda_zero_and_nontrivial():
    m = LACFM_DC(32, True).train()
    x, d = _inputs(32, 20)
    x.requires_grad_(True)
    m([x, d]).pow(2).mean().backward()
    assert m.lam.grad is not None and float(m.lam.grad.abs()) > 0  # AC-4: lam.grad != 0 at init
    assert x.grad is not None

    m = _nontrivial(LACFM_DC(32, True)).train()
    m([x.detach(), d]).pow(2).mean().backward()
    for name, p in m.named_parameters():
        assert p.grad is not None, name
        assert torch.isfinite(p.grad).all(), name
        assert p.grad.abs().sum() > 0, f"zero gradient for {name}"


def test_gradient_uncond_embedding_gets_none():
    """V1-u: E is replaced by zeros, so the (kept) embedding receives no gradient (by design)."""
    m = _nontrivial(LACFM_DC(32, False)).train()
    x, d = _inputs(32, 20)
    m([x, d]).pow(2).mean().backward()
    for name, p in m.named_parameters():
        if name.startswith("embed."):
            assert p.grad is None, name
        else:
            assert p.grad is not None and p.grad.abs().sum() > 0, name


def test_input_validation():
    m = LACFM_DC(32, True)
    x, d = _inputs(32, 20)
    with pytest.raises(AssertionError):
        m([x])
    with pytest.raises(AssertionError):
        m([x[:, :16], d])
    with pytest.raises(AssertionError):
        m([x, d[:, :4]])
    with pytest.raises(AssertionError):
        m([x, d[:1]])


def test_no_nan_with_extreme_inputs():
    m = _nontrivial(LACFM_DC(32, True)).eval()
    for x in (torch.zeros(1, 32, 10, 10), torch.full((1, 32, 10, 10), 1e3)):
        y = m([x, torch.zeros(1, 5, 20, 20)])
        assert torch.isfinite(y).all()
