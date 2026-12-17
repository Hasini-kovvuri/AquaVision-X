"""Convert RUOD (COCO-JSON) to the Ultralytics YOLO layout with the DEC-003 validation split.

Rules implemented:
  * Official test set kept as is (never sampled, never used for the val split).
  * Validation = 15% of the official train set (DEC-003), fixed split seed (default 0),
    **near-duplicate-aware**: train images are grouped by a 64-bit difference hash (dHash);
    images whose hashes differ by <= --dedup-threshold bits are put in the same group
    (union-find), and whole groups are assigned to train or val, so near-duplicates never
    straddle the split (research_methodology.md §1 protocol).
  * Split files are written to configs/splits/ (commit them). If they already exist they are
    REUSED and verified (so every trainer gets the identical split); --recompute-split
    regenerates them (needs a user DEC: it changes the split).
  * Train/test near-duplicate audit is reported only (the official split is not changed).
  * Annotation format: **COCO JSON is required.** Anything else fails loudly with a message
    describing what was found (the RUOD format is unconfirmed until the download is inspected).

    python scripts/prepare_ruod.py                       # auto-discover under data/raw/ruod
    python scripts/prepare_ruod.py --train-json X.json --test-json Y.json --train-images DIR --test-images DIR

Output (data/processed/ruod/):
  images/{train,val,test}/  labels/{train,val,test}/  ruod.yaml (absolute path)
  annotations/instances_{val,test}.json  (COCO GT for pycocotools AP_S/M/L; area = bbox w*h)
  prepare_manifest.json
Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import hashlib
import json
import os
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from _bootstrap import REPO_ROOT

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
SPLITS_DIR = REPO_ROOT / "configs" / "splits"


class FormatError(SystemExit):
    pass


# ----------------------------------------------------------------------------- discovery
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def describe_tree(raw: Path, limit: int = 40) -> str:
    exts = Counter(p.suffix.lower() for p in raw.rglob("*") if p.is_file())
    dirs = sorted({str(p.parent.relative_to(raw)) for p in raw.rglob("*") if p.is_file()})[:limit]
    return f"file extensions: {dict(exts.most_common(15))}\nfirst directories: {dirs}"


def discover_jsons(raw: Path) -> tuple[Path, Path]:
    jsons = [p for p in raw.rglob("*.json")]
    train = [p for p in jsons if "train" in p.name.lower()]
    test = [p for p in jsons if "test" in p.name.lower()]
    if len(train) == 1 and len(test) == 1:
        return train[0], test[0]
    hint = ""
    if not jsons:
        if any(raw.rglob("*.xml")):
            hint = "Found VOC-style .xml files. "
        elif any(raw.rglob("*.txt")):
            hint = "Found .txt files (YOLO labels?). "
    raise FormatError(
        "RUOD annotation format not recognised as COCO JSON with one train and one test file.\n"
        f"{hint}JSON files found: {[str(p) for p in jsons]}\n{describe_tree(raw)}\n"
        "Pass --train-json/--test-json explicitly, or extend prepare_ruod.py for this format "
        "(Development task; do not hand-edit the data)."
    )


def load_coco(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    for k in ("images", "annotations", "categories"):
        if k not in d or not isinstance(d[k], list):
            raise FormatError(f"{path}: not COCO detection JSON (missing list '{k}')")
    for im in d["images"][:5]:
        for k in ("id", "file_name", "width", "height"):
            if k not in im:
                raise FormatError(f"{path}: image entries lack '{k}'")
    for an in d["annotations"][:5]:
        for k in ("image_id", "category_id", "bbox"):
            if k not in an:
                raise FormatError(f"{path}: annotation entries lack '{k}'")
    return d


def find_image_dir(raw: Path, coco: dict, explicit: str | None) -> Path:
    names = [Path(im["file_name"]).name for im in coco["images"][:20]]
    if explicit:
        d = Path(explicit)
        missing = [n for n in names if not (d / n).exists()]
        if missing:
            raise FormatError(f"--images dir {d} lacks e.g. {missing[:3]}")
        return d
    cands = {p.parent for p in raw.rglob("*") if p.suffix.lower() in IMG_EXT}
    hits = [d for d in cands if all((d / n).exists() for n in names)]
    if len(hits) != 1:
        raise FormatError(f"could not locate a unique image dir for {names[:3]}...; candidates {sorted(map(str, hits))}. "
                          "Pass --train-images/--test-images.")
    return hits[0]


# ----------------------------------------------------------------------------- dHash + grouping
def dhash(path: Path) -> int:
    import cv2

    img = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)  # unicode-safe
    if img is None:
        raise FormatError(f"cannot decode image {path}")
    small = cv2.resize(img, (9, 8), interpolation=cv2.INTER_AREA).astype(np.int16)
    bits = (small[:, 1:] > small[:, :-1]).flatten()  # 64 bits
    return int("".join("1" if b else "0" for b in bits), 2)


_POPCOUNT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def hamming_pairs(a: np.ndarray, b: np.ndarray, thr: int, same: bool, chunk: int = 256):
    """Yield (i, j) with Hamming(a[i], b[j]) <= thr (j > i when ``same``)."""
    for s in range(0, len(a), chunk):
        x = np.bitwise_xor(a[s : s + chunk, None], b[None, :])  # chunk x Nb uint64
        dist = _POPCOUNT[np.ascontiguousarray(x).view(np.uint8)].reshape(x.shape[0], x.shape[1], 8).sum(-1)
        ii, jj = np.nonzero(dist <= thr)
        for i, j in zip(ii + s, jj):
            if not same or j > i:
                yield int(i), int(j)


def group_near_duplicates(hashes: np.ndarray, thr: int) -> list[list[int]]:
    parent = list(range(len(hashes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    if thr >= 0:
        for i, j in hamming_pairs(hashes, hashes, thr, same=True):
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[rj] = ri
    groups: dict[int, list[int]] = defaultdict(list)
    for i in range(len(hashes)):
        groups[find(i)].append(i)
    return sorted(groups.values(), key=lambda g: min(g))


def choose_val(groups: list[list[int]], n_total: int, frac: float, seed: int) -> set[int]:
    target = round(frac * n_total)
    order = list(range(len(groups)))
    random.Random(seed).shuffle(order)
    val: set[int] = set()
    for gi in order:
        g = groups[gi]
        if len(val) >= target:
            break
        if abs(len(val) + len(g) - target) <= abs(len(val) - target) or len(val) + len(g) <= target:
            val.update(g)
    return val


# ----------------------------------------------------------------------------- conversion
def coco_image_id(stem: str):
    return int(stem) if stem.isnumeric() else stem  # mirrors Ultralytics pred_to_json


def place(src: Path, dst: Path, mode: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        return
    if mode == "hardlink":
        try:
            os.link(src, dst)
            return
        except OSError:
            pass
    shutil.copy2(src, dst)


def convert_split(name, images, anns_by_img, img_dir, cat_index, out, mode, stats, check_size):
    """Write images/<name>, labels/<name>; return COCO GT dict for the split."""
    from PIL import Image

    gt_images, gt_anns = [], []
    seen_names = set()
    for im in images:
        fname = Path(im["file_name"]).name
        if fname in seen_names:
            raise FormatError(f"duplicate file name {fname} in split {name}")
        seen_names.add(fname)
        src = img_dir / fname
        if not src.exists():
            raise FormatError(f"image listed in JSON not found: {src}")
        w, h = int(im["width"]), int(im["height"])
        if check_size:
            with Image.open(src) as pil:
                if pil.size != (w, h):
                    stats["size_mismatch"].append(f"{fname}: json {w}x{h} vs file {pil.size[0]}x{pil.size[1]}")
        lines = []
        stem = Path(fname).stem
        for an in anns_by_img.get(im["id"], []):
            if an.get("iscrowd", 0):
                stats["skipped_iscrowd"] += 1
                continue
            x, y, bw, bh = (float(v) for v in an["bbox"])
            x0, y0 = max(0.0, x), max(0.0, y)
            x1, y1 = min(float(w), x + bw), min(float(h), y + bh)
            if x1 - x0 <= 1e-6 or y1 - y0 <= 1e-6:
                stats["skipped_degenerate"] += 1
                continue
            if (x0, y0, x1, y1) != (x, y, x + bw, y + bh):
                stats["clipped"] += 1
            c = cat_index[an["category_id"]]
            cx, cy = (x0 + x1) / 2 / w, (y0 + y1) / 2 / h
            lines.append(f"{c} {cx:.6f} {cy:.6f} {(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}")
            gt_anns.append({"id": len(gt_anns) + 1, "image_id": coco_image_id(stem), "category_id": c + 1,
                            "bbox": [x0, y0, x1 - x0, y1 - y0], "area": (x1 - x0) * (y1 - y0), "iscrowd": 0})
            stats["boxes"][name] += 1
        if not lines:
            stats["background_images"][name] += 1
        place(src, out / "images" / name / fname, mode)
        lab = out / "labels" / name / f"{stem}.txt"
        lab.parent.mkdir(parents=True, exist_ok=True)
        lab.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        gt_images.append({"id": coco_image_id(stem), "file_name": fname, "width": w, "height": h})
    return {"images": gt_images, "annotations": gt_anns}


def main() -> int:
    p = argparse.ArgumentParser(description="RUOD COCO-JSON -> YOLO with 15% near-duplicate-aware val split")
    p.add_argument("--raw", default=str(REPO_ROOT / "data" / "raw" / "ruod"))
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "processed" / "ruod"))
    p.add_argument("--train-json"), p.add_argument("--test-json")
    p.add_argument("--train-images"), p.add_argument("--test-images")
    p.add_argument("--val-frac", type=float, default=0.15)
    p.add_argument("--split-seed", type=int, default=0)
    p.add_argument("--dedup-threshold", type=int, default=5, help="max Hamming distance (of 64 bits); -1 disables")
    p.add_argument("--splits-dir", default=str(SPLITS_DIR))
    p.add_argument("--recompute-split", action="store_true", help="regenerate split files (changes the split: needs a DEC)")
    p.add_argument("--mode", choices=["copy", "hardlink"], default="hardlink")
    p.add_argument("--skip-size-check", action="store_true")
    p.add_argument("--allow-size-mismatch", action="store_true")
    a = p.parse_args()

    raw, out, splits_dir = Path(a.raw), Path(a.out), Path(a.splits_dir)
    if not raw.exists():
        raise FormatError(f"raw RUOD directory not found: {raw} (run scripts/download_ruod.py)")
    if bool(a.train_json) != bool(a.test_json):
        raise FormatError("give both --train-json and --test-json, or neither")
    tr_json, te_json = (Path(a.train_json), Path(a.test_json)) if a.train_json else discover_jsons(raw)
    tr, te = load_coco(tr_json), load_coco(te_json)

    cats_tr = sorted((c["id"], c["name"]) for c in tr["categories"])
    cats_te = sorted((c["id"], c["name"]) for c in te["categories"])
    if cats_tr != cats_te:
        raise FormatError(f"train/test categories differ:\n{cats_tr}\n{cats_te}")
    cat_index = {cid: i for i, (cid, _n) in enumerate(cats_tr)}  # contiguous 0..nc-1 by category id
    names = [n for _cid, n in cats_tr]
    print(f"{len(names)} classes (by category id): {names}")
    if len(names) != 10:
        print(f"WARNING: expected 10 RUOD classes, found {len(names)}; check before training (models use nc: 10)")

    tr_dir = find_image_dir(raw, tr, a.train_images)
    te_dir = find_image_dir(raw, te, a.test_images)
    print(f"train: {len(tr['images'])} images from {tr_dir}\ntest:  {len(te['images'])} images from {te_dir}")

    train_names = [Path(im["file_name"]).name for im in tr["images"]]
    test_names = {Path(im["file_name"]).name for im in te["images"]}
    overlap = test_names & set(train_names)
    if overlap:
        raise FormatError(f"{len(overlap)} file names appear in both official train and test, e.g. {sorted(overlap)[:3]}")

    val_file, train_file = splits_dir / "ruod_val.txt", splits_dir / "ruod_train.txt"
    split_manifest_path = splits_dir / "split_manifest.json"
    hashes = None
    if val_file.exists() and train_file.exists() and not a.recompute_split:
        val_names = set(val_file.read_text(encoding="utf-8").split())
        trn_names = set(train_file.read_text(encoding="utf-8").split())
        if val_names & trn_names or (val_names | trn_names) != set(train_names):
            raise FormatError("existing split files do not partition the official train set; investigate (no auto-fix)")
        print(f"reusing committed split: {len(trn_names)} train / {len(val_names)} val")
        split_info = json.loads(split_manifest_path.read_text(encoding="utf-8")) if split_manifest_path.exists() else {}
    else:
        print("computing dHash for near-duplicate grouping ...")
        hashes = np.array([dhash(tr_dir / n) for n in train_names], dtype=np.uint64)
        groups = group_near_duplicates(hashes, a.dedup_threshold)
        val_idx = choose_val(groups, len(train_names), a.val_frac, a.split_seed)
        val_names = {train_names[i] for i in val_idx}
        trn_names = set(train_names) - val_names
        splits_dir.mkdir(parents=True, exist_ok=True)
        val_file.write_text("\n".join(sorted(val_names)) + "\n", encoding="utf-8")
        train_file.write_text("\n".join(sorted(trn_names)) + "\n", encoding="utf-8")
        (splits_dir / "ruod_test.txt").write_text("\n".join(sorted(test_names)) + "\n", encoding="utf-8")
        sizes = Counter(len(g) for g in groups)
        split_info = {
            "rule": "DEC-003: 15% of official train, fixed seed, near-duplicate-aware (group-level)",
            "val_frac_target": a.val_frac, "split_seed": a.split_seed,
            "dedup": {"hash": "dHash 9x8 grayscale (INTER_AREA), 64 bit", "threshold_bits": a.dedup_threshold,
                      "groups": len(groups), "multi_image_groups": sum(1 for g in groups if len(g) > 1),
                      "largest_group": max(len(g) for g in groups), "group_size_histogram": dict(sorted(sizes.items()))},
            "counts": {"train": len(trn_names), "val": len(val_names), "test": len(test_names)},
            "source_json_sha256": {"train": sha256(tr_json), "test": sha256(te_json)},
            "class_names": names,
        }
        split_manifest_path.write_text(json.dumps(split_info, indent=2), encoding="utf-8")
        print(f"wrote split files to {splits_dir} (commit them): {len(trn_names)} train / {len(val_names)} val")

    # Train/test near-duplicate audit (report only; the official split is not modified)
    audit = "not run (split reused; pass --recompute-split or run with hashes)"
    if hashes is not None and a.dedup_threshold >= 0:
        te_list = sorted(test_names)
        te_hashes = np.array([dhash(te_dir / n) for n in te_list], dtype=np.uint64)
        hit = {i for i, _j in hamming_pairs(te_hashes, hashes, a.dedup_threshold, same=False)}
        audit = {"test_images_with_train_near_duplicate": len(hit), "threshold_bits": a.dedup_threshold,
                 "examples": [te_list[i] for i in sorted(hit)[:20]]}
        print(f"leakage audit: {len(hit)} test images have a near-duplicate in train (reported, not changed)")

    anns_tr, anns_te = defaultdict(list), defaultdict(list)
    for an in tr["annotations"]:
        anns_tr[an["image_id"]].append(an)
    for an in te["annotations"]:
        anns_te[an["image_id"]].append(an)
    stats = {"skipped_iscrowd": 0, "skipped_degenerate": 0, "clipped": 0, "size_mismatch": [],
             "boxes": Counter(), "background_images": Counter()}
    split_imgs = {
        "train": [im for im in tr["images"] if Path(im["file_name"]).name in trn_names],
        "val": [im for im in tr["images"] if Path(im["file_name"]).name in val_names],
        "test": list(te["images"]),
    }
    gts = {}
    for name, ims in split_imgs.items():
        src_dir, anns = (te_dir, anns_te) if name == "test" else (tr_dir, anns_tr)
        gts[name] = convert_split(name, ims, anns, src_dir, cat_index, out, a.mode, stats, not a.skip_size_check)
        print(f"{name}: {len(ims)} images, {stats['boxes'][name]} boxes, {stats['background_images'][name]} without boxes")
    if stats["size_mismatch"] and not a.allow_size_mismatch:
        raise FormatError(f"{len(stats['size_mismatch'])} JSON/image size mismatches, e.g. {stats['size_mismatch'][:3]} "
                          "(EXIF rotation?). Investigate; --allow-size-mismatch only with a recorded reason.")

    ann_dir = out / "annotations"
    ann_dir.mkdir(parents=True, exist_ok=True)
    cats = [{"id": i + 1, "name": n} for i, n in enumerate(names)]
    for name in ("val", "test"):
        ids = [im["id"] for im in gts[name]["images"]]
        if len({type(i) for i in ids}) > 1:
            print(f"WARNING: mixed numeric/non-numeric stems in {name}; COCO size metrics will be 'not measured'")
            continue
        (ann_dir / f"instances_{name}.json").write_text(
            json.dumps({**gts[name], "categories": cats}), encoding="utf-8")

    data_yaml = out / "ruod.yaml"
    lines = [f"# generated by scripts/prepare_ruod.py; do not edit", f"path: {out.resolve().as_posix()}",
             "train: images/train", "val: images/val", "test: images/test", "names:"]
    lines += [f"  {i}: {n}" for i, n in enumerate(names)]
    data_yaml.write_text("\n".join(lines) + "\n", encoding="utf-8")

    manifest = {"split": split_info, "leakage_audit_train_test": audit,
                "conversion": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in stats.items()
                               if k != "size_mismatch"},
                "size_mismatches": len(stats["size_mismatch"]),
                "source": {"train_json": str(tr_json), "test_json": str(te_json),
                           "train_images": str(tr_dir), "test_images": str(te_dir)},
                "class_names": names, "data_yaml": str(data_yaml)}
    (out / "prepare_manifest.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")
    print(f"done: {data_yaml}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
