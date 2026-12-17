"""AquaVision-X training entry point (one version, one seed per call).

Examples (from the repo root, venv active; see README_TRAINING.md):

    python training/train.py --config configs/train/v0_baseline.yaml --seed 0 --device 0
    python training/train.py --config configs/train/v1_lacfm_dc.yaml --seed 1 --device 0
    python training/train.py --config configs/train/v1_lacfm_dc.yaml --seed 1 --device 0 \
        --resume runs/train/v1_lacfm_dc_s1/weights/last.pt
    # CPU smoke test on the <=200-image sample (Testing L3; NOT a training run):
    python training/train.py --config configs/train/v1_lacfm_dc.yaml --seed 0 --smoke --device cpu

What it does: merges configs/train/common.yaml (shared recipe) with the version file,
verifies the pretrained weights' SHA256, disables flash-attn, trains with
``AVXDetectionTrainer`` (remapped COCO init; CABW only if cabw.beta > 0), writes
``avx_manifest.json`` (config, seed, git commit, environment), and afterwards evaluates
``last.pt`` (primary, frozen protocol) and ``best.pt`` on the **validation** split.
The test split is never touched here (scripts/evaluate.py, once per version).

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import models  # noqa: E402,F401  (registers AVX modules, disables flash-attn)
from training.config import load_run_config  # noqa: E402
from training.env_info import env_info, git_info, sha256_file  # noqa: E402

SMOKE_DATA = REPO_ROOT / "data" / "processed" / "ruod_sample" / "ruod_sample.yaml"
SMOKE_SETTINGS = {"epochs": 1, "batch": 4, "workers": 0, "plots": False, "amp": False}


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Train one AquaVision-X version for one seed.")
    p.add_argument("--config", required=True, help="configs/train/<version>.yaml")
    p.add_argument("--seed", type=int, required=True, help="one of the version's seeds (0, 1, 2)")
    p.add_argument("--device", default="0", help="single CUDA device index, or 'cpu' (smoke only)")
    p.add_argument("--resume", default=None, help="path to the run's weights/last.pt to resume")
    p.add_argument("--smoke", action="store_true", help="CPU/GPU smoke test on the sample dataset (1 epoch)")
    p.add_argument("--smoke-imgsz", type=int, default=320, help="imgsz for --smoke (multiple of 32)")
    p.add_argument("--data", default=None, help="override data YAML (smoke tests only)")
    p.add_argument("--batch", type=int, default=None, help="DEVIATION: override batch (must then be used for ALL runs)")
    p.add_argument("--workers", type=int, default=None, help="dataloader workers (does not affect results)")
    p.add_argument("--no-post-eval", action="store_true", help="skip the val evaluation of last.pt/best.pt")
    p.add_argument("--allow-dirty", action="store_true", help="allow uncommitted changes (recorded in manifest)")
    return p.parse_args(argv)


def main(argv=None) -> int:
    a = parse_args(argv)
    rc = load_run_config(a.config, a.seed)

    if "," in str(a.device):
        raise SystemExit("Multi-GPU (DDP) is not supported: AVX options would be lost in the DDP subprocess.")
    if str(a.device).lower() == "cpu" and not a.smoke:
        raise SystemExit("Full training on CPU is not supported (DEC-004). Use --smoke for CPU smoke tests.")
    if a.data and not a.smoke:
        raise SystemExit("--data is only allowed with --smoke (the frozen protocol fixes the dataset).")

    git = git_info()
    if git.get("dirty") and not (a.allow_dirty or a.smoke):
        raise SystemExit("Working tree has uncommitted changes. Commit first, or pass --allow-dirty (recorded).")

    ultra = dict(rc.ultralytics)
    data_yaml = Path(a.data).resolve() if a.data else (SMOKE_DATA if a.smoke else rc.data_yaml)
    if a.smoke:
        ultra.update(SMOKE_SETTINGS)
        ultra["imgsz"] = a.smoke_imgsz
        rc.overrides.update({**SMOKE_SETTINGS, "imgsz": a.smoke_imgsz, "smoke": True})
    if a.batch is not None:
        ultra["batch"] = a.batch
        rc.overrides["batch"] = a.batch
    if a.workers is not None:
        ultra["workers"] = a.workers
        rc.overrides["workers"] = a.workers

    if not rc.model_yaml.exists():
        raise SystemExit(f"model YAML not found: {rc.model_yaml}")
    if not data_yaml.exists():
        raise SystemExit(f"data YAML not found: {data_yaml}. Run scripts/prepare_ruod.py (or make_sample.py for --smoke).")
    if rc.pretrained_weights is None or not rc.pretrained_weights.exists():
        raise SystemExit(f"pretrained weights not found: {rc.pretrained_weights} (see README_TRAINING.md)")
    actual = sha256_file(rc.pretrained_weights)
    if rc.pretrained_sha256 and actual != rc.pretrained_sha256:
        raise SystemExit(f"pretrained SHA256 mismatch: {actual} != {rc.pretrained_sha256}")

    from training.trainer import AVXDetectionTrainer

    project = rc.project if not a.smoke else REPO_ROOT / "runs" / "smoke"
    overrides = {
        **ultra,
        "model": str(rc.model_yaml),
        "data": str(data_yaml),
        "seed": rc.seed,
        "name": rc.run_name,
        "project": str(project),
        "device": a.device,
    }
    if a.resume:
        overrides.update({"model": str(Path(a.resume).resolve()), "resume": str(Path(a.resume).resolve())})
    if a.smoke:
        overrides["exist_ok"] = True

    trainer = AVXDetectionTrainer(
        overrides=overrides,
        avx_pretrained=rc.pretrained_weights,
        avx_pretrained_layout=rc.pretrained_layout,
        cabw=rc.cabw,
    )
    save_dir = Path(trainer.save_dir)
    manifest = {
        "run_name": rc.run_name,
        "version": rc.version,
        "experiment": rc.experiment,
        "config_file": str(Path(a.config)),
        "model_yaml": str(rc.model_yaml),
        "model_yaml_sha256": sha256_file(rc.model_yaml),
        "data_yaml": str(data_yaml),
        "seed": rc.seed,
        "pretrained_weights": str(rc.pretrained_weights),
        "pretrained_sha256": actual,
        "pretrained_layout": rc.pretrained_layout,
        "cabw": asdict(rc.cabw),
        "ultralytics_overrides": {k: v for k, v in overrides.items()},
        "deviations_from_common_recipe": rc.overrides,
        "resumed_from": a.resume,
        "git": git,
        "env": env_info(),
    }
    (save_dir / ("avx_manifest_resume.json" if a.resume else "avx_manifest.json")).write_text(
        json.dumps(manifest, indent=2, default=str), encoding="utf-8"
    )

    trainer.train()

    if a.no_post_eval:
        return 0
    from training.metrics_io import evaluate_weights

    coco_gt = data_yaml.parent / "annotations" / "instances_val.json"
    for tag in ("last", "best"):
        w = save_dir / "weights" / f"{tag}.pt"
        if not w.exists():
            print(f"[avx] {w} missing; skipping post-eval")
            continue
        res = evaluate_weights(
            w,
            data_yaml,
            split="val",
            device=a.device,
            batch=int(ultra.get("batch", 32)),
            project=save_dir,
            name=f"avx_val_{tag}",
            coco_gt=coco_gt if coco_gt.exists() else None,
        )
        res.update({"run_name": rc.run_name, "version": rc.version, "seed": rc.seed, "checkpoint": tag})
        (save_dir / f"avx_val_{tag}.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
        print(f"[avx] wrote {save_dir / f'avx_val_{tag}.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
