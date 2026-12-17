"""Register AquaVision-X modules with the vendored Ultralytics parser (no upstream edit).

What ``register()`` does (idempotent):

1. **Name injection.** ``ultralytics.nn.tasks.parse_model`` resolves YAML module names
   with ``globals()[name]`` inside ``ultralytics/nn/tasks.py`` (tasks.py:964 at upstream
   commit 7328994). Setting attributes on that module makes our class names resolvable.
2. **Two-input wrapper around ``parse_model``.** The stock parser handles a custom module
   in its final ``else: c2 = ch[f]`` branch, which raises ``TypeError`` when ``f`` is a
   list. For the AVX two-input modules (``LACFM_DC``, ``DC_EdgePrior``; inputs ``[X, D]``)
   the wrapper temporarily rewrites ``from`` to the integer ``X`` index before calling the
   original parser (so the parser records ``c2 = ch[X]``, which is correct because the
   modules preserve the channels of X), then restores ``m.f = [X, D]`` on the built layer
   and adds ``D`` to the save list. ``BaseModel._predict_once`` already feeds a list
   input when ``m.f`` is a list, so no forward-pass change is needed.
   The wrapper is a pure no-op for YAMLs without AVX two-input modules, so V0 is untouched.
3. **flash-attn off** (DEC-004, frozen protocol): sets
   ``ultralytics.nn.modules.block.USE_FLASH_ATTN = False``. ``AAttn.forward`` reads this
   module global at call time, so the manual-softmax fallback path is always used.

Known parser bookkeeping quirk (harmless, documented in docs/architecture.md §7):
``DegradationEstimator`` (3 -> 5 channels) is recorded by the parser with ``c2 = 3``
(its input channels). Only AVX modules consume its output, and they take their channel
counts from explicit YAML arguments, so the wrong record is never used.

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

from typing import Any, Callable

AVX_TWO_INPUT_MODULES = ("LACFM_DC", "DC_EdgePrior")

_REGISTERED = False


def _wrap_parse_model(original: Callable) -> Callable:
    """Return a ``parse_model`` wrapper that supports the AVX two-input modules."""

    def avx_parse_model(d: dict, ch: Any, verbose: bool = True):
        two_input: dict[int, list[int]] = {}
        for i, layer in enumerate(d["backbone"] + d["head"]):  # inner lists are shared, so edits stick
            f, n, m, _args = layer
            if m in AVX_TWO_INPUT_MODULES:
                if not (isinstance(f, (list, tuple)) and len(f) == 2):
                    raise ValueError(f"AVX layer {i} ({m}) needs from: [X, D], got {f!r}")
                if n != 1:
                    raise ValueError(f"AVX layer {i} ({m}) must have repeats n=1, got {n}")
                two_input[i] = [int(f[0]), int(f[1])]
                layer[0] = int(f[0])  # parser sees a single input: c2 = ch[X]
        model, save = original(d, ch, verbose)
        for i, f in two_input.items():
            model[i].f = f
            save.extend(x % i for x in f if x != -1)
            if verbose:
                from ultralytics.utils import LOGGER

                LOGGER.info(f"AVX: layer {i} ({type(model[i]).__name__}) inputs restored to {f}")
        return model, sorted(set(save))

    avx_parse_model._avx_wrapped = True  # type: ignore[attr-defined]
    avx_parse_model._avx_original = original  # type: ignore[attr-defined]
    return avx_parse_model


def disable_flash_attn() -> None:
    """Force the non-flash attention path in YOLOv13's AAttn (DEC-004)."""
    import ultralytics.nn.modules.block as block

    block.USE_FLASH_ATTN = False


def flash_attn_disabled() -> bool:
    """Return True if the flash-attn path is disabled (for manifests and tests)."""
    import ultralytics.nn.modules.block as block

    return block.USE_FLASH_ATTN is False


def register() -> None:
    """Inject AVX module names, wrap the parser, and disable flash-attn. Idempotent."""
    global _REGISTERED
    import ultralytics.nn.tasks as tasks

    from models.modules.dc_edge_prior import DC_EdgePrior
    from models.modules.degradation import DegradationEstimator, ImageTap
    from models.modules.lacfm_dc import LACFM_DC

    for cls in (ImageTap, DegradationEstimator, LACFM_DC, DC_EdgePrior):
        existing = getattr(tasks, cls.__name__, None)
        if existing is not None and existing is not cls:
            raise RuntimeError(f"Name clash: ultralytics.nn.tasks already defines {cls.__name__}")
        setattr(tasks, cls.__name__, cls)

    if not getattr(tasks.parse_model, "_avx_wrapped", False):
        tasks.parse_model = _wrap_parse_model(tasks.parse_model)

    disable_flash_attn()
    _REGISTERED = True


def is_registered() -> bool:
    """True after ``register()`` ran in this process."""
    return _REGISTERED
