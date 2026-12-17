"""L1/L2: CABW training option (REC-005 L-1, L-2, L-3, L-5, L-6; Research D4). Synthetic batches only."""

from __future__ import annotations

import csv
from types import SimpleNamespace

import pytest
import torch
from ultralytics.utils.loss import v8DetectionLoss
from ultralytics.utils.metrics import bbox_iou

from conftest import default_hyp, synthetic_batch
from training.losses import CABWBboxLoss, CABWDetectionLoss, CABWState

pytestmark = pytest.mark.l1


@pytest.fixture(scope="module")
def model_and_preds():
    from conftest import build_model

    m = build_model("V2")  # the V3 (CABW) runs use the V2 graph
    m.args = default_hyp()
    m.train()
    batch = synthetic_batch(2, 128, n_per_image=4, seed=0)
    with torch.no_grad():
        preds = m(batch["img"])
    return m, batch, preds


def _clone(preds):
    return [p.clone() for p in preds]


# ---------- L-1: beta = 0 is exactly the stock loss -------------------------------------------------
def test_l1_beta0_equals_stock_loss(model_and_preds):
    m, batch, preds = model_and_preds
    ref_loss, ref_items = v8DetectionLoss(m)(_clone(preds), batch)
    crit = CABWDetectionLoss(m, beta=0.0)
    for _ in range(3):  # also after the EMA has been updated
        crit.cabw.epoch = 10
        loss, items = crit(_clone(preds), batch)
        assert torch.equal(loss, ref_loss) and torch.equal(items, ref_items)
    assert bool(crit.cabw.seen.any())  # the EMA still updates with beta = 0


def test_l1_beta0_gradients_equal_stock(model_and_preds):
    m, batch, _ = model_and_preds
    grads = []
    for crit in (v8DetectionLoss(m), CABWDetectionLoss(m, beta=0.0)):
        m.zero_grad(set_to_none=True)
        torch.manual_seed(123)  # HyperACE's AdaHyperedgeGen has dropout 0.1 in train mode
        loss, _ = crit(m(batch["img"]), batch)
        loss.sum().backward()
        grads.append({n: p.grad.clone() for n, p in m.named_parameters() if p.grad is not None})
    assert grads[0].keys() == grads[1].keys()
    assert all(torch.equal(grads[0][k], grads[1][k]) for k in grads[0])


def test_warmup_gives_unit_weights_and_stock_loss(model_and_preds):
    m, batch, preds = model_and_preds
    ref_loss, _ = v8DetectionLoss(m)(_clone(preds), batch)
    crit = CABWDetectionLoss(m, beta=0.5, warmup_epochs=3)
    crit.cabw.epoch = 2
    loss, _ = crit(_clone(preds), batch)
    assert torch.equal(loss, ref_loss)
    assert torch.equal(crit.cabw.last_weights, torch.ones(10))


def test_after_warmup_only_box_and_dfl_change(model_and_preds):
    m, batch, preds = model_and_preds
    _, ref_items = v8DetectionLoss(m)(_clone(preds), batch)
    crit = CABWDetectionLoss(m, beta=0.5, warmup_epochs=0)
    crit.cabw.ema = torch.linspace(0.05, 0.95, 10)
    crit.cabw.seen[:] = True
    _, items = crit(_clone(preds), batch)
    assert items[1] == ref_items[1]  # classification loss unchanged
    assert not torch.equal(items[[0, 2]], ref_items[[0, 2]])
    w = crit.cabw.last_weights
    assert (w >= 0.5 - 1e-6).all() and (w <= 1.5 + 1e-6).all() and not torch.equal(w, torch.ones(10))


def test_assigner_labels_captured_are_gt_classes(model_and_preds):
    """HO-002 risk 5: TaskAlignedAssigner output 0 is target_labels."""
    m, _, preds = model_and_preds
    batch = synthetic_batch(2, 128, n_per_image=3, seed=4, classes=[7])
    crit = CABWDetectionLoss(m, beta=0.5)
    fg_seen = {}

    orig = crit.bbox_loss.forward

    def spy(*a):
        fg_seen["mask"] = a[-1].clone()
        return orig(*a)

    crit.bbox_loss.forward = spy
    crit(_clone(preds), batch)
    assert fg_seen["mask"].any()
    assert torch.equal(crit.cabw.labels[fg_seen["mask"]].unique(), torch.tensor([7]))
    assert crit.cabw.seen.tolist() == [i == 7 for i in range(10)]


# ---------- D4: plain IoU, detached; d_c in [0, 1] with non-overlapping predictions -------------------
def _bbox_loss_inputs():
    reg_max, nc = 16, 3
    anchors = torch.tensor([[5.0, 5.0], [15.0, 5.0], [5.0, 15.0], [15.0, 15.0]])
    tgt = torch.tensor([[[2.0, 2.0, 8.0, 8.0], [12.0, 2.0, 18.0, 8.0], [2.0, 12.0, 8.0, 18.0], [12.0, 12.0, 18.0, 18.0]]])
    pred = torch.tensor([[[2.0, 2.0, 8.0, 8.0],        # perfect (IoU 1)
                          [13.0, 3.0, 19.0, 9.0],      # partial overlap
                          [20.0, 20.0, 24.0, 24.0],    # no overlap (CIoU < 0)
                          [30.0, 0.0, 34.0, 4.0]]],    # no overlap, far
                        requires_grad=True)
    pred_dist = torch.randn(1, 4, 4 * reg_max, requires_grad=True)
    scores = torch.zeros(1, 4, nc)
    labels = torch.tensor([[0, 1, 2, 2]])
    scores[0, torch.arange(4), labels[0]] = 1.0
    fg = torch.ones(1, 4, dtype=torch.bool)
    return reg_max, nc, pred_dist, pred, anchors, tgt, scores, labels, fg


def test_d4_difficulty_uses_plain_iou_detached():
    reg_max, nc, pred_dist, pred, anchors, tgt, scores, labels, fg = _bbox_loss_inputs()
    st = CABWState(nc, beta=0.5, warmup_epochs=0)
    st.labels = labels
    captured = {}
    orig_update = st.update

    def spy(lbl, iou):
        captured["labels"], captured["iou"] = lbl.clone(), iou
        return orig_update(lbl, iou)

    st.update = spy
    loss_iou, loss_dfl = CABWBboxLoss(reg_max, st)(pred_dist, pred, anchors, tgt, scores, scores.sum(), fg)
    iou = captured["iou"]
    assert not iou.requires_grad and iou.grad_fn is None  # detached
    plain = bbox_iou(pred[fg].detach(), tgt[fg], xywh=False)
    ciou = bbox_iou(pred[fg].detach(), tgt[fg], xywh=False, CIoU=True)
    torch.testing.assert_close(iou, plain, rtol=0, atol=0)
    assert not torch.allclose(iou, ciou)
    assert (ciou[2:] < 0).all()  # CIoU would make "difficulty" leave [0, 1]
    assert (iou >= 0).all() and (iou <= 1).all()
    assert float(iou[0]) == pytest.approx(1.0, abs=1e-6) and (iou[2:] == 0).all()
    # EMA m_c and d_c = 1 - m_c in [0, 1]; class 2 (only non-overlapping) has d = 1
    assert ((st.ema >= 0) & (st.ema <= 1)).all()
    d = 1 - st.ema[st.seen]
    assert ((d >= 0) & (d <= 1)).all()
    assert float(st.ema[2]) == 0.0 and float(1 - st.ema[2]) == 1.0
    # the box loss itself stays CIoU-based and differentiable
    (loss_iou + loss_dfl).backward()
    assert pred.grad is not None and pred_dist.grad is not None


# ---------- L-2 / L-3: bounds, absent classes, empty foreground ---------------------------------------
@pytest.mark.parametrize("beta", [0.1, 0.5, 0.9])
def test_l2_weight_bounds(beta):
    g = torch.Generator().manual_seed(0)
    for _ in range(50):
        st = CABWState(10, beta=beta, warmup_epochs=0)
        st.ema = torch.rand(10, generator=g)
        st.seen = torch.rand(10, generator=g) > 0.3
        w = st.class_weights()
        assert (w >= 1 - beta - 1e-6).all() and (w <= 1 + beta + 1e-6).all()
        assert (w[~st.seen] == 1).all()


def test_l2_beta0_and_perfect_iou_give_unit_weights():
    st = CABWState(4, beta=0.0, warmup_epochs=0)
    st.update(torch.tensor([0, 1]), torch.tensor([0.1, 0.9]))
    assert torch.equal(st.class_weights(), torch.ones(4))
    st = CABWState(4, beta=0.5, warmup_epochs=0)
    st.update(torch.tensor([0, 1]), torch.tensor([1.0, 1.0]))
    assert torch.equal(st.class_weights(), torch.ones(4))  # mean d == 0 -> no information


def test_l3_absent_classes_keep_ema_and_first_observation_init():
    st = CABWState(5, beta=0.5, gamma=0.9, warmup_epochs=0)
    st.update(torch.tensor([0, 0, 1]), torch.tensor([0.2, 0.4, 0.8]))
    torch.testing.assert_close(st.ema[:2], torch.tensor([0.3, 0.8]))  # initialised from first observation
    before = st.ema.clone()
    st.update(torch.tensor([1]), torch.tensor([0.0]))  # class 0 absent this batch
    assert st.ema[0] == before[0]
    torch.testing.assert_close(st.ema[1], torch.tensor(0.9 * 0.8))
    assert st.seen.tolist() == [True, True, False, False, False]
    st.update(torch.tensor([], dtype=torch.long), torch.tensor([]))  # empty foreground
    assert torch.isfinite(st.ema).all() and torch.isfinite(st.class_weights()).all()


def test_l3_batch_without_objects_no_nan(model_and_preds):
    m, _, preds = model_and_preds
    empty = synthetic_batch(2, 128, n_per_image=0)
    crit = CABWDetectionLoss(m, beta=0.5, warmup_epochs=0)
    crit.cabw.ema = torch.full((10,), 0.5)
    crit.cabw.seen[:3] = True
    ema0 = crit.cabw.ema.clone()
    loss, items = crit(_clone(preds), empty)
    assert torch.isfinite(loss).all() and torch.isfinite(items).all()
    assert torch.equal(crit.cabw.ema, ema0)


# ---------- L-5 / L-6: state round-trip and per-class log ---------------------------------------------
def test_l5_state_roundtrip(tmp_path):
    st = CABWState(10, beta=0.5)
    st.update(torch.tensor([1, 3, 3]), torch.tensor([0.5, 0.25, 0.75]))
    st.epoch = 7
    path = tmp_path / "cabw_state.pt"
    torch.save(st.state_dict(), path)
    st2 = CABWState(10, beta=0.5)
    st2.load_state_dict(torch.load(path, map_location="cpu"))
    assert torch.equal(st2.ema, st.ema) and torch.equal(st2.seen, st.seen) and st2.epoch == 7
    with pytest.raises(ValueError):
        CABWState(5).load_state_dict(st.state_dict())


def test_l6_logs_written(tmp_path, model_and_preds):
    """L-6 + BUG-005 regression: the per-epoch policy ``_cb_train_epoch_end`` (registered on
    ``on_train_epoch_end``) writes exactly one row per epoch index to both logs; logging an epoch
    again (re-trained after a crash before its checkpoint) replaces that epoch's row; earlier rows
    are kept (resume)."""
    from training.trainer import AVX_GATED_MODULE_TYPES, _cb_train_epoch_end

    m, batch, preds = model_and_preds
    crit = CABWDetectionLoss(m, beta=0.5, warmup_epochs=0)
    crit(_clone(preds), batch)
    fake = SimpleNamespace(model=m, epoch=0, save_dir=tmp_path, cabw_state=lambda: crit.cabw)
    gated = [layer for layer in m.model if isinstance(layer, AVX_GATED_MODULE_TYPES)]
    orig = [layer.lam.detach().clone() for layer in gated]

    def epochs(name):
        return [int(r["epoch"]) for r in csv.DictReader(open(tmp_path / name, encoding="utf-8"))]

    try:
        for ep in (0, 1):
            fake.epoch = ep
            _cb_train_epoch_end(fake)
        assert epochs("cabw_log.csv") == [0, 1] and epochs("avx_lambda_log.csv") == [0, 1]
        # epoch 1 logged again with different values (re-trained): replaced, not duplicated
        with torch.no_grad():
            gated[0].lam.fill_(0.123)
        _cb_train_epoch_end(fake)
        assert epochs("cabw_log.csv") == [0, 1] and epochs("avx_lambda_log.csv") == [0, 1]
        lam_rows = list(csv.DictReader(open(tmp_path / "avx_lambda_log.csv", encoding="utf-8")))
        lam_cols = [k for k in lam_rows[0] if k.endswith("_lam")]
        assert float(lam_rows[1][lam_cols[0]]) == pytest.approx(0.123)
        assert float(lam_rows[0][lam_cols[0]]) == pytest.approx(float(orig[0]))  # epoch 0 row kept
        fake.epoch = 2
        _cb_train_epoch_end(fake)
        assert epochs("cabw_log.csv") == [0, 1, 2] and epochs("avx_lambda_log.csv") == [0, 1, 2]
    finally:
        with torch.no_grad():
            for layer, v in zip(gated, orig):
                layer.lam.copy_(v)
    rows = list(csv.DictReader(open(tmp_path / "cabw_log.csv", encoding="utf-8")))
    assert len([k for k in rows[0] if k.startswith("w_")]) == 10
    assert len(lam_cols) == 5  # 3 LACFM_DC + 2 DC_EdgePrior


def test_l6_policy_hook_registration():
    """BUG-005: the trainer logs on on_train_epoch_end (once per epoch), never on on_fit_epoch_end
    (re-fired by upstream final_eval)."""
    import inspect

    import training.trainer as tr

    src = inspect.getsource(tr.AVXDetectionTrainer.__init__)
    assert 'add_callback("on_train_epoch_end", _cb_train_epoch_end)' in src
    assert 'add_callback("on_fit_epoch_end"' not in src
