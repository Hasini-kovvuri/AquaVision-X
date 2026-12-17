"""Build the <=200-image smoke-test sample from the prepared RUOD **train/val only** (never test).

Used by Testing L3 and ``training/train.py --smoke`` (DEC-004: CPU smoke tests on at most 200
RUOD images). Selection is seeded and class-covering: first one image per class (greedy),
then random fill, separately for train (default 160) and val (default 40).

    python scripts/make_sample.py                 # -> data/processed/ruod_sample/ruod_sample.yaml

Refuses to run if any selected image is listed in configs/splits/ruod_test.txt or comes from
images/test. Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import json
import random
import shutil
from pathlib import Path

import yaml

from _bootstrap import REPO_ROOT

MAX_IMAGES = 200


def pick(img_dir: Path, lab_dir: Path, n: int, rng: random.Random) -> list[Path]:
    imgs = sorted(p for p in img_dir.iterdir() if p.is_file())
    by_class: dict[int, list[Path]] = {}
    for im in imgs:
        lab = lab_dir / f"{im.stem}.txt"
        if lab.exists():
            for line in lab.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    by_class.setdefault(int(line.split()[0]), []).append(im)
    chosen: list[Path] = []
    for c in sorted(by_class):
        cands = [p for p in by_class[c] if p not in chosen]
        if cands and len(chosen) < n:
            chosen.append(rng.choice(cands))
    rest = [p for p in imgs if p not in set(chosen)]
    rng.shuffle(rest)
    chosen += rest[: max(0, n - len(chosen))]
    return chosen


def main() -> int:
    p = argparse.ArgumentParser(description="RUOD smoke sample (<=200 images, train/val only)")
    p.add_argument("--src", default=str(REPO_ROOT / "data" / "processed" / "ruod"))
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "processed" / "ruod_sample"))
    p.add_argument("--n-train", type=int, default=160)
    p.add_argument("--n-val", type=int, default=40)
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    if a.n_train + a.n_val > MAX_IMAGES:
        raise SystemExit(f"sample must have at most {MAX_IMAGES} images (DEC-004)")
    src, out = Path(a.src), Path(a.out)
    data = yaml.safe_load((src / "ruod.yaml").read_text(encoding="utf-8"))
    test_list = REPO_ROOT / "configs" / "splits" / "ruod_test.txt"
    test_names = set(test_list.read_text(encoding="utf-8").split()) if test_list.exists() else set()
    if not test_names:
        test_names = {q.name for q in (src / "images" / "test").glob("*")}

    rng = random.Random(a.seed)
    record = {}
    for split, n in (("train", a.n_train), ("val", a.n_val)):
        chosen = pick(src / "images" / split, src / "labels" / split, n, rng)
        bad = [c.name for c in chosen if c.name in test_names]
        if bad:
            raise SystemExit(f"test images selected for the sample: {bad[:3]} (aborting)")
        for im in chosen:
            for sub, f in (("images", im), ("labels", src / "labels" / split / f"{im.stem}.txt")):
                dst = out / sub / split / f.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
        record[split] = sorted(c.name for c in chosen)

    sample_yaml = out / "ruod_sample.yaml"
    sample_yaml.write_text(
        "# smoke-test sample from RUOD train/val only (scripts/make_sample.py); NOT for evaluation\n"
        + yaml.safe_dump({"path": out.resolve().as_posix(), "train": "images/train", "val": "images/val",
                          "names": data["names"]}, sort_keys=False),
        encoding="utf-8",
    )
    (out / "sample_manifest.json").write_text(json.dumps({"seed": a.seed, "files": record}, indent=2), encoding="utf-8")
    print(f"sample: {len(record['train'])} train + {len(record['val'])} val -> {sample_yaml}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
