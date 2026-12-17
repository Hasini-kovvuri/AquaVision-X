"""L2: training configs (frozen protocol: identical recipe for every version; V0 config reproduces V0)."""

from __future__ import annotations

import pytest

from conftest import REPO_ROOT
from training.config import load_run_config

pytestmark = pytest.mark.l2

TRAIN_CFGS = sorted((REPO_ROOT / "configs" / "train").glob("v*.yaml"))


def test_train_configs_found():
    assert len(TRAIN_CFGS) == 11


@pytest.mark.parametrize("cfg", TRAIN_CFGS, ids=lambda p: p.stem)
def test_every_version_config_loads_for_all_seeds(cfg):
    recipes = []
    for seed in (0, 1, 2):
        rc = load_run_config(cfg, seed)
        assert rc.seed == seed and rc.seeds == [0, 1, 2]
        assert rc.model_yaml.exists(), rc.model_yaml
        assert rc.pretrained_layout == "baseline_yolov13n"
        recipes.append(rc.ultralytics)
    assert recipes[0] == recipes[1] == recipes[2]


def test_recipe_identical_across_versions():
    ref = load_run_config(TRAIN_CFGS[0], 0).ultralytics
    for cfg in TRAIN_CFGS:
        assert load_run_config(cfg, 0).ultralytics == ref, cfg.name
    assert ref["imgsz"] == 640 and ref["pretrained"] is False


def test_v0_config_points_at_baseline_and_cabw_only_in_v3_v4():
    rc = load_run_config(REPO_ROOT / "configs/train/v0_baseline.yaml", 0)
    assert rc.model_yaml.name == "baseline_yolov13n.yaml" and not rc.cabw.enabled
    for cfg in TRAIN_CFGS:
        rc = load_run_config(cfg, 0)
        if rc.cabw.enabled:
            assert cfg.stem.startswith(("v3", "v4")), cfg.name


def test_version_file_cannot_override_recipe(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("name: x\nmodel: configs/baseline_yolov13n.yaml\nseeds: [0]\nultralytics:\n  epochs: 1\n")
    with pytest.raises(ValueError, match="not allowed"):
        load_run_config(bad, 0)
    bad.write_text("name: x\nmodel: configs/baseline_yolov13n.yaml\nseeds: [0]\ncabw:\n  beta: 1.5\n")
    with pytest.raises(ValueError, match="beta"):
        load_run_config(bad, 0)
    with pytest.raises(ValueError, match="seed"):
        load_run_config(REPO_ROOT / "configs/train/v0_baseline.yaml", 7)
