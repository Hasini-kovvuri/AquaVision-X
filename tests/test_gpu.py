"""L2 GPU tests: every model version must behave the same on CUDA as on the CPU (synthetic data only).

Skipped when no CUDA GPU is visible (laptop). Memory use is small (batch 2, imgsz 128).
"""

from __future__ import annotations

import pytest
import torch

from conftest import MODEL_CONFIGS, default_hyp, synthetic_batch

pytestmark = [pytest.mark.l2, pytest.mark.skipif(not torch.cuda.is_available(), reason="no CUDA GPU")]


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_forward_matches_cpu(model_factory, name):
    m = model_factory(name).eval()
    x = synthetic_batch()["img"]
    with torch.no_grad():
        ref = m(x)[0]
        out = m.cuda()(x.cuda())[0].cpu()
    # rtol 1e-3 / atol 1e-3: the project's fp32 cross-backend tolerance (ONNX YAML rule, DEC-018 rtol)
    torch.testing.assert_close(out, ref, rtol=1e-3, atol=1e-3)


@pytest.mark.parametrize("name", list(MODEL_CONFIGS))
def test_amp_training_step_is_finite(model_factory, name):
    m = model_factory(name).cuda().train()
    m.args = default_hyp()
    batch = {k: v.cuda() for k, v in synthetic_batch().items()}
    with torch.autocast("cuda"):
        loss, items = m(batch)
    assert torch.isfinite(loss).all() and torch.isfinite(items).all()
    scaler = torch.amp.GradScaler("cuda", init_scale=1024.0)
    scaler.scale(loss.sum()).backward()
    grads = [(n, p.grad) for n, p in m.named_parameters() if p.grad is not None]
    assert grads
    bad = [n for n, g in grads if not torch.isfinite(g).all()]
    assert not bad, bad[:5]
