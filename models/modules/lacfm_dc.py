"""LACFM-DC: degradation-conditioned selective multi-scale depthwise context (REC-003 part B).

Spec: docs/research/architecture_research.md#rec-003 (accepted, APR-008; TGT-V1 frozen).
Framing: INCREMENTAL. This is not CALSK, AFRM or any published module; without D it is an
LSK/SK-style selective-kernel unit. Status: written, not executed (RISK-006).

For X in R^{B x C x H x W} and degradation map D (B x 5 x Hd x Wd, stride 8):
  1. U_k = BN_k(DWConv_kxk(X)),  k in {3, 5, 7}, parallel, groups = C, no bias
  2. S = U_3 + U_5 + U_7;  Q = concat[mean_c(S), max_c(S), E]   (E = 0 if cond is False)
  3. A = softmax_k(Conv3x3_{(2+m)->3}(Q))                        (per-pixel branch selection)
  4. V = sum_k A_k * U_k
  5. Y = X + lam * BN_o(Conv1x1_{C->C}(V))
Init: lam = 0 (identity), selection conv weight and bias = 0 (A_k = 1/3).
Params: C^2 + 91 C + 330 for kernels (3, 5, 7) and m = 8.
"""

from __future__ import annotations

from typing import Sequence

import torch
import torch.nn as nn
from ultralytics.nn.modules.conv import Conv

from models.modules.degradation import DegradationEmbedding, check_two_inputs


class LACFM_DC(nn.Module):
    """Two-input module ``[X, D] -> Y`` with ``Y.shape == X.shape``.

    Args (YAML, passed verbatim by the parser; channels are the real n-scale values):
        c: channels of X (128 / 128 / 256 at P3 / P4 / P5 for YOLOv13n).
        cond: True = use the degradation embedding; False = V1-u control (E replaced by
            zeros; same parameters).
        kernels: depthwise kernel sizes (default 3, 5, 7).
        m: degradation embedding width (default 8).
        lambda_init: initial value of the residual scalar ``lam`` (default 0.0 = identity).
    """

    def __init__(
        self,
        c: int,
        cond: bool = True,
        kernels: Sequence[int] = (3, 5, 7),
        m: int = 8,
        lambda_init: float = 0.0,
    ) -> None:
        super().__init__()
        self.c = int(c)
        self.cond = bool(cond)
        self.kernels = tuple(int(k) for k in kernels)
        self.m = int(m)
        # Depthwise k x k + BN, no activation (Ultralytics Conv so BaseModel.fuse() folds BN).
        self.branches = nn.ModuleList(Conv(self.c, self.c, k, 1, g=self.c, act=False) for k in self.kernels)
        self.embed = DegradationEmbedding(self.m)  # kept even when cond=False (identical params)
        self.select = nn.Conv2d(2 + self.m, len(self.kernels), 3, 1, 1, bias=True)
        nn.init.zeros_(self.select.weight)  # A_k = 1/len(kernels) at init
        nn.init.zeros_(self.select.bias)
        self.proj = Conv(self.c, self.c, 1, 1, act=False)  # Conv1x1 C->C + BN_o
        # Learnable residual scalar. Same form as FullPAD_Tunnel.gate (0-dim nn.Parameter);
        # BaseTrainer.build_optimizer puts both in group g[0] (weight decay), because neither
        # name contains "bias" and neither owner is a norm layer (trainer.py:790-798).
        self.lam = nn.Parameter(torch.tensor(float(lambda_init)))
        # Diagnostics (off by default; no effect on outputs or export).
        self.collect_stats = False
        self.last_selection: torch.Tensor | None = None

    def forward(self, inputs: list[torch.Tensor]) -> torch.Tensor:
        x, d = check_two_inputs(inputs, "LACFM_DC", self.c)
        b, _, h, w = x.shape
        u = [branch(x) for branch in self.branches]  # each B x C x H x W
        s = u[0]
        for t in u[1:]:
            s = s + t  # S = sum_k U_k
        if self.cond:
            e = self.embed(d, x)  # B x m x H x W
        else:
            e = x.new_zeros((b, self.m, h, w))  # V1-u: no degradation information
        q = torch.cat([s.mean(dim=1, keepdim=True), s.amax(dim=1, keepdim=True), e], dim=1)  # B x (2+m) x H x W
        a = torch.softmax(self.select(q), dim=1)  # B x K x H x W, sums to 1 over K per pixel
        if self.collect_stats:
            self.last_selection = a.detach()
        v = a[:, 0:1] * u[0]  # A_k broadcast over channels
        for k in range(1, len(u)):
            v = v + a[:, k : k + 1] * u[k]
        y = x + self.lam * self.proj(v)
        assert y.shape == x.shape
        return y

    @staticmethod
    def expected_params(c: int, kernels: Sequence[int] = (3, 5, 7), m: int = 8) -> int:
        """Exact parameter count (REC-003 AC-7): C^2 + 91C + 330 for the defaults."""
        nk = len(kernels)
        dw = sum(k * k for k in kernels) * c + 2 * c * nk  # DW weights + BN
        emb = 5 * m + 2 * m
        sel = (2 + m) * 9 * nk + nk
        pw = c * c + 2 * c
        return dw + emb + sel + pw + 1

    def extra_repr(self) -> str:
        return f"c={self.c}, cond={self.cond}, kernels={self.kernels}, m={self.m}"
