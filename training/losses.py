"""CABW: Category-Adaptive Box Weighting, a training-only option (REC-005).

Labelling (PROJECT_DIRECTION §5.5, REC-005): a controlled **replication of the
category-aware weighting concept**, separately named. It is **not MCAWIoU** and does not
implement YOLO-CAB's equations. The classification loss and the IoU variant (CIoU) are
unchanged; only the per-anchor box and DFL weights are scaled.

Mechanism (REC-005 steps 1-5), per training batch:
  1. u_c   = mean IoU_i over foreground anchors i assigned to class c (classes present only)
  2. m_c  <- gamma * m_c + (1 - gamma) * u_c, gamma = 0.99; m_c initialised from the first observation
  3. d_c   = 1 - m_c;  w_c = clip(d_c / mean_{c' with EMA} d_c', 1 - beta, 1 + beta)
  4. box and DFL weight of anchor i: target_scores.sum(-1)[fg] * w_{c_i}
  5. warm-up: w = 1 for epoch < warmup_epochs (EMA still updates). beta = 0 -> exactly baseline.

Interpretation recorded for Research (FYI MSG, see docs/architecture.md §8): IoU_i is the
**plain IoU** of the decoded prediction vs. its assigned target (detached), not the CIoU used
by the box loss, because d_c = 1 - m_c is meant to lie in [0, 1] and CIoU can be negative.

Implementation: subclass of ``v8DetectionLoss`` that does **not** copy its ``__call__``.
It wraps the assigner to capture ``target_labels`` (discarded by the parent) and replaces
``bbox_loss`` with a ``BboxLoss`` subclass that applies w_c. The CABW state lives in
``CABWState`` (saved to a side-car file by the trainer for resume, REC-005 L-5).

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

from typing import Any

import torch
from ultralytics.utils.loss import BboxLoss, v8DetectionLoss
from ultralytics.utils.metrics import bbox_iou
from ultralytics.utils.tal import bbox2dist


class CABWState:
    """Per-class EMA of foreground IoU and the derived weights (plain object, not a Module)."""

    def __init__(self, nc: int, beta: float = 0.5, gamma: float = 0.99, warmup_epochs: int = 3, device=None):
        self.nc = int(nc)
        self.beta = float(beta)
        self.gamma = float(gamma)
        self.warmup_epochs = int(warmup_epochs)
        self.epoch = 0
        self.ema = torch.zeros(self.nc, dtype=torch.float32, device=device)  # m_c
        self.seen = torch.zeros(self.nc, dtype=torch.bool, device=device)  # m_c initialised?
        self.labels: torch.Tensor | None = None  # last assigner target_labels (B x A), set per batch
        self.last_weights = torch.ones(self.nc, dtype=torch.float32, device=device)

    @torch.no_grad()
    def update(self, labels: torch.Tensor, iou: torch.Tensor) -> None:
        """EMA update from foreground labels (n,) and plain IoUs (n,)."""
        labels = labels.long().view(-1).to(self.ema.device)
        iou = iou.detach().float().view(-1).to(self.ema.device)
        if labels.numel() == 0:
            return
        sums = torch.zeros(self.nc, device=self.ema.device).index_add_(0, labels, iou)
        cnt = torch.zeros(self.nc, device=self.ema.device).index_add_(0, labels, torch.ones_like(iou))
        present = cnt > 0
        u = torch.zeros_like(sums)
        u[present] = sums[present] / cnt[present]
        first = present & ~self.seen
        again = present & self.seen
        self.ema[first] = u[first]
        self.ema[again] = self.gamma * self.ema[again] + (1.0 - self.gamma) * u[again]
        self.seen |= present

    @torch.no_grad()
    def class_weights(self) -> torch.Tensor:
        """Current w_c for all classes (1 for classes without an EMA value, in warm-up, or beta = 0)."""
        w = torch.ones(self.nc, device=self.ema.device)
        if self.beta == 0.0 or self.epoch < self.warmup_epochs or not bool(self.seen.any()):
            return w
        d = 1.0 - self.ema[self.seen]
        mean_d = d.mean()
        if float(mean_d) <= 1e-12:  # every class has perfect IoU: no information, keep 1
            return w
        w[self.seen] = (d / mean_d).clamp(1.0 - self.beta, 1.0 + self.beta)
        return w

    def state_dict(self) -> dict[str, Any]:
        return {
            "nc": self.nc,
            "beta": self.beta,
            "gamma": self.gamma,
            "warmup_epochs": self.warmup_epochs,
            "epoch": self.epoch,
            "ema": self.ema.detach().cpu(),
            "seen": self.seen.detach().cpu(),
        }

    def load_state_dict(self, sd: dict[str, Any]) -> None:
        if int(sd["nc"]) != self.nc:
            raise ValueError(f"CABW state nc {sd['nc']} != {self.nc}")
        self.ema = sd["ema"].to(self.ema.device, torch.float32)
        self.seen = sd["seen"].to(self.seen.device, torch.bool)
        self.epoch = int(sd.get("epoch", 0))


class _LabelCapturingAssigner:
    """Calls the real TaskAlignedAssigner and stores ``target_labels`` (output 0) in the state."""

    def __init__(self, assigner, state: CABWState):
        self.assigner = assigner
        self.state = state

    def __call__(self, *args, **kwargs):
        out = self.assigner(*args, **kwargs)  # (target_labels, target_bboxes, target_scores, fg_mask, target_gt_idx)
        self.state.labels = out[0]
        return out


class CABWBboxLoss(BboxLoss):
    """``BboxLoss`` (CIoU + DFL, utils/loss.py:99-113 upstream) with per-anchor class weights."""

    def __init__(self, reg_max: int, state: CABWState):
        super().__init__(reg_max)
        self.state = state

    def forward(self, pred_dist, pred_bboxes, anchor_points, target_bboxes, target_scores, target_scores_sum, fg_mask):
        weight = target_scores.sum(-1)[fg_mask].unsqueeze(-1)  # (n_fg, 1), as upstream
        iou = bbox_iou(pred_bboxes[fg_mask], target_bboxes[fg_mask], xywh=False, CIoU=True)  # loss IoU (unchanged)

        labels = self.state.labels
        assert labels is not None, "CABW: assigner labels were not captured"
        fg_labels = labels[fg_mask]  # (n_fg,) class index of each foreground anchor
        with torch.no_grad():
            plain_iou = bbox_iou(pred_bboxes[fg_mask].detach(), target_bboxes[fg_mask], xywh=False)  # (n_fg, 1)
        self.state.update(fg_labels, plain_iou)
        w_all = self.state.class_weights()
        self.state.last_weights = w_all
        weight = weight * w_all[fg_labels.long()].to(weight.dtype).unsqueeze(-1)

        loss_iou = ((1.0 - iou) * weight).sum() / target_scores_sum
        if self.dfl_loss:
            target_ltrb = bbox2dist(anchor_points, target_bboxes, self.dfl_loss.reg_max - 1)
            loss_dfl = self.dfl_loss(pred_dist[fg_mask].view(-1, self.dfl_loss.reg_max), target_ltrb[fg_mask]) * weight
            loss_dfl = loss_dfl.sum() / target_scores_sum
        else:
            loss_dfl = torch.tensor(0.0).to(pred_dist.device)
        return loss_iou, loss_dfl


class CABWDetectionLoss(v8DetectionLoss):
    """``v8DetectionLoss`` with CABW box/DFL weighting. Same signature and outputs."""

    def __init__(self, model, beta: float = 0.5, gamma: float = 0.99, warmup_epochs: int = 3, tal_topk: int = 10):
        super().__init__(model, tal_topk=tal_topk)
        self.cabw = CABWState(self.nc, beta=beta, gamma=gamma, warmup_epochs=warmup_epochs, device=self.device)
        self.assigner = _LabelCapturingAssigner(self.assigner, self.cabw)
        self.bbox_loss = CABWBboxLoss(self.reg_max, self.cabw).to(self.device)
