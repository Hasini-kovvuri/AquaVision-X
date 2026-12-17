"""Degradation Estimator (DE), image tap and shared degradation embedding (REC-003 part A).

Spec: docs/research/architecture_research.md#rec-003 (accepted, APR-008).
Status: written, not executed (RISK-006).

Input convention: the model input is RGB in [0, 1] (Ultralytics ``Format`` flips the
cv2 BGR image to RGB with ``bgr=0.0``; the trainer and validator divide by 255; the
predictor flips BGR -> RGB). Read statically from data/augment.py:2105,
engine/predictor.py:126, models/yolo/detect/train.py ``preprocess_batch``.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from ultralytics.nn.modules.conv import Conv

# ITU-R BT.601 luma weights (REC-003 step 1). Kept as Python constants rather than a
# buffer: Ultralytics saves checkpoints in fp16 (``.half()``), which would round a
# float buffer (0.299 -> 0.29907...). Constants stay exact. Mathematically identical
# to the spec's fixed 1x1 conv 3->1 without bias.
_LUMA_R, _LUMA_G, _LUMA_B = 0.299, 0.587, 0.114
_POOL = 8  # AP_8: average pooling kernel = stride = 8 (D is at stride 8)
_EPS = 1e-6


class ImageTap(nn.Module):
    """Identity layer placed at YAML index 0 so later layers can read the input image.

    Shape: ``B x 3 x H x W -> B x 3 x H x W`` (no parameters). The stock parser records
    ``c2 = ch[-1] = 3`` for it, which is correct.
    """

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x


class DegradationEstimator(nn.Module):
    """Parameter-free local degradation statistics D (REC-003 part A, steps 1-3).

    Input  ``x``: image ``B x 3 x H x W``, RGB in [0, 1], H and W multiples of 8
    (Ultralytics always feeds multiples of 32).
    Output ``D``: ``B x 5 x H/8 x W/8`` = concat[mu, sigma, c1, c2, h] with
      mu    = AP8(Y)
      sigma = sqrt(ReLU(AP8(Y^2) - mu^2) + 1e-6)
      c1    = AP8(R - G)
      c2    = AP8(B - G)
      h     = AP8(|L * Y|), L = [[0,1,0],[1,-4,1],[0,1,0]], zero padding 1
    where Y = 0.299 R + 0.587 G + 0.114 B.

    The Laplacian kernel is a non-persistent buffer (not in the state_dict, never trained;
    integer values are exact in fp16).
    """

    out_channels = 5

    def __init__(self) -> None:
        super().__init__()
        lap = torch.tensor([[0.0, 1.0, 0.0], [1.0, -4.0, 1.0], [0.0, 1.0, 0.0]]).view(1, 1, 3, 3)
        self.register_buffer("laplacian", lap, persistent=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, c, h, w = x.shape
        assert c == 3, f"DegradationEstimator expects a 3-channel RGB image, got {c} channels"
        assert h % _POOL == 0 and w % _POOL == 0, f"image size {h}x{w} must be a multiple of {_POOL}"
        r, g, bl = x[:, 0:1], x[:, 1:2], x[:, 2:3]  # each B x 1 x H x W
        y = _LUMA_R * r + _LUMA_G * g + _LUMA_B * bl  # luma, B x 1 x H x W
        mu = F.avg_pool2d(y, _POOL, _POOL)  # B x 1 x H/8 x W/8
        var = F.relu(F.avg_pool2d(y * y, _POOL, _POOL) - mu * mu)  # clamp tiny negative round-off
        sigma = torch.sqrt(var + _EPS)
        c1 = F.avg_pool2d(r - g, _POOL, _POOL)
        c2 = F.avg_pool2d(bl - g, _POOL, _POOL)
        lap = F.conv2d(y, self.laplacian.to(y.dtype), padding=1)  # B x 1 x H x W
        hf = F.avg_pool2d(lap.abs(), _POOL, _POOL).to(mu.dtype)  # cast guards AMP dtype mixing
        d = torch.cat([mu, sigma, c1, c2, hf], dim=1)  # B x 5 x H/8 x W/8
        return d


class DegradationEmbedding(nn.Module):
    """E = SiLU(BN(Conv1x1_{5->m}(Pool_f(D)))) at the resolution of a feature map X.

    ``f = D.H / X.H`` must be an integer (1, 2 or 4 for P3/P4/P5 with D at stride 8).
    With static-shape ONNX export f becomes a constant. Params: 5*m + 2*m (= 56 for m = 8).
    """

    def __init__(self, m: int = 8, d_channels: int = DegradationEstimator.out_channels) -> None:
        super().__init__()
        self.m = m
        self.proj = Conv(d_channels, m, 1, 1, act=True)  # Conv2d(bias=False) + BN + SiLU

    @staticmethod
    def pool_to(d: torch.Tensor, x: torch.Tensor) -> torch.Tensor:
        """Average-pool D (B x 5 x Hd x Wd) to X's spatial size (Hx, Wx) by an integer factor."""
        hd, wd = int(d.shape[-2]), int(d.shape[-1])
        hx, wx = int(x.shape[-2]), int(x.shape[-1])
        f = hd // hx
        assert f >= 1 and hd == f * hx and wd == f * wx, (
            f"D spatial size {hd}x{wd} is not an integer multiple of X size {hx}x{wx}"
        )
        return d if f == 1 else F.avg_pool2d(d, f, f)

    def forward(self, d: torch.Tensor, x: torch.Tensor) -> torch.Tensor:
        return self.proj(self.pool_to(d, x))  # B x m x Hx x Wx


def check_two_inputs(inputs, module_name: str, c: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Unpack and validate ``[X, D]`` for the two-input AVX modules (shape contract)."""
    assert isinstance(inputs, (list, tuple)) and len(inputs) == 2, f"{module_name} expects [X, D]"
    x, d = inputs
    assert x.dim() == 4 and d.dim() == 4, f"{module_name}: X and D must be 4-D (B x C x H x W)"
    assert x.shape[1] == c, f"{module_name}: X has {x.shape[1]} channels, YAML says {c}"
    assert d.shape[1] == DegradationEstimator.out_channels, f"{module_name}: D must have 5 channels, got {d.shape[1]}"
    assert x.shape[0] == d.shape[0], f"{module_name}: batch mismatch X {x.shape[0]} vs D {d.shape[0]}"
    return x, d
