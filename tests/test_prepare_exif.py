"""L1 regression tests for DEC-006: EXIF-orientation handling in scripts/prepare_ruod.py (Testing, TR-003).

Synthetic JPEGs only (no RUOD data, never the test split). Exercises the real functions
``exif_orientation``, ``boxes_fit``, ``jpeg_set_orientation_1``, ``write_raw_frame_image``,
``convert_split`` and ``main`` (end to end on a tiny synthetic COCO tree in tmp_path).

Geometry used throughout: raw pixel size W x H = 96 x 64 (landscape). With Orientation 6 or 8
the EXIF-transposed size is 64 x 96, so a box reaching x = 90 fits only the raw frame, a box
reaching y = 90 fits only the transposed frame, a box inside 64 x 64 fits both (ambiguous) and a
box reaching x = 90 and y = 90 fits neither.
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

import prepare_ruod as pr  # scripts/ is put on sys.path by conftest.py

pytestmark = pytest.mark.l1

RAW_W, RAW_H = 96, 64
BOX_RAW = [60.0, 10.0, 30.0, 40.0]  # x 60..90 (> 64), y 10..50 -> fits raw only
BOX_TR = [10.0, 50.0, 40.0, 40.0]  # x 10..50, y 50..90 (> 64) -> fits transposed only
BOX_BOTH = [5.0, 5.0, 20.0, 20.0]  # inside 64 x 64 -> ambiguous
BOX_NEITHER = [10.0, 10.0, 80.0, 80.0]  # x and y reach 90 -> fits neither


def make_jpeg(path: Path, orientation=None, w: int = RAW_W, h: int = RAW_H, endian: str = "<", seed: int = 0) -> Path:
    """Noise JPEG of raw size w x h; EXIF Orientation tag set unless ``orientation`` is None."""
    from PIL import Image

    rng = np.random.default_rng(seed)
    arr = rng.integers(0, 256, size=(h, w, 3), dtype=np.uint8)
    kw = {}
    if orientation is not None:
        ex = Image.Exif()
        ex.endian = endian
        ex[pr.EXIF_ORIENTATION_TAG] = orientation
        kw["exif"] = ex
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path, "JPEG", quality=90, **kw)
    return path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def new_stats() -> dict:
    return {"skipped_iscrowd": 0, "skipped_degenerate": 0, "clipped": 0, "size_mismatch": [],
            "boxes": Counter(), "background_images": Counter(),
            "exif_corrected": [], "exif_kept": [], "exif_problems": []}


def run_convert(tmp_path: Path, orientation, boxes, json_wh, frame_rules=None, fname="000001.jpg", endian="<"):
    src_dir, out = tmp_path / "src", tmp_path / "out"
    src = make_jpeg(src_dir / fname, orientation, endian=endian)
    src_hash = sha(src)
    images = [{"id": 1, "file_name": fname, "width": json_wh[0], "height": json_wh[1]}]
    anns = {1: [{"id": k + 1, "image_id": 1, "category_id": 1, "bbox": b} for k, b in enumerate(boxes)]}
    stats = new_stats()
    gt = pr.convert_split("train", images, anns, src_dir, {1: 0}, out, "hardlink", stats, True, frame_rules or {})
    return src, src_hash, out / "images" / "train" / fname, out / "labels" / "train" / f"{Path(fname).stem}.txt", gt, stats


def read_labels(path: Path) -> np.ndarray:
    rows = [list(map(float, ln.split())) for ln in path.read_text().splitlines() if ln.strip()]
    return np.array(rows, dtype=np.float64)


def denorm_xywh(row, w, h):
    _c, cx, cy, bw, bh = row
    return [(cx - bw / 2) * w, (cy - bh / 2) * h, bw * w, bh * h]


# ----------------------------------------------------------------------------- unit helpers
@pytest.mark.parametrize("value,expected", [(None, 1), (0, 1), (1, 1), (3, 3), (6, 6), (8, 8), (9, 1)])
def test_exif_orientation_missing_or_invalid_is_identity(tmp_path, value, expected):
    from PIL import Image

    p = make_jpeg(tmp_path / "a.jpg", value)
    with Image.open(p) as pil:
        assert pr.exif_orientation(pil) == expected


def test_boxes_fit_frames():
    assert pr.boxes_fit([{"bbox": BOX_RAW}], RAW_W, RAW_H) and not pr.boxes_fit([{"bbox": BOX_RAW}], RAW_H, RAW_W)
    assert pr.boxes_fit([{"bbox": BOX_TR}], RAW_H, RAW_W) and not pr.boxes_fit([{"bbox": BOX_TR}], RAW_W, RAW_H)
    assert pr.boxes_fit([{"bbox": BOX_BOTH}], RAW_W, RAW_H) and pr.boxes_fit([{"bbox": BOX_BOTH}], RAW_H, RAW_W)
    assert not pr.boxes_fit([{"bbox": BOX_NEITHER}], RAW_W, RAW_H)
    assert not pr.boxes_fit([{"bbox": BOX_NEITHER}], RAW_H, RAW_W)
    assert pr.boxes_fit([{"bbox": [0, 0, RAW_W + 0.9, RAW_H]}], RAW_W, RAW_H)  # within the 1 px tolerance


@pytest.mark.parametrize("orientation", [6, 8, 3])
@pytest.mark.parametrize("endian", ["<", ">"])
def test_jpeg_set_orientation_1_is_lossless(tmp_path, orientation, endian):
    from PIL import Image

    p = make_jpeg(tmp_path / "a.jpg", orientation, endian=endian)
    data = p.read_bytes()
    out = pr.jpeg_set_orientation_1(data)
    assert len(out) == len(data)
    assert sum(a != b for a, b in zip(data, out)) <= 2  # only the SHORT value changes
    with Image.open(io.BytesIO(out)) as a, Image.open(io.BytesIO(data)) as b:
        assert a.getexif().get(pr.EXIF_ORIENTATION_TAG) == 1
        assert a.size == b.size == (RAW_W, RAW_H)
        assert a.tobytes() == b.tobytes()  # decoded pixels bit-identical


def test_jpeg_set_orientation_1_fails_loudly_without_exif(tmp_path):
    from PIL import Image

    with pytest.raises(pr.FormatError):
        pr.jpeg_set_orientation_1(make_jpeg(tmp_path / "a.jpg", None).read_bytes())
    b = io.BytesIO()
    Image.new("RGB", (8, 8)).save(b, "PNG")
    with pytest.raises(pr.FormatError):
        pr.jpeg_set_orientation_1(b.getvalue())


def test_write_raw_frame_image_refuses_to_overwrite_source(tmp_path):
    src = make_jpeg(tmp_path / "a.jpg", 6)
    h = sha(src)
    with pytest.raises(pr.FormatError):
        pr.write_raw_frame_image(src, src)
    assert sha(src) == h


# ----------------------------------------------------------------------------- convert_split
@pytest.mark.parametrize("orientation", [6, 8])
def test_raw_frame_boxes_rewritten_as_own_file(tmp_path, orientation):
    import cv2
    from PIL import Image
    from ultralytics.data.utils import exif_size

    # JSON claims the EXIF-transposed size, as RUOD does for 008431.jpg
    src, h0, dst, lab, gt, st = run_convert(tmp_path, orientation, [BOX_RAW, BOX_BOTH], (RAW_H, RAW_W))
    assert sha(src) == h0  # source untouched
    assert dst.exists() and dst.stat().st_nlink == 1 and dst.stat().st_ino != src.stat().st_ino  # own file
    with Image.open(dst) as a, Image.open(src) as b:
        assert a.getexif().get(pr.EXIF_ORIENTATION_TAG) == 1
        assert b.getexif().get(pr.EXIF_ORIENTATION_TAG) == orientation
        assert a.size == (RAW_W, RAW_H) and a.tobytes() == b.tobytes()
        assert exif_size(a) == (RAW_W, RAW_H)  # what Ultralytics' label verification uses
    img = cv2.imread(str(dst))
    assert img.shape[:2] == (RAW_H, RAW_W)  # loader size == normalisation size
    assert cv2.imread(str(src)).shape[:2] == (RAW_W, RAW_H)  # (sanity: cv2 does rotate the source)
    # labels normalised by the raw size, in [0, 1], round-trip to the original boxes
    rows = read_labels(lab)
    assert rows.shape == (2, 5)
    assert (rows[:, 1:] >= 0).all() and (rows[:, 1:] <= 1).all()
    for row, box in zip(rows, [BOX_RAW, BOX_BOTH]):
        np.testing.assert_allclose(denorm_xywh(row, RAW_W, RAW_H), box, atol=1e-3)
        assert row[1] - row[3] / 2 >= -1e-6 and row[1] + row[3] / 2 <= 1 + 1e-6
        assert row[2] - row[4] / 2 >= -1e-6 and row[2] + row[4] / 2 <= 1 + 1e-6
    # COCO GT uses the raw size
    assert gt["images"] == [{"id": 1, "file_name": "000001.jpg", "width": RAW_W, "height": RAW_H}]
    assert [a["bbox"] for a in gt["annotations"]] == [BOX_RAW, BOX_BOTH]
    # recorded; no size mismatch reported (JSON's transposed size is explained by the EXIF fix)
    assert len(st["exif_corrected"]) == 1 and not st["exif_kept"] and not st["exif_problems"]
    rec = st["exif_corrected"][0]
    assert rec["frame"] == "raw" and rec["normalised_by"] == [RAW_W, RAW_H] and rec["orientation"] == orientation
    assert rec["src_sha256"] == h0 and rec["out_sha256"] == sha(dst)
    assert st["size_mismatch"] == []


def test_raw_frame_rewrite_replaces_stale_hardlink_without_touching_source(tmp_path):
    import os

    src_dir, out = tmp_path / "src", tmp_path / "out"
    src = make_jpeg(src_dir / "000001.jpg", 6)
    h0 = sha(src)
    stale = out / "images" / "train" / "000001.jpg"
    stale.parent.mkdir(parents=True)
    os.link(src, stale)  # an earlier run hardlinked the source
    rep = pr.write_raw_frame_image(src, stale)
    assert sha(src) == h0 and src.stat().st_nlink == 1
    assert stale.stat().st_ino != src.stat().st_ino and rep["out_sha256"] == sha(stale)


@pytest.mark.parametrize("orientation", [6, 8])
def test_transposed_frame_boxes_kept(tmp_path, orientation):
    import cv2
    from PIL import Image

    src, h0, dst, lab, gt, st = run_convert(tmp_path, orientation, [BOX_TR], (RAW_H, RAW_W))
    assert sha(src) == h0 and dst.exists()
    with Image.open(dst) as a:
        assert a.getexif().get(pr.EXIF_ORIENTATION_TAG) == orientation  # placed as is
    assert cv2.imread(str(dst)).shape[:2] == (RAW_W, RAW_H)  # loader applies EXIF: h=96, w=64
    rows = read_labels(lab)
    assert (rows[:, 1:] >= 0).all() and (rows[:, 1:] <= 1).all()
    np.testing.assert_allclose(denorm_xywh(rows[0], RAW_H, RAW_W), BOX_TR, atol=1e-3)
    assert gt["images"][0]["width"] == RAW_H and gt["images"][0]["height"] == RAW_W
    assert len(st["exif_kept"]) == 1 and st["exif_kept"][0]["frame"] == "transposed"
    assert not st["exif_corrected"] and not st["exif_problems"] and st["size_mismatch"] == []


@pytest.mark.parametrize("orientation", [6, 8])
@pytest.mark.parametrize("boxes,problem", [([BOX_BOTH], "ambiguous"), ([BOX_NEITHER], "neither"),
                                           ([BOX_RAW, BOX_TR], "neither")])
def test_undecidable_frame_is_recorded_and_not_written(tmp_path, orientation, boxes, problem):
    src, h0, dst, lab, gt, st = run_convert(tmp_path, orientation, boxes, (RAW_H, RAW_W))
    assert sha(src) == h0
    assert len(st["exif_problems"]) == 1 and problem in st["exif_problems"][0]["problem"]
    assert not dst.exists() and not lab.exists() and gt["images"] == []
    assert not st["exif_corrected"] and not st["exif_kept"]


def test_non_swapping_orientation_is_undecidable(tmp_path):
    src, h0, dst, lab, gt, st = run_convert(tmp_path, 3, [BOX_RAW], (RAW_W, RAW_H))
    assert len(st["exif_problems"]) == 1 and "does not swap axes" in st["exif_problems"][0]["problem"]
    assert not dst.exists() and not lab.exists()


@pytest.mark.parametrize("frame", ["raw", "transposed"])
def test_recorded_rule_decides_ambiguous_image(tmp_path, frame):
    src, h0, dst, lab, gt, st = run_convert(tmp_path, 6, [BOX_BOTH], (RAW_H, RAW_W), {"000001.jpg": frame})
    rec = (st["exif_corrected"] if frame == "raw" else st["exif_kept"])[0]
    assert rec["decided_by"].startswith("recorded rule") and rec["frame"] == frame
    wh = (RAW_W, RAW_H) if frame == "raw" else (RAW_H, RAW_W)
    assert (gt["images"][0]["width"], gt["images"][0]["height"]) == wh and sha(src) == h0


@pytest.mark.parametrize("orientation", [None, 0, 1])
def test_identity_orientation_is_ordinary_image(tmp_path, orientation):
    src, h0, dst, lab, gt, st = run_convert(tmp_path, orientation, [BOX_RAW], (RAW_W, RAW_H))
    assert dst.exists() and dst.stat().st_ino == src.stat().st_ino  # hardlinked as usual
    assert sha(src) == h0
    np.testing.assert_allclose(denorm_xywh(read_labels(lab)[0], RAW_W, RAW_H), BOX_RAW, atol=1e-3)
    assert (gt["images"][0]["width"], gt["images"][0]["height"]) == (RAW_W, RAW_H)
    assert not st["exif_corrected"] and not st["exif_kept"] and not st["exif_problems"]
    assert st["size_mismatch"] == []


def test_identity_orientation_size_mismatch_still_reported(tmp_path):
    *_, st = run_convert(tmp_path, None, [BOX_BOTH], (RAW_H, RAW_W))
    assert len(st["size_mismatch"]) == 1


# ----------------------------------------------------------------------------- main() end to end
def _coco_tree(tmp_path: Path, train_specs):
    """raw/{train,test}/ + train.json/test.json; train_specs = [(fname, orientation, boxes, json_wh)]."""
    raw = tmp_path / "raw"
    cats = [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]
    tr = {"images": [], "annotations": [], "categories": cats}
    for k, (fname, orient, boxes, wh) in enumerate(train_specs):
        make_jpeg(raw / "train" / fname, orient, seed=k)
        tr["images"].append({"id": k + 1, "file_name": fname, "width": wh[0], "height": wh[1]})
        for b in boxes:
            tr["annotations"].append({"id": len(tr["annotations"]) + 1, "image_id": k + 1, "category_id": 1, "bbox": b})
    make_jpeg(raw / "test" / "900001.jpg", None, seed=99)
    te = {"images": [{"id": 1, "file_name": "900001.jpg", "width": RAW_W, "height": RAW_H}],
          "annotations": [{"id": 1, "image_id": 1, "category_id": 2, "bbox": BOX_BOTH}], "categories": cats}
    (raw / "train.json").write_text(json.dumps(tr))
    (raw / "test.json").write_text(json.dumps(te))
    return raw


def _run_main(monkeypatch, raw: Path, tmp_path: Path, *extra):
    argv = ["prepare_ruod.py", "--raw", str(raw), "--out", str(tmp_path / "out"),
            "--train-json", str(raw / "train.json"), "--test-json", str(raw / "test.json"),
            "--train-images", str(raw / "train"), "--test-images", str(raw / "test"),
            "--splits-dir", str(tmp_path / "splits"), "--recompute-split", "--dedup-threshold", "-1", *extra]
    monkeypatch.setattr(sys, "argv", argv)
    return pr.main()


ORDINARY = [(f"00000{i}.jpg", None, [BOX_BOTH], (RAW_W, RAW_H)) for i in range(2, 6)]


@pytest.mark.parametrize("bad_boxes", [[BOX_BOTH], [BOX_NEITHER]], ids=["ambiguous", "fits_neither"])
def test_main_fails_loudly_on_undecidable_exif(tmp_path, monkeypatch, bad_boxes):
    raw = _coco_tree(tmp_path, [("000001.jpg", 6, bad_boxes, (RAW_H, RAW_W)), *ORDINARY])
    h0 = sha(raw / "train" / "000001.jpg")
    with pytest.raises(pr.FormatError) as e:
        _run_main(monkeypatch, raw, tmp_path)
    assert "000001.jpg" in str(e.value) and "--exif-frame" in str(e.value)
    assert not (tmp_path / "out" / "ruod.yaml").exists()  # nothing downstream written
    assert sha(raw / "train" / "000001.jpg") == h0


def test_main_raw_frame_end_to_end(tmp_path, monkeypatch):
    import cv2

    raw = _coco_tree(tmp_path, [("000001.jpg", 6, [BOX_RAW], (RAW_H, RAW_W)), *ORDINARY])
    h0 = sha(raw / "train" / "000001.jpg")
    assert _run_main(monkeypatch, raw, tmp_path) == 0
    out = tmp_path / "out"
    man = json.loads((out / "prepare_manifest.json").read_text())
    corr = man["exif_orientation"]["corrected"]
    assert [r["file"] for r in corr] == ["000001.jpg"] and man["size_mismatches"] == 0
    split = corr[0]["split"]
    dst = out / "images" / split / "000001.jpg"
    assert cv2.imread(str(dst)).shape[:2] == (RAW_H, RAW_W)
    rows = read_labels(out / "labels" / split / "000001.txt")
    assert (rows[:, 1:] >= 0).all() and (rows[:, 1:] <= 1).all()
    np.testing.assert_allclose(denorm_xywh(rows[0], RAW_W, RAW_H), BOX_RAW, atol=1e-3)
    if split == "val":  # COCO GT is written for val/test only
        gt = json.loads((out / "annotations" / "instances_val.json").read_text())
        im = [i for i in gt["images"] if i["file_name"] == "000001.jpg"][0]
        assert (im["width"], im["height"]) == (RAW_W, RAW_H)
    assert sha(raw / "train" / "000001.jpg") == h0


def test_main_recorded_rule_resolves_ambiguity(tmp_path, monkeypatch):
    raw = _coco_tree(tmp_path, [("000001.jpg", 6, [BOX_BOTH], (RAW_H, RAW_W)), *ORDINARY])
    assert _run_main(monkeypatch, raw, tmp_path, "--exif-frame", "000001.jpg=raw") == 0
    man = json.loads((tmp_path / "out" / "prepare_manifest.json").read_text())
    assert man["exif_orientation"]["recorded_frame_rules"] == {"000001.jpg": "raw"}
    assert man["exif_orientation"]["corrected"][0]["decided_by"].startswith("recorded rule")


def test_main_rejects_malformed_exif_frame_rule(tmp_path, monkeypatch):
    raw = _coco_tree(tmp_path, ORDINARY)
    with pytest.raises(pr.FormatError):
        _run_main(monkeypatch, raw, tmp_path, "--exif-frame", "000002.jpg=sideways")
