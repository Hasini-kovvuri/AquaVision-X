"""Load and validate AquaVision-X experiment configs (configs/train/*.yaml).

A run = common.yaml (shared recipe) + one version file + one seed. Version files may only
set the keys in ``VERSION_KEYS``; they can never change the shared recipe, which keeps the
hyperparameters identical across versions (frozen protocol).

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
COMMON_CONFIG = REPO_ROOT / "configs" / "train" / "common.yaml"

COMMON_KEYS = {"data", "pretrained_weights", "pretrained_sha256", "project", "ultralytics"}
VERSION_KEYS = {"name", "version", "experiment", "model", "pretrained_layout", "seeds", "cabw"}
CABW_KEYS = {"beta", "ema", "warmup_epochs"}
# Ultralytics keys that train.py sets itself; they must not appear in common.yaml.
RESERVED_ULTRA_KEYS = {"model", "data", "seed", "name", "project", "resume", "device"}


@dataclass
class CABWOptions:
    beta: float = 0.0
    ema: float = 0.99
    warmup_epochs: int = 3

    @property
    def enabled(self) -> bool:
        return self.beta > 0.0


@dataclass
class RunConfig:
    name: str
    version: str
    experiment: str
    model_yaml: Path
    data_yaml: Path
    pretrained_weights: Path | None
    pretrained_sha256: str | None
    pretrained_layout: str | None
    seed: int
    seeds: list[int]
    project: Path
    ultralytics: dict[str, Any]
    cabw: CABWOptions = field(default_factory=CABWOptions)
    overrides: dict[str, Any] = field(default_factory=dict)  # CLI deviations, recorded in the manifest

    @property
    def run_name(self) -> str:
        return f"{self.name}_s{self.seed}"


def _resolve(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else (REPO_ROOT / p).resolve()


def _load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        d = yaml.safe_load(f) or {}
    if not isinstance(d, dict):
        raise ValueError(f"{path}: expected a mapping at top level")
    return d


def load_run_config(version_cfg: str | Path, seed: int, common_cfg: str | Path = COMMON_CONFIG) -> RunConfig:
    """Merge common + version config for one seed, with strict key checks."""
    common = _load_yaml(_resolve(common_cfg))
    ver = _load_yaml(_resolve(version_cfg))

    unknown = set(common) - COMMON_KEYS
    if unknown:
        raise ValueError(f"common config has unknown keys {sorted(unknown)}")
    unknown = set(ver) - VERSION_KEYS
    if unknown:
        raise ValueError(
            f"{version_cfg}: keys {sorted(unknown)} are not allowed in a version file "
            f"(shared recipe lives only in {COMMON_CONFIG.name})"
        )
    ultra = dict(common.get("ultralytics") or {})
    bad = set(ultra) & RESERVED_ULTRA_KEYS
    if bad:
        raise ValueError(f"common.yaml ultralytics block must not set {sorted(bad)} (train.py sets them)")

    seeds = [int(s) for s in ver.get("seeds", [0, 1, 2])]
    if seed not in seeds:
        raise ValueError(f"seed {seed} is not in the version's seed list {seeds}")

    cabw_d = dict(ver.get("cabw") or {})
    if set(cabw_d) - CABW_KEYS:
        raise ValueError(f"unknown cabw keys {sorted(set(cabw_d) - CABW_KEYS)}")
    cabw = CABWOptions(
        beta=float(cabw_d.get("beta", 0.0)),
        ema=float(cabw_d.get("ema", 0.99)),
        warmup_epochs=int(cabw_d.get("warmup_epochs", 3)),
    )
    if not 0.0 <= cabw.beta < 1.0:
        raise ValueError(f"cabw.beta must be in [0, 1), got {cabw.beta}")
    if not 0.0 < cabw.ema < 1.0:
        raise ValueError(f"cabw.ema must be in (0, 1), got {cabw.ema}")

    pw = common.get("pretrained_weights")
    return RunConfig(
        name=str(ver["name"]),
        version=str(ver.get("version", "")),
        experiment=str(ver.get("experiment", "")),
        model_yaml=_resolve(ver["model"]),
        data_yaml=_resolve(common["data"]),
        pretrained_weights=_resolve(pw) if pw else None,
        pretrained_sha256=common.get("pretrained_sha256"),
        pretrained_layout=ver.get("pretrained_layout"),
        seed=int(seed),
        seeds=seeds,
        project=_resolve(common.get("project", "runs/train")),
        ultralytics=ultra,
        cabw=cabw,
    )
