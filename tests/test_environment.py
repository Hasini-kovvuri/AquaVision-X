"""L1 environment checks (HO-002 §3 'Environment checks (all versions)')."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from conftest import REPO_ROOT

pytestmark = pytest.mark.l1


def test_flash_attn_disabled_after_import_models():
    import ultralytics.nn.modules.block as block

    from models.registry import flash_attn_disabled

    assert block.USE_FLASH_ATTN is False
    assert flash_attn_disabled() is True


def test_ultralytics_is_the_vendored_fork():
    import ultralytics

    fork = (REPO_ROOT / "third_party" / "yolov13").resolve()
    assert Path(ultralytics.__file__).resolve().is_relative_to(fork), ultralytics.__file__
    assert ultralytics.__version__ == "8.3.63"


def test_yolo_autoinstall_off():
    assert os.environ.get("YOLO_AUTOINSTALL") == "False"
    from ultralytics.utils import AUTOINSTALL

    assert AUTOINSTALL is False


def test_flash_attn_package_absent():
    import importlib.util

    assert importlib.util.find_spec("flash_attn") is None


def test_register_is_idempotent_and_wraps_parser_once():
    import ultralytics.nn.tasks as tasks

    from models.registry import is_registered, register

    first = tasks.parse_model
    register()
    register()
    assert tasks.parse_model is first
    assert getattr(tasks.parse_model, "_avx_wrapped", False)
    assert not getattr(tasks.parse_model._avx_original, "_avx_wrapped", False)
    assert is_registered()
    for name in ("ImageTap", "DegradationEstimator", "LACFM_DC", "DC_EdgePrior"):
        assert hasattr(tasks, name)
