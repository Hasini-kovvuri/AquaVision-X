"""L1 tests for evaluation/leakage_audit.py (Testing, TR-005). Tiny synthetic images only; never RUOD data."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from evaluation import leakage_audit as la

pytestmark = pytest.mark.l1


def _png(path: Path, arr: np.ndarray) -> Path:
    import cv2

    assert cv2.imwrite(str(path), arr)
    return path


def _gradient(seed: int, h: int = 48, w: int = 64) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return (rng.random((h, w)) * 255).astype(np.uint8)


def _split(tmp: Path, name: str, imgs: dict[str, np.ndarray], labels: dict[str, list] | None = None) -> dict:
    d = tmp / name
    d.mkdir()
    names = sorted(imgs)
    for n in names:
        _png(d / n, imgs[n])
    shas, dh = la.hash_images(d, names)
    return {"names": names, "sha": shas, "dh": dh, "labels": labels or {}}


@pytest.fixture()
def scenario(tmp_path):
    base_a, base_b, other = _gradient(1), _gradient(2), _gradient(3)
    near_b = base_b.copy()
    near_b[0, 0] = 255 - near_b[0, 0]  # one pixel changed: different bytes, same/near dHash
    train = _split(tmp_path, "train", {"tr_a.png": base_a, "tr_x.png": _gradient(10)})
    val = _split(tmp_path, "val", {"va_b.png": base_b})
    test = _split(tmp_path, "test", {"te_exact.png": base_a, "te_near.png": near_b, "te_clean.png": other})
    return train, val, test


def test_dhash_is_the_prepare_ruod_function():
    import prepare_ruod

    assert la.dhash is prepare_ruod.dhash and la.hamming_pairs is prepare_ruod.hamming_pairs


def test_frozen_threshold_read_from_manifest():
    assert la.frozen_threshold(la.REPO_ROOT / "configs" / "splits" / "split_manifest.json") == 5


def test_exact_duplicate_counted_in_exact_and_union(scenario):
    train, val, test = scenario
    assert test["sha"][test["names"].index("te_exact.png")] == train["sha"][train["names"].index("tr_a.png")]
    res = la.audit(test, {"train": train, "val": val}, thr=5)
    assert "te_exact.png" in res["union_names"]
    assert res["counts"]["exact"] == 1 and res["counts"]["both"] == 1 and res["counts"]["exact_only"] == 0
    assert res["exact_subset_of_near"] is True
    assert res["exact_pairs_max_dhash_dist"] == 0
    assert res["per_ref_split"]["train"]["exact"] == 1 and res["per_ref_split"]["val"]["exact"] == 0


def test_near_only_counted(scenario):
    train, val, test = scenario
    i = test["names"].index("te_near.png")
    assert test["sha"][i] != val["sha"][0]
    res = la.audit(test, {"train": train, "val": val}, thr=5)
    assert res["counts"]["near_only"] == 1
    assert res["per_ref_split"]["val"] == {"exact": 0, "near": 1, "exact_only": 0, "near_only": 1, "both": 0,
                                           "union": 1}
    near_pairs = [p for p in res["pairs"] if p["kind"] == "near"]
    assert [(p["test"], p["ref"], p["ref_split"]) for p in near_pairs] == [("te_near.png", "va_b.png", "val")]


def test_clean_is_test_minus_union(scenario):
    train, val, test = scenario
    res = la.audit(test, {"train": train, "val": val}, thr=5)
    c = res["counts"]
    assert c["exact_only"] + c["near_only"] + c["both"] == c["union"] == 2
    assert res["clean"] == ["te_clean.png"] and c["clean"] == c["test_total"] - c["union"] == 1
    # threshold -1 disables near matching: only the exact duplicate is removed
    res0 = la.audit(test, {"train": train, "val": val}, thr=-1)
    assert res0["counts"]["union"] == 1 and res0["clean"] == ["te_clean.png", "te_near.png"]


def test_annotation_categories():
    a = [(0, 0.5, 0.5, 0.2, 0.2), (3, 0.2, 0.3, 0.1, 0.1)]
    assert la.classify_label_pair(a, list(reversed(a)))["category"] == "identical"
    assert la.classify_label_pair([], [])["category"] == "identical"
    shifted = [(0, 0.501, 0.5, 0.2, 0.2), (3, 0.2, 0.3, 0.1, 0.1)]  # IoU ~0.95
    r = la.classify_label_pair(a, shifted)
    assert r["category"] == "match_iou" and 0.9 <= r["min_matched_iou"] < 1.0
    assert la.classify_label_pair(a, a[:1])["category"] == "box_count_differs"
    assert la.classify_label_pair(a, [(1, 0.5, 0.5, 0.2, 0.2), a[1]])["category"] == "class_mismatch"
    moved = [(0, 0.7, 0.5, 0.2, 0.2), a[1]]  # IoU 0 for class 0
    r = la.classify_label_pair(a, moved)
    assert r["category"] == "box_mismatch" and r["unmatched"] == 1


def test_greedy_matching_is_one_to_one():
    t = [(0, 0.5, 0.5, 0.2, 0.2), (0, 0.5, 0.5, 0.2, 0.2)]
    r = [(0, 0.5, 0.5, 0.2, 0.2), (0, 0.9, 0.9, 0.1, 0.1)]
    assert la.classify_label_pair(t, r)["category"] == "box_mismatch"


def test_pairs_carry_label_category(scenario, tmp_path):
    train, val, test = scenario
    test["labels"] = {"te_exact.png": [(1, 0.5, 0.5, 0.2, 0.2)]}
    train["labels"] = {"tr_a.png": [(2, 0.5, 0.5, 0.2, 0.2)]}
    res = la.audit(test, {"train": train, "val": val}, thr=5)
    assert res["label_categories"]["exact"]["class_mismatch"] == 1
    assert res["label_categories"]["near"]["identical"] == 1  # both sides unlabelled
