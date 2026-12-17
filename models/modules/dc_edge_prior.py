"""DC-EP: degradation-conditioned fixed-Sobel edge prior (REC-004).

Spec: docs/research/architecture_research.md#rec-004 (accepted, APR-008; TGT-V2 frozen).
Framing: INCREMENTAL. Not SBAM and not MIP-YOLO11's module. Status: written, not executed.
Version gate: Tracking MSG-012 says V2 runs only after V1 closes; the code is written
now at the orchestrator's request so the handover package is complete.

For X in R^{B x C x H x W} and degradation map D (B x 5 x Hd x Wd):
  1. G = |S_x * X| + |S_y * X|   (fixed depthwise Sobel, groups = C, padding 1; L1 magnitude)
  2. P = BN(Conv1x1_{C->C}(G))
  3. E = SiLU(BN(Conv1x1_{5->m}(Pool_f(D))))        (E = 0 if cond is False)
  4. M = sigmoid(Conv3x3_{(2+m)->1}(concat[mean_c(G), max_c(G), E]))
  5. Y = X + lam_e * (M * P)
Init: lam_e = 0 (identity); other layers use defaults. Params: C^2 + 2C + 148 (m = 8).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from ultralytics.nn.modules.conv import Conv

from models.modules.degradation import DegradationEmbedding, check_two_inputs


class DC_EdgePrior(nn.Module):
    """Two-input module ``[X, D] -> Y`` with ``Y.shape == X.shape``.

    Args (YAML, verbatim): c (64 at P3, 128 at P4 for YOLOv13n), cond (False = V2-u control),
    m (embedding width, default 8), lambda_init (default 0.0).
    """

    def __init__(self, c: int, cond: bool = True, m: int = 8, lambda_init: float = 0.0) -> None:
        super().__init__()
        self.c = int(c)
        self.cond = bool(cond)
        self.m = int(m)
        sx = torch.tensor([[-1.0, 0.0, 1.0], [-2.0, 0.0, 2.0], [-1.0, 0.0, 1.0]])
        # Fixed depthwise kernels: C x 1 x 3 x 3. Non-persistent buffers: not trained, not in
        # the state_dict, integer values exact in fp16 checkpoints.
        self.register_buffer("sobel_x", sx.view(1, 1, 3, 3).repeat(self.c, 1, 1, 1), persistent=False)
        self.register_buffer("sobel_y", sx.t().contiguous().view(1, 1, 3, 3).repeat(self.c, 1, 1, 1), persistent=False)
        self.proj = Conv(self.c, self.c, 1, 1, act=False)  # Conv1x1 + BN
        self.embed = DegradationEmbedding(self.m)
        self.gate_conv = nn.Conv2d(2 + self.m, 1, 3, 1, 1, bias=True)  # default init
        self.lam = nn.Parameter(torch.tensor(float(lambda_init)))  # lam_e; same optimizer group as FullPAD gate
        self.collect_stats = False
        self.last_mask: torch.Tensor | None = None

    def forward(self, inputs: list[torch.Tensor]) -> torch.Tensor:
        x, d = check_two_inputs(inputs, "DC_EdgePrior", self.c)
        b, _, h, w = x.shape
        kx = self.sobel_x.to(x.dtype)
        ky = self.sobel_y.to(x.dtype)
        g = F.conv2d(x, kx, padding=1, groups=self.c).abs() + F.conv2d(x, ky, padding=1, groups=self.c).abs()
        p = self.proj(g)  # B x C x H x W
        if self.cond:
            e = self.embed(d, x)  # B x m x H x W
        else:
            e = x.new_zeros((b, self.m, h, w))  # V2-u control
        q = torch.cat([g.mean(dim=1, keepdim=True), g.amax(dim=1, keepdim=True), e], dim=1)
        mask = torch.sigmoid(self.gate_conv(q))  # B x 1 x H x W, in (0, 1)
        if self.collect_stats:
            self.last_mask = mask.detach()
        y = x + self.lam * (mask * p)
        assert y.shape == x.shape
        return y

    @staticmethod
    def expected_params(c: int, m: int = 8) -> int:
        """Exact parameter count (REC-004): C^2 + 2C + 148 for m = 8."""
        return c * c + 2 * c + (5 * m + 2 * m) + ((2 + m) * 9 + 1) + 1

    def extra_repr(self) -> str:
        return f"c={self.c}, cond={self.cond}, m={self.m}"
