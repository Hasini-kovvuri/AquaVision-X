"""AquaVision-X model package.

Importing this package registers the AquaVision-X (AVX) modules with the vendored
YOLOv13 / Ultralytics parser and disables the flash-attn path (DEC-004). See
``models/registry.py`` and ``docs/architecture.md`` §7.

It also sets ``YOLO_AUTOINSTALL=False`` (if not already set) **before** Ultralytics is first
imported, so Ultralytics never pip-installs packages at run time (e.g. ``onnxruntime-gpu``
during export on a CUDA machine). This only takes effect if ``models`` is imported before
``ultralytics``; our entry points do that.

Status: written, not executed (no Python on the development PC, RISK-006).
"""

import os

os.environ.setdefault("YOLO_AUTOINSTALL", "False")

from models.registry import register  # noqa: E402

register()

__all__ = ["register"]
