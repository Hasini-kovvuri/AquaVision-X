"""RUOD train/val -> test leakage audit and the DEC-016 clean test subset (Testing, TR-005).

DATA AUDIT ONLY: no model is built, loaded or evaluated. The script reads image bytes and YOLO
label files of the processed RUOD tree (train, val and test) and compares every official test
image against every AVX train and val image.

* exact duplicate  = SHA256 of the image file bytes is equal;
* near duplicate   = dHash Hamming distance <= the frozen audit threshold. The dHash function and the
  pair search are imported from ``scripts/prepare_ruod.py`` (``dhash``, ``hamming_pairs``), never
  reimplemented; the threshold is read from the frozen split record
  ``configs/splits/split_manifest.json`` (``dedup.threshold_bits``).

Clean test subset (DEC-016) = official test minus the union of exact and near duplicates of
train U val. The official split is not changed. Annotation pairs are compared on the processed YOLO
labels (normalised xywh), see ``classify_label_pair``.

Usage (repo root):
    bash scripts/wsl.sh python evaluation/leakage_audit.py
Outputs:
    evaluation/clean_test_subset/ruod_test_clean.txt   (committed name list, not data)
    evaluation/clean_test_subset/README.md             (definition, counts, SHA256, command, commit)
    runs/leakage_audit/audit.json, runs/leakage_audit/audit.log   (full per-pair details; not committed)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_ruod  # noqa: E402  (frozen dHash + pair search; DEC-016 "frozen audit setting")

dhash = prepare_ruod.dhash
hamming_pairs = prepare_ruod.hamming_pairs

LABEL_CATEGORIES = ("identical", "match_iou", "box_count_differs", "class_mismatch", "box_mismatch")
LABEL_CATEGORY_TEXT = {
    "identical": "identical labels (same multiset of class + xywh rows)",
    "match_iou": "same classes, boxes match one-to-one at IoU >= thr (greedy)",
    "box_count_differs": "different box count",
    "class_mismatch": "same box count, different class multiset",
    "box_mismatch": "same classes, at least one box without an IoU >= thr partner",
}


# ----------------------------------------------------------------------------- small helpers
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def read_names(path: Path) -> list[str]:
    return sorted(Path(path).read_text(encoding="utf-8").split())


def frozen_threshold(split_manifest: Path) -> int:
    info = json.loads(Path(split_manifest).read_text(encoding="utf-8"))
    return int(info["dedup"]["threshold_bits"])


def read_yolo_labels(path: Path) -> list[tuple[int, float, float, float, float]]:
    """Rows (cls, x, y, w, h) of a YOLO label file; a missing or empty file means no boxes."""
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts:
            continue
        if len(parts) != 5:
            raise ValueError(f"{path}: expected 5 fields per row, got {line!r}")
        rows.append((int(parts[0]), *(float(v) for v in parts[1:])))
    return rows


def iou_xywh(a, b) -> float:
    ax0, ay0, ax1, ay1 = a[0] - a[2] / 2, a[1] - a[3] / 2, a[0] + a[2] / 2, a[1] + a[3] / 2
    bx0, by0, bx1, by1 = b[0] - b[2] / 2, b[1] - b[3] / 2, b[0] + b[2] / 2, b[1] + b[3] / 2
    iw, ih = max(0.0, min(ax1, bx1) - max(ax0, bx0)), max(0.0, min(ay1, by1) - max(ay0, by0))
    inter = iw * ih
    union = a[2] * a[3] + b[2] * b[3] - inter
    return inter / union if union > 0 else 0.0


def classify_label_pair(test_rows, ref_rows, iou_thr: float = 0.9) -> dict:
    """Compare two YOLO label sets (normalised xywh). Checks in this order:

    identical -> box_count_differs -> class_mismatch -> match_iou / box_mismatch.
    Box matching is one-to-one and greedy (highest IoU first) within each class.
    """
    t, r = sorted(test_rows), sorted(ref_rows)
    out = {"n_test": len(t), "n_ref": len(r)}
    if t == r:
        return {**out, "category": "identical", "min_matched_iou": 1.0 if t else None, "unmatched": 0}
    if len(t) != len(r):
        return {**out, "category": "box_count_differs", "min_matched_iou": None, "unmatched": None}
    if Counter(x[0] for x in t) != Counter(x[0] for x in r):
        return {**out, "category": "class_mismatch", "min_matched_iou": None, "unmatched": None}
    cand = []
    for i, a in enumerate(t):
        for j, b in enumerate(r):
            if a[0] == b[0]:
                cand.append((iou_xywh(a[1:], b[1:]), i, j))
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    used_t, used_r, ious = set(), set(), []
    for v, i, j in cand:
        if v < iou_thr:
            break
        if i in used_t or j in used_r:
            continue
        used_t.add(i), used_r.add(j), ious.append(v)
    unmatched = len(t) - len(used_t)
    cat = "match_iou" if unmatched == 0 else "box_mismatch"
    return {**out, "category": cat, "min_matched_iou": round(min(ious), 6) if ious else None, "unmatched": unmatched}


def hash_images(img_dir: Path, names: list[str]) -> tuple[list[str], np.ndarray]:
    shas = [sha256_file(img_dir / n) for n in names]
    dh = np.array([dhash(img_dir / n) for n in names], dtype=np.uint64)
    return shas, dh


def popcount64(x: int) -> int:
    return bin(int(x)).count("1")


# ----------------------------------------------------------------------------- core audit (pure, testable)
def audit(test: dict, refs: dict[str, dict], thr: int, iou_thr: float = 0.9) -> dict:
    """``test`` and each ``refs[split]``: dict with names, sha (list), dh (uint64 array), labels (name -> rows).

    Returns per-image flags, counts, pairs (with label categories) and the clean list.
    """
    t_names, t_sha, t_dh = test["names"], test["sha"], test["dh"]
    flags = {n: {"exact": set(), "near": set()} for n in t_names}  # sets of ref splits
    pairs = []  # dicts: test, ref, ref_split, kind, dhash_dist
    for split in sorted(refs):
        ref = refs[split]
        by_sha = defaultdict(list)
        for j, s in enumerate(ref["sha"]):
            by_sha[s].append(j)
        exact_pairs = set()
        for i, s in enumerate(t_sha):
            for j in by_sha.get(s, []):
                exact_pairs.add((i, j))
                flags[t_names[i]]["exact"].add(split)
        near_pairs = set(hamming_pairs(t_dh, ref["dh"], thr, same=False)) if len(ref["names"]) else set()
        for i, j in near_pairs:
            flags[t_names[i]]["near"].add(split)
        for i, j in sorted(exact_pairs | near_pairs):
            d = popcount64(int(t_dh[i]) ^ int(ref["dh"][j]))
            kind = "exact" if (i, j) in exact_pairs else "near"
            pairs.append({"test": t_names[i], "ref": ref["names"][j], "ref_split": split, "kind": kind,
                          "dhash_dist": d, "in_near_set": (i, j) in near_pairs})
    for p in pairs:
        lab = classify_label_pair(test["labels"].get(p["test"], []), refs[p["ref_split"]]["labels"].get(p["ref"], []),
                                  iou_thr)
        p.update(lab)
    pairs.sort(key=lambda p: (p["test"], p["ref_split"], p["ref"]))

    exact = {n for n, f in flags.items() if f["exact"]}
    near = {n for n, f in flags.items() if f["near"]}
    union = exact | near
    clean = sorted(set(t_names) - union)
    per_split = {}
    for split in sorted(refs):
        e = {n for n, f in flags.items() if split in f["exact"]}
        nr = {n for n, f in flags.items() if split in f["near"]}
        per_split[split] = {"exact": len(e), "near": len(nr), "exact_only": len(e - nr), "near_only": len(nr - e),
                            "both": len(e & nr), "union": len(e | nr)}
    splits = sorted(refs)
    if len(splits) == 2:
        a, b = splits
        ua = {n for n, f in flags.items() if a in f["exact"] | f["near"]}
        ub = {n for n, f in flags.items() if b in f["exact"] | f["near"]}
        per_split["union_overlap"] = {f"{a}_only": len(ua - ub), f"{b}_only": len(ub - ua), "both_splits": len(ua & ub)}

    def tally(kind):
        c = Counter(p["category"] for p in pairs if p["kind"] == kind)
        return {k: c.get(k, 0) for k in LABEL_CATEGORIES}

    return {
        "counts": {"test_total": len(t_names), "exact": len(exact), "near": len(near),
                   "exact_only": len(exact - near), "near_only": len(near - exact), "both": len(exact & near),
                   "union": len(union), "clean": len(clean)},
        "exact_subset_of_near": exact <= near,
        "exact_not_near": sorted(exact - near),
        "per_ref_split": per_split,
        "pairs": pairs,
        "pair_counts": {"exact": sum(p["kind"] == "exact" for p in pairs), "near": sum(p["kind"] == "near" for p in pairs)},
        "exact_pairs_max_dhash_dist": max((p["dhash_dist"] for p in pairs if p["kind"] == "exact"), default=None),
        "label_categories": {"exact": tally("exact"), "near": tally("near")},
        "union_names": sorted(union),
        "clean": clean,
    }


def internal_test_duplicates(names, shas, dh, thr) -> dict:
    by_sha = defaultdict(list)
    for n, s in zip(names, shas):
        by_sha[s].append(n)
    groups = [sorted(v) for v in by_sha.values() if len(v) > 1]
    near = list(hamming_pairs(dh, dh, thr, same=True))
    in_near = {names[i] for i, _ in near} | {names[j] for _, j in near}
    return {"exact_groups": len(groups), "images_in_exact_groups": sum(len(g) for g in groups),
            "distinct_hashes_repeated": len(groups), "near_pairs": len(near), "images_in_near_pairs": len(in_near),
            "exact_group_examples": sorted(groups)[:10]}


# ----------------------------------------------------------------------------- I/O wrapper
def git_head() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def git_dirty() -> bool | None:
    try:
        # checked before any output is written; the generated clean-subset folder itself is excluded
        out = subprocess.run(["git", "status", "--porcelain", "--", "evaluation", "scripts", "configs", "tests",
                              ":(exclude)evaluation/clean_test_subset"], cwd=REPO_ROOT,
                             capture_output=True, text=True, check=True).stdout
        return bool(out.strip())
    except Exception:  # noqa: BLE001
        return None


def load_split(data_root: Path, split: str, names: list[str]) -> dict:
    img_dir, lab_dir = data_root / "images" / split, data_root / "labels" / split
    missing = [n for n in names if not (img_dir / n).is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} {split} images missing under {img_dir}, e.g. {missing[:3]}")
    shas, dh = hash_images(img_dir, names)
    labels = {n: read_yolo_labels(lab_dir / (Path(n).stem + ".txt")) for n in names}
    return {"names": names, "sha": shas, "dh": dh, "labels": labels}


def write_readme(path: Path, res: dict, meta: dict) -> None:
    c, ps = res["counts"], res["per_ref_split"]
    lc = res["label_categories"]
    rows = "\n".join(f"| {LABEL_CATEGORY_TEXT[k]} | {lc['exact'][k]} | {lc['near'][k]} |" for k in LABEL_CATEGORIES)
    text = f"""# RUOD clean test subset (DEC-016)

Name list only (no images, no labels). Generated by `evaluation/leakage_audit.py`; full per-pair
details are in `runs/leakage_audit/audit.json` (not committed). Report: TR-005
(`docs/test_reports/TR-005.md`).

## Definition (DEC-016)
Clean test subset = official RUOD test ({c['test_total']} images) minus every test image that is an
**exact duplicate** (SHA256 of the file bytes) **or** a **near-duplicate** (dHash, `scripts/prepare_ruod.py`
`dhash`, Hamming distance <= {meta['threshold_bits']} of 64 bits, threshold read from
`configs/splits/split_manifest.json`) of any image in the AVX train or val split. It is a
secondary analysis: the official test split stays the primary test set and is unchanged.

## File
- `ruod_test_clean.txt`: {c['clean']} names, sorted, one per line, LF, trailing newline
- SHA256: `{meta['clean_sha256']}`

## Counts (test images)
| exact | near | exact only | near only | both | union | clean |
|---|---|---|---|---|---|---|
| {c['exact']} | {c['near']} | {c['exact_only']} | {c['near_only']} | {c['both']} | {c['union']} | {c['clean']} |

Per reference split: train union {ps['train']['union']} (exact {ps['train']['exact']}, near {ps['train']['near']}),
val union {ps['val']['union']} (exact {ps['val']['exact']}, near {ps['val']['near']}).

## Annotation comparison of duplicate pairs (processed YOLO labels, IoU >= {meta['iou_thr']})
"exact" pairs are byte-identical; "near" pairs are within the dHash threshold but not byte-identical
(a label difference there may be legitimate if the images differ, e.g. crop or shift).

| category | exact pairs | near pairs |
|---|---|---|
{rows}

## Provenance
- Command: `{meta['command']}`
- Script commit: `{meta['git_head']}` (tracked tree under evaluation/scripts/configs/tests dirty at start: {meta['git_dirty_eval_scripts_configs_tests_at_start']})
- Data root: `{meta['data_root']}`
- Split files SHA256: {', '.join(f"`{k}` {v}" for k, v in meta['split_sha256'].items())}
- `scripts/prepare_ruod.py` SHA256: `{meta['prepare_ruod_sha256']}`

## Links
- Depends on: DEC-016 (`docs/tracking/decisions.md#dec-016`), RISK-012, `scripts/prepare_ruod.py`, `configs/splits/`
- Used by: TR-005 (`docs/test_reports/TR-005.md`), `docs/paper/methods_log.md`
"""
    path.write_text(text, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="RUOD leakage audit + DEC-016 clean test subset (data only)")
    p.add_argument("--data-root", default=str(REPO_ROOT / "data" / "processed" / "ruod"))
    p.add_argument("--splits-dir", default=str(REPO_ROOT / "configs" / "splits"))
    p.add_argument("--iou", type=float, default=0.9)
    p.add_argument("--out-dir", default=str(REPO_ROOT / "runs" / "leakage_audit"))
    p.add_argument("--clean-dir", default=str(REPO_ROOT / "evaluation" / "clean_test_subset"))
    a = p.parse_args(argv)
    t0 = time.time()
    dirty_at_start = git_dirty()
    data_root, splits_dir = Path(a.data_root), Path(a.splits_dir)
    out_dir, clean_dir = Path(a.out_dir), Path(a.clean_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)
    log_lines = []

    def log(msg):
        print(msg, flush=True)
        log_lines.append(msg)

    thr = frozen_threshold(splits_dir / "split_manifest.json")
    split_files = {s: splits_dir / f"ruod_{s}.txt" for s in ("train", "val", "test")}
    names = {s: read_names(f) for s, f in split_files.items()}
    log(f"threshold (frozen, split_manifest.json dedup.threshold_bits) = {thr}; IoU thr = {a.iou}")
    log(f"split sizes: " + ", ".join(f"{s} {len(v)}" for s, v in names.items()))
    data = {}
    for s in ("train", "val", "test"):
        log(f"hashing {s} ({len(names[s])} images) ...")
        data[s] = load_split(data_root, s, names[s])
    res = audit(data["test"], {"train": data["train"], "val": data["val"]}, thr, a.iou)
    internal = internal_test_duplicates(names["test"], data["test"]["sha"], data["test"]["dh"], thr)
    tv_exact = len(set(data["train"]["sha"]) & set(data["val"]["sha"]))

    c = res["counts"]
    assert c["exact_only"] + c["near_only"] + c["both"] == c["union"], "arithmetic: exact_only+near_only+both != union"
    assert c["clean"] == c["test_total"] - c["union"], "arithmetic: clean != test - union"
    assert set(res["clean"]).isdisjoint(res["union_names"])

    clean_txt = clean_dir / "ruod_test_clean.txt"
    clean_txt.write_text("\n".join(res["clean"]) + "\n", encoding="utf-8", newline="\n")
    clean_sha = sha256_file(clean_txt)
    meta = {
        "command": "bash scripts/wsl.sh python evaluation/leakage_audit.py" + (" " + " ".join(argv) if argv else
                                                                               (" " + " ".join(sys.argv[1:]) if sys.argv[1:] else "")),
        "git_head": git_head(), "git_dirty_eval_scripts_configs_tests_at_start": dirty_at_start,
        "data_root": str(data_root), "threshold_bits": thr, "iou_thr": a.iou,
        "dhash_impl": "scripts/prepare_ruod.py::dhash (9x8 grayscale INTER_AREA, 64 bit), hamming_pairs",
        "split_sha256": {f.name: sha256_file(f) for f in [*split_files.values(), splits_dir / "split_manifest.json"]},
        "prepare_ruod_sha256": sha256_file(SCRIPTS_DIR / "prepare_ruod.py"),
        "prepare_manifest_sha256": sha256_file(data_root / "prepare_manifest.json")
        if (data_root / "prepare_manifest.json").exists() else None,
        "clean_list": str(clean_txt.relative_to(REPO_ROOT)) if clean_txt.is_relative_to(REPO_ROOT) else str(clean_txt),
        "clean_sha256": clean_sha, "python": platform.python_version(),
    }
    write_readme(clean_dir / "README.md", res, meta)

    log(f"counts: {json.dumps(c)}")
    log(f"exact subset of near: {res['exact_subset_of_near']} (exact-not-near: {res['exact_not_near'][:10]})")
    log(f"max dHash distance over exact pairs: {res['exact_pairs_max_dhash_dist']}")
    log(f"per reference split: {json.dumps(res['per_ref_split'])}")
    log(f"pairs: {json.dumps(res['pair_counts'])}")
    log(f"label categories: {json.dumps(res['label_categories'])}")
    log(f"test-internal duplicates (info only): {json.dumps({k: v for k, v in internal.items() if k != 'exact_group_examples'})}")
    log(f"train<->val byte-identical distinct hashes (info only): {tv_exact}")
    log(f"clean list {meta['clean_list']}: {c['clean']} names, sha256 {clean_sha}")
    log(f"elapsed {time.time() - t0:.1f} s")

    payload = {"meta": meta, **{k: v for k, v in res.items()}, "test_internal": internal,
               "train_val_exact_distinct_hashes": tv_exact}
    (out_dir / "audit.json").write_text(json.dumps(payload, indent=1, sort_keys=True), encoding="utf-8")
    (out_dir / "audit.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
