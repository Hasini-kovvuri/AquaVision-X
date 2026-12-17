"""L1: DegradationEstimator analytics, ImageTap, DegradationEmbedding (REC-003 part A, AC-9)."""

from __future__ import annotations

import math

import pytest
import torch

from models.modules import DegradationEmbedding, DegradationEstimator, ImageTap

pytestmark = pytest.mark.l1

SIGMA_FLOOR = math.sqrt(1e-6)  # sqrt(0 + eps)


def _interior(t: torch.Tensor) -> torch.Tensor:
    """Drop the outer ring of 8x8 cells (they see the Laplacian's zero padding)."""
    return t[..., 1:-1, 1:-1]


@pytest.fixture
def de():
    return DegradationEstimator()


def test_de_has_no_parameters_and_nonpersistent_buffer(de):
    assert sum(p.numel() for p in de.parameters()) == 0
    assert "laplacian" not in de.state_dict()
    assert de.laplacian.shape == (1, 1, 3, 3)


@pytest.mark.parametrize("b,h,w", [(1, 640, 640), (2, 320, 320), (1, 64, 96), (3, 8, 8)])
def test_de_output_shape(de, b, h, w):
    d = de(torch.rand(b, 3, h, w))
    assert d.shape == (b, 5, h // 8, w // 8)
    assert torch.isfinite(d).all()


def test_de_rejects_non_multiple_of_8(de):
    with pytest.raises(AssertionError):
        de(torch.rand(1, 3, 60, 64))
    with pytest.raises(AssertionError):
        de(torch.rand(1, 1, 64, 64))


def test_de_grey_image(de):
    v = 0.4
    d = de(torch.full((1, 3, 64, 64), v))
    mu, sigma, c1, c2, hf = d[0]
    torch.testing.assert_close(mu, torch.full_like(mu, v), rtol=0, atol=1e-6)
    torch.testing.assert_close(sigma, torch.full_like(sigma, SIGMA_FLOOR), rtol=0, atol=2e-4)
    assert c1.abs().max() < 1e-6 and c2.abs().max() < 1e-6
    assert _interior(hf).abs().max() < 1e-6  # constant image: no high frequency inside
    assert hf[0, 0] > 0  # border cell sees zero padding (documented, by design)


def test_de_all_zeros_and_all_ones_no_nan(de):
    d0 = de(torch.zeros(2, 3, 32, 32))
    d1 = de(torch.ones(2, 3, 32, 32))
    for d in (d0, d1):
        assert torch.isfinite(d).all()
    assert d0[:, 0].abs().max() == 0
    torch.testing.assert_close(d0[:, 1], torch.full_like(d0[:, 1], SIGMA_FLOOR), rtol=0, atol=1e-6)
    assert d0[:, 4].abs().max() == 0
    torch.testing.assert_close(d1[:, 0], torch.ones_like(d1[:, 0]), rtol=0, atol=1e-6)
    assert _interior(d1[:, 4]).abs().max() < 1e-6


def test_de_vertical_step_edge(de):
    x = torch.zeros(1, 3, 64, 64)
    x[..., 32:] = 1.0  # step between column 31 and 32
    hf = de(x)[0, 4]
    inner = hf[1:-1]  # interior rows of cells
    # Only cell columns 3 (pixels 24..31) and 4 (32..39) contain the step; border column 7 sees padding.
    assert (inner[:, 3] > 0).all() and (inner[:, 4] > 0).all()
    for col in (1, 2, 5, 6):
        assert inner[:, col].abs().max() < 1e-6
    # analytic: |Lap| = 1 at columns 31 and 32 of every row -> each of the two cells averages 8/64
    torch.testing.assert_close(inner[:, 3], torch.full_like(inner[:, 3], 8 / 64), rtol=0, atol=1e-6)
    sigma = de(x)[0, 1]
    assert (sigma[1:-1, 3] - SIGMA_FLOOR).abs().max() < 1e-6  # each cell is constant inside


def test_de_luma_and_colour_channels(de):
    red = torch.zeros(1, 3, 16, 16)
    red[:, 0] = 1.0
    mu, sigma, c1, c2, _ = de(red)[0]
    torch.testing.assert_close(mu, torch.full_like(mu, 0.299), rtol=0, atol=1e-6)
    torch.testing.assert_close(c1, torch.ones_like(c1), rtol=0, atol=1e-6)  # R - G
    torch.testing.assert_close(c2, torch.zeros_like(c2), rtol=0, atol=1e-6)  # B - G
    blue = torch.zeros(1, 3, 16, 16)
    blue[:, 2] = 1.0
    d = de(blue)[0]
    torch.testing.assert_close(d[0], torch.full_like(d[0], 0.114), rtol=0, atol=1e-6)
    torch.testing.assert_close(d[3], torch.ones_like(d[3]), rtol=0, atol=1e-6)


def test_de_sigma_matches_population_std(de):
    torch.manual_seed(0)
    x = torch.rand(1, 3, 16, 16)
    y = 0.299 * x[:, 0] + 0.587 * x[:, 1] + 0.114 * x[:, 2]
    cell = y[0, :8, :8]
    expected = math.sqrt(float(cell.var(unbiased=False)) + 1e-6)
    assert abs(float(de(x)[0, 1, 0, 0]) - expected) < 1e-5


def test_de_float64_and_no_grad_needed(de):
    d = de(torch.rand(1, 3, 32, 32, dtype=torch.float64))
    assert d.dtype == torch.float64


def test_image_tap_is_identity():
    x = torch.rand(2, 3, 32, 32)
    assert ImageTap()(x) is x


@pytest.mark.parametrize("hx,f", [(80, 1), (40, 2), (20, 4), (5, 2), (11, 4)])
def test_embedding_pool_and_shape(hx, f):
    emb = DegradationEmbedding(8)
    d = torch.rand(2, 5, hx * f, hx * f)
    x = torch.rand(2, 4, hx, hx)
    e = emb(d, x)
    assert e.shape == (2, 8, hx, hx)
    assert sum(p.numel() for p in emb.parameters()) == 5 * 8 + 2 * 8


def test_embedding_rejects_non_integer_factor():
    emb = DegradationEmbedding(8)
    with pytest.raises(AssertionError):
        emb(torch.rand(1, 5, 10, 10), torch.rand(1, 4, 3, 3))
