"""L1 tests for evaluation/l0_dataset_checks.py (Testing, TR-009). Synthetic files only; never RUOD data."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from evaluation import l0_dataset_checks as l0

pytestmark = pytest.mark.l1


def _kinds(res):
    return sorted(k for _, k, _ in res["issues"])


# ----------------------------------------------------------------------------- label validator
def test_valid_lines_pass():
    r = l0.validate_label_lines(["0 0.5 0.5 0.2 0.2", "9 0.1 0.1 0.2 0.2", ""], (640, 480), nc=10)
    assert r["n_boxes"] == 2 and r["classes"] == [0, 9] and r["issues"] == []


def test_edge_box_exactly_touching_border_is_valid():
    r = l0.validate_label_lines(["3 0.5 0.5 1.0 1.0"], (100, 100), nc=10)
    assert r["issues"] == [] and r["n_boxes"] == 1


@pytest.mark.parametrize("line,kind", [
    ("10 0.5 0.5 0.1 0.1", "class_out_of_range"),
    ("-1 0.5 0.5 0.1 0.1", "class_out_of_range"),
    ("1.5 0.5 0.5 0.1 0.1", "class_not_int"),
    ("a 0.5 0.5 0.1 0.1", "class_not_int"),
    ("1 0.5 0.5 0.1", "bad_field_count"),
    ("1 0.5 0.5 0.1 0.1 0.9", "bad_field_count"),
    ("1 nan 0.5 0.1 0.1", "non_finite"),
    ("1 0.5 inf 0.1 0.1", "non_finite"),
    ("1 0.5 0.5 0 0.1", "zero_area"),
    ("1 0.5 0.5 0.1 -0.1", "zero_area"),
    ("1 0.05 0.5 0.2 0.1", "out_of_bounds_tol"),
    ("1 0.5 0.95 0.1 0.2", "out_of_bounds_tol"),
])
def test_violations_detected_and_box_not_counted(line, kind):
    r = l0.validate_label_lines([line], (640, 480), nc=10)
    assert kind in _kinds(r)
    assert r["n_boxes"] == 0
    assert all(k in l0.VIOLATIONS for k in _kinds(r))


def test_strict_vs_tolerance_bounds():
    # x1 = -5e-7: outside strictly, inside with eps = 1e-6 -> info only, box counted
    r = l0.validate_label_lines(["2 0.0999995 0.5 0.2 0.2"], (640, 480), nc=10)
    assert _kinds(r) == ["out_of_bounds_strict_only"] and r["n_boxes"] == 1
    r2 = l0.validate_label_lines(["2 0.0999995 0.5 0.2 0.2"], (640, 480), nc=10, eps=0.0)
    assert _kinds(r2) == ["out_of_bounds_tol"] and r2["n_boxes"] == 0


def test_tiny_box_and_duplicate_line_are_info_only():
    r = l0.validate_label_lines(["4 0.5 0.5 0.001 0.2", "4 0.5 0.5 0.001 0.2"], (640, 480), nc=10)
    kinds = Counter(_kinds(r))
    assert kinds == Counter({"tiny_box_lt1px": 2, "duplicate_line": 1})
    assert r["n_boxes"] == 2 and all(k in l0.INFO for k in kinds)
    # no tiny-box check without an image size (decode failed)
    assert l0.validate_label_lines(["4 0.5 0.5 0.001 0.2"], None, nc=10)["issues"] == []


def test_empty_file_has_no_boxes():
    assert l0.validate_label_lines([], (10, 10), nc=10) == {"n_boxes": 0, "classes": [], "issues": []}


# ----------------------------------------------------------------------------- decode
def _jpg(path: Path, h=40, w=60) -> Path:
    from PIL import Image

    Image.fromarray((np.random.default_rng(0).random((h, w, 3)) * 255).astype(np.uint8)).save(path, "JPEG")
    return path


def test_decode_ok(tmp_path):
    d = l0.decode_image(_jpg(tmp_path / "a.jpg"))
    assert d["ok"] and (d["w"], d["h"]) == (60, 40) and (d["w_exif"], d["h_exif"]) == (60, 40) and d["error"] is None


def test_decode_exif_rotated_size(tmp_path):
    from PIL import Image

    im = Image.new("RGB", (60, 40), (10, 20, 30))
    exif = Image.Exif()
    exif[0x0112] = 6  # rotate 90 -> transposed size 40 x 60
    im.save(tmp_path / "r.jpg", "JPEG", exif=exif.tobytes())
    d = l0.decode_image(tmp_path / "r.jpg")
    assert d["ok"] and d["exif_orientation"] == 6 and (d["w"], d["h"]) == (60, 40) and (d["w_exif"], d["h_exif"]) == (40, 60)


def test_decode_zero_size(tmp_path):
    (tmp_path / "z.jpg").write_bytes(b"")
    d = l0.decode_image(tmp_path / "z.jpg")
    assert not d["ok"] and d["zero_size"] and d["error"]


def test_decode_truncated(tmp_path):
    data = _jpg(tmp_path / "full.jpg", 200, 200).read_bytes()
    (tmp_path / "t.jpg").write_bytes(data[: len(data) // 2])
    d = l0.decode_image(tmp_path / "t.jpg")
    assert not d["ok"] and d["truncated"] and "truncated" in d["error"].lower()


def test_decode_garbage_and_missing_never_raise(tmp_path):
    (tmp_path / "g.jpg").write_bytes(b"not an image at all" * 10)
    g = l0.decode_image(tmp_path / "g.jpg")
    assert not g["ok"] and not g["truncated"] and g["error"]
    m = l0.decode_image(tmp_path / "missing.jpg")
    assert not m["ok"] and m["error"].startswith("stat failed")


# ----------------------------------------------------------------------------- membership / tables / duplicates
def test_membership_reports_orphans_both_ways(tmp_path):
    img, lab = tmp_path / "images", tmp_path / "labels"
    img.mkdir(), lab.mkdir()
    for n in ("a.jpg", "b.jpg", "extra.jpg"):
        (img / n).write_bytes(b"x")
    for n in ("a", "orphan"):
        (lab / f"{n}.txt").write_text("")
    m = l0.membership(["a.jpg", "b.jpg", "gone.jpg"], img, lab)
    assert m["missing_images"] == ["gone.jpg"] and m["unlisted_images"] == ["extra.jpg"]
    assert m["images_without_label"] == ["b.jpg"] and m["labels_without_image"] == ["orphan"]
    assert m["present"] == ["a.jpg", "b.jpg"]


def test_class_table_and_imbalance():
    per = {"train": {"instances": Counter({0: 8, 1: 2}), "images": Counter({0: 3, 1: 1})},
           "val": {"instances": Counter({0: 2}), "images": Counter({0: 1})}}
    rows = l0.class_table(per, ["a", "b", "c"])
    assert [r["name"] for r in rows] == ["a", "b", "c"]
    assert rows[0]["total_instances"] == 10 and rows[0]["total_images"] == 4 and rows[2]["total_instances"] == 0
    assert l0.imbalance(rows, "total_instances") is None  # a zero class -> undefined, not inf
    assert l0.imbalance(rows[:2], "total_instances") == 5.0


def test_train_val_duplicates_uses_prepare_ruod_hamming():
    dh_tr = np.array([0b0, 0xFFFF_FFFF_FFFF_FFFF], dtype=np.uint64)
    dh_va = np.array([0b11111, 0b111111, 0xFFFF_FFFF_FFFF_FFFF], dtype=np.uint64)
    r = l0.train_val_duplicates(["t0", "t1"], ["s0", "s1"], dh_tr, ["v0", "v1", "v2"], ["x", "y", "s1"], dh_va, 5)
    assert r["exact_pairs"] == 1 and r["near_pairs"] == 2  # (t0,v0) dist 5 and (t1,v2) dist 0; (t0,v1) dist 6 no
    assert r["val_images_any"] == 2 and r["val_images_exact"] == 1
    assert {(p["train"], p["val"]) for p in r["pairs"]} == {("t0", "v0"), ("t1", "v2")}
