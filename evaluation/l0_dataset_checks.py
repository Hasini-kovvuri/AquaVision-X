"""L0 dataset validation for the processed RUOD tree (Testing, TR-009).

DATA CHECKS ONLY: no model is built, loaded or evaluated. The test split is read as data only
(image decode, label statistics), exactly like the TR-005 leakage audit. Nothing is modified:
neither the data nor the split.

Checks (user request 2026-12-18, items 1-4; item 5 is the licence record in data/README.md):
  0. membership: split lists in ``configs/splits/ruod_{train,val,test}.txt`` are ground truth;
     listed images missing on disk, images on disk not in the list, images without a label file,
     label files without an image;
  1. full decode of every image with PIL (``open`` + ``load()``), raw and EXIF-transposed size,
     zero-size files, truncated files, decode errors with the error text;
  2. every label line: exactly 5 fields, integer class id in [0, nc), finite normalised cx, cy, w, h,
     box inside the image (strict and with eps tolerance), w > 0 and h > 0 (zero area);
     info only: boxes < 1 px wide or high in the decoded (EXIF-transposed) size, duplicate lines
     within a file, empty label files;
  3. per-class instance and image counts per split and in total, imbalance ratio (max/min);
  4. train-val exact (SHA256) and near duplicates (dHash <= frozen threshold). The dHash function
     and pair search are imported from ``scripts/prepare_ruod.py`` (as in ``evaluation/leakage_audit.py``),
     never reimplemented; the threshold is read from ``configs/splits/split_manifest.json``.

Usage (repo root):
    bash scripts/wsl.sh python evaluation/l0_dataset_checks.py
Outputs (not committed): runs/l0_checks/{l0_checks.json, manifest.json, class_counts.csv,
class_counts.md, decode_failures.csv, label_violations.csv, train_val_duplicates.csv, l0_checks.log}
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
for _p in (REPO_ROOT, SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

SPLITS = ("train", "val", "test")
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
EPS = 1e-6

# violation kinds (count toward the verdict) and info kinds (reported only)
VIOLATIONS = ("bad_field_count", "class_not_int", "class_out_of_range", "non_finite", "out_of_bounds_tol",
              "zero_area")
INFO = ("out_of_bounds_strict_only", "tiny_box_lt1px", "duplicate_line")


# ----------------------------------------------------------------------------- pure checks
def decode_image(path: Path) -> dict:
    """Fully decode one image with PIL. Never raises; failures are returned as ``ok=False``."""
    from PIL import Image, ImageOps

    path = Path(path)
    out = {"name": path.name, "ok": False, "size_bytes": None, "zero_size": False, "truncated": False,
           "w": None, "h": None, "w_exif": None, "h_exif": None, "exif_orientation": None, "mode": None,
           "format": None, "error": None}
    try:
        out["size_bytes"] = path.stat().st_size
    except OSError as e:
        out["error"] = f"stat failed: {type(e).__name__}: {e}"
        return out
    if out["size_bytes"] == 0:
        out["zero_size"] = True
        out["error"] = "zero-size file"
        return out
    try:
        with Image.open(path) as im:
            out["format"], out["mode"] = im.format, im.mode
            out["w"], out["h"] = im.size
            try:
                out["exif_orientation"] = im.getexif().get(0x0112)
            except Exception:  # noqa: BLE001  (corrupt EXIF block: info only)
                out["exif_orientation"] = "unreadable"
            im.load()  # full decode; raises on truncated / corrupt data
            tr = ImageOps.exif_transpose(im)
            out["w_exif"], out["h_exif"] = tr.size
        out["ok"] = True
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {e}"
        out["error"] = msg
        out["truncated"] = "truncated" in msg.lower()
    return out


def validate_label_lines(lines: list[str], img_wh: tuple[int, int] | None, nc: int, eps: float = EPS) -> dict:
    """Validate YOLO label lines. ``img_wh`` (decoded, EXIF-transposed) is used for the tiny-box info only.

    Returns ``{"n_boxes", "classes" (list of valid class ids), "issues": [(line_no, kind, text)]}``.
    Blank lines are ignored. A line with a violation is not counted as a box.
    """
    issues: list[tuple[int, str, str]] = []
    classes: list[int] = []
    seen: Counter = Counter()
    for ln, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        seen[line] += 1
        if seen[line] == 2:
            issues.append((ln, "duplicate_line", line))
        parts = line.split()
        if len(parts) != 5:
            issues.append((ln, "bad_field_count", line))
            continue
        try:
            cls_f = float(parts[0])
        except ValueError:
            issues.append((ln, "class_not_int", line))
            continue
        if not math.isfinite(cls_f) or cls_f != int(cls_f) or not parts[0].lstrip("-").isdigit():
            issues.append((ln, "class_not_int", line))
            continue
        cls = int(parts[0])
        try:
            cx, cy, w, h = (float(v) for v in parts[1:])
        except ValueError:
            issues.append((ln, "non_finite", line))
            continue
        bad = False
        if not (0 <= cls < nc):
            issues.append((ln, "class_out_of_range", line))
            bad = True
        if not all(math.isfinite(v) for v in (cx, cy, w, h)):
            issues.append((ln, "non_finite", line))
            continue
        if w <= 0 or h <= 0:
            issues.append((ln, "zero_area", line))
            bad = True
        x1, y1, x2, y2 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        strict_out = x1 < 0 or y1 < 0 or x2 > 1 or y2 > 1
        tol_out = x1 < -eps or y1 < -eps or x2 > 1 + eps or y2 > 1 + eps
        if tol_out:
            issues.append((ln, "out_of_bounds_tol", line))
            bad = True
        elif strict_out:
            issues.append((ln, "out_of_bounds_strict_only", line))
        if img_wh is not None and w > 0 and h > 0 and (w * img_wh[0] < 1 or h * img_wh[1] < 1):
            issues.append((ln, "tiny_box_lt1px", line))
        if not bad:
            classes.append(cls)
    return {"n_boxes": len(classes), "classes": classes, "issues": issues}


def membership(listed: list[str], img_dir: Path, lab_dir: Path) -> dict:
    on_disk = {p.name for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS} \
        if img_dir.is_dir() else set()
    labels = {p.stem for p in lab_dir.iterdir() if p.is_file() and p.suffix == ".txt"} if lab_dir.is_dir() else set()
    lset = set(listed)
    present = sorted(lset & on_disk)
    return {
        "listed": len(listed), "listed_duplicates": len(listed) - len(lset), "on_disk": len(on_disk),
        "missing_images": sorted(lset - on_disk), "unlisted_images": sorted(on_disk - lset),
        "images_without_label": sorted(n for n in present if Path(n).stem not in labels),
        "labels_without_image": sorted(labels - {Path(n).stem for n in on_disk}),
        "present": present,
    }


def class_table(per_split: dict[str, dict[str, Counter]], names: list[str]) -> list[dict]:
    """Rows per class: instances/images per split and total, sorted by total instances (desc)."""
    rows = []
    for c, name in enumerate(names):
        r = {"class_id": c, "name": name}
        for s in per_split:
            r[f"{s}_instances"] = per_split[s]["instances"].get(c, 0)
            r[f"{s}_images"] = per_split[s]["images"].get(c, 0)
        r["total_instances"] = sum(per_split[s]["instances"].get(c, 0) for s in per_split)
        r["total_images"] = sum(per_split[s]["images"].get(c, 0) for s in per_split)
        rows.append(r)
    tot = sum(r["total_instances"] for r in rows)
    for r in rows:
        r["total_share_pct"] = round(100.0 * r["total_instances"] / tot, 2) if tot else 0.0
    return sorted(rows, key=lambda r: (-r["total_instances"], r["class_id"]))


def imbalance(rows: list[dict], key: str) -> float | None:
    vals = [r[key] for r in rows]
    return round(max(vals) / min(vals), 2) if vals and min(vals) > 0 else None


def train_val_duplicates(tr_names, tr_sha, tr_dh, va_names, va_sha, va_dh, thr: int) -> dict:
    import prepare_ruod

    by_sha = defaultdict(list)
    for j, s in enumerate(va_sha):
        by_sha[s].append(j)
    exact = {(i, j) for i, s in enumerate(tr_sha) for j in by_sha.get(s, [])}
    near = set(prepare_ruod.hamming_pairs(tr_dh, va_dh, thr, same=False)) if len(tr_names) and len(va_names) else set()
    pairs = []
    for i, j in sorted(exact | near):
        d = bin(int(tr_dh[i]) ^ int(va_dh[j])).count("1")
        pairs.append({"train": tr_names[i], "val": va_names[j], "exact_sha256": (i, j) in exact,
                      "near_dhash": (i, j) in near, "dhash_dist": d})
    return {
        "threshold_bits": thr, "exact_pairs": len(exact), "near_pairs": len(near), "union_pairs": len(pairs),
        "val_images_exact": len({j for _, j in exact}), "val_images_near": len({j for _, j in near}),
        "val_images_any": len({j for _, j in exact | near}),
        "train_images_any": len({i for i, _ in exact | near}), "pairs": pairs,
    }


# ----------------------------------------------------------------------------- I/O
def read_names(path: Path) -> list[str]:
    return [n for n in Path(path).read_text(encoding="utf-8").split()]


def class_names(yaml_path: Path) -> list[str]:
    import yaml

    d = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))["names"]
    return [d[k] for k in sorted(d)] if isinstance(d, dict) else list(d)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def md_table(rows: list[dict], splits, imb: dict) -> str:
    head = "| # | id | class | " + " | ".join(f"{s} inst | {s} img" for s in splits) + \
           " | total inst | total img | share % |"
    sep = "|" + "---|" * (3 + 2 * len(splits) + 3)
    body = []
    for k, r in enumerate(rows, 1):
        body.append(f"| {k} | {r['class_id']} | {r['name']} | " +
                    " | ".join(f"{r[f'{s}_instances']} | {r[f'{s}_images']}" for s in splits) +
                    f" | {r['total_instances']} | {r['total_images']} | {r['total_share_pct']} |")
    tot = "| | | **total** | " + " | ".join(
        f"{sum(r[f'{s}_instances'] for r in rows)} | -" for s in splits) + \
        f" | {sum(r['total_instances'] for r in rows)} | - | 100 |"
    foot = "\n".join(f"- imbalance ratio (max/min) {k}: {v}" for k, v in imb.items())
    return "\n".join([head, sep, *body, tot]) + "\n\n" + foot + \
        "\n\n'img' = number of images containing at least one instance of the class (an image counts once per class).\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="RUOD L0 dataset checks (data only, no model)")
    p.add_argument("--data-root", default=str(REPO_ROOT / "data" / "processed" / "ruod"))
    p.add_argument("--splits-dir", default=str(REPO_ROOT / "configs" / "splits"))
    p.add_argument("--out-dir", default=str(REPO_ROOT / "runs" / "l0_checks"))
    p.add_argument("--eps", type=float, default=EPS)
    a = p.parse_args(argv)
    from training.env_info import env_info, git_info  # recorded before any output is written

    import numpy as np
    import prepare_ruod

    t0 = time.time()
    git = git_info()
    data_root, splits_dir, out = Path(a.data_root), Path(a.splits_dir), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    log_lines: list[str] = []

    def log(msg):
        print(msg, flush=True)
        log_lines.append(msg)

    names = class_names(data_root / "ruod.yaml")
    nc = len(names)
    thr = int(json.loads((splits_dir / "split_manifest.json").read_text(encoding="utf-8"))["dedup"]["threshold_bits"])
    log(f"git {git['commit']} dirty={git['dirty']}; nc={nc}; eps={a.eps}; dHash thr={thr}")

    result = {"membership": {}, "decode": {}, "labels": {}, "classes": {}}
    decode_failures, violations = [], []
    per_split_counts = {}
    hashes = {}
    for s in SPLITS:
        listed = read_names(splits_dir / f"ruod_{s}.txt")
        img_dir, lab_dir = data_root / "images" / s, data_root / "labels" / s
        m = membership(listed, img_dir, lab_dir)
        result["membership"][s] = {k: (v if isinstance(v, int) else {"count": len(v), "items": v[:50]})
                                   for k, v in m.items() if k != "present"}
        log(f"[{s}] listed {m['listed']}, on disk {m['on_disk']}, missing {len(m['missing_images'])}, "
            f"unlisted {len(m['unlisted_images'])}, no-label {len(m['images_without_label'])}, "
            f"orphan labels {len(m['labels_without_image'])}")
        dec = Counter()
        exif_orient = Counter()
        sizes = Counter()
        lab = Counter()
        inst, imgs = Counter(), Counter()
        sha_l, dh_l, nm_l = [], [], []
        for k, n in enumerate(m["present"]):
            d = decode_image(img_dir / n)
            dec["ok" if d["ok"] else "failed"] += 1
            dec["zero_size"] += d["zero_size"]
            dec["truncated"] += d["truncated"]
            exif_orient[str(d["exif_orientation"])] += 1
            if d["ok"] and (d["w"], d["h"]) != (d["w_exif"], d["h_exif"]):
                dec["exif_transposed_size_differs"] += 1
            if d["ok"]:
                sizes[f"{d['w_exif']}x{d['h_exif']}"] += 1
            else:
                decode_failures.append({"split": s, **d})
            lp = lab_dir / (Path(n).stem + ".txt")
            if lp.is_file():
                text = lp.read_text(encoding="utf-8", errors="replace")
                if not text.strip():
                    lab["empty_label_files"] += 1
                wh = (d["w_exif"], d["h_exif"]) if d["ok"] else None
                r = validate_label_lines(text.splitlines(), wh, nc, a.eps)
                lab["label_files"] += 1
                lab["boxes_valid"] += r["n_boxes"]
                lab["lines"] += sum(1 for x in text.splitlines() if x.strip())
                for ln, kind, line in r["issues"]:
                    lab[kind] += 1
                    violations.append({"split": s, "image": n, "line_no": ln, "kind": kind,
                                       "severity": "violation" if kind in VIOLATIONS else "info", "line": line})
                if any(kind in VIOLATIONS for _, kind, _ in r["issues"]):
                    lab["files_with_violations"] += 1
                inst.update(r["classes"])
                imgs.update(set(r["classes"]))
            if s in ("train", "val") and d["ok"]:
                nm_l.append(n)
                sha_l.append(sha256_file(img_dir / n))
                dh_l.append(prepare_ruod.dhash(img_dir / n))
            if (k + 1) % 1000 == 0:
                log(f"  [{s}] {k + 1}/{len(m['present'])} ({time.time() - t0:.0f} s)")
        result["decode"][s] = {**{k: dec.get(k, 0) for k in ("ok", "failed", "zero_size", "truncated",
                                                              "exif_transposed_size_differs")},
                               "exif_orientation_tag": dict(exif_orient), "n_distinct_sizes": len(sizes),
                               "top_sizes": dict(sizes.most_common(10))}
        result["labels"][s] = {k: lab.get(k, 0) for k in ("label_files", "lines", "boxes_valid", "empty_label_files",
                                                           "files_with_violations", *VIOLATIONS, *INFO)}
        per_split_counts[s] = {"instances": inst, "images": imgs}
        if s in ("train", "val"):
            hashes[s] = (nm_l, sha_l, np.array(dh_l, dtype=np.uint64))
        log(f"[{s}] decode {result['decode'][s]['ok']} ok / {result['decode'][s]['failed']} failed; "
            f"labels {json.dumps(result['labels'][s])}")

    rows = class_table(per_split_counts, names)
    imb = {"total_instances": imbalance(rows, "total_instances"), "total_images": imbalance(rows, "total_images"),
           **{f"{s}_instances": imbalance(rows, f"{s}_instances") for s in SPLITS}}
    result["classes"] = {"rows": rows, "imbalance_max_over_min": imb}
    tv = train_val_duplicates(*hashes["train"], *hashes["val"], thr)
    result["train_val_duplicates"] = {k: v for k, v in tv.items() if k != "pairs"}
    log(f"train-val duplicates: {json.dumps(result['train_val_duplicates'])}")

    n_viol = sum(result["labels"][s][k] for s in SPLITS for k in VIOLATIONS)
    n_member = sum(result["membership"][s][k]["count"] for s in SPLITS
                   for k in ("missing_images", "unlisted_images", "images_without_label", "labels_without_image"))
    result["summary"] = {
        "decode_failed": sum(result["decode"][s]["failed"] for s in SPLITS),
        "label_violations": n_viol, "membership_problems": n_member,
        "train_val_exact_pairs": tv["exact_pairs"], "train_val_near_pairs": tv["near_pairs"],
        "elapsed_s": round(time.time() - t0, 1),
    }
    log(f"summary: {json.dumps(result['summary'])}")

    fields = ["class_id", "name", *[f"{s}_{k}" for s in SPLITS for k in ("instances", "images")],
              "total_instances", "total_images", "total_share_pct"]
    write_csv(out / "class_counts.csv", rows, fields)
    (out / "class_counts.md").write_text(md_table(rows, SPLITS, imb), encoding="utf-8", newline="\n")
    write_csv(out / "decode_failures.csv", decode_failures,
              ["split", "name", "size_bytes", "zero_size", "truncated", "error"])
    write_csv(out / "label_violations.csv", violations, ["split", "image", "line_no", "kind", "severity", "line"])
    write_csv(out / "train_val_duplicates.csv", tv["pairs"], ["train", "val", "exact_sha256", "near_dhash",
                                                                "dhash_dist"])
    manifest = {
        "command": "bash scripts/wsl.sh python evaluation/l0_dataset_checks.py" +
                   ("".join(" " + x for x in (argv if argv is not None else sys.argv[1:]))),
        "git": git, "env": env_info(), "data_root": str(data_root), "eps": a.eps, "dhash_threshold_bits": thr,
        "dhash_impl": "scripts/prepare_ruod.py::dhash + hamming_pairs (imported)",
        "split_sha256": {f.name: sha256_file(f) for f in sorted(splits_dir.glob("*")) if f.is_file()},
        "prepare_manifest_sha256": sha256_file(data_root / "prepare_manifest.json")
        if (data_root / "prepare_manifest.json").exists() else None,
        "ruod_yaml_sha256": sha256_file(data_root / "ruod.yaml"),
        "script_sha256": sha256_file(Path(__file__)),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True), encoding="utf-8")
    (out / "l0_checks.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8")
    (out / "l0_checks.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
