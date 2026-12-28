"""L1 (+ one L2/slow) tests for scripts/check_gpu_env.py, the GPU pre-flight script (Testing, TR-004, MSG-049).

Rules:
  * L1 tests use pure functions with faked inputs and tmp_path trees only: no real RUOD scan, no GPU,
    and no test-split pixels (the fake "test" images in tmp_path are zero-byte or synthetic files).
  * The committed split NAME lists in configs/splits/ are read by one test (exactly what the script
    does); they contain file names only.
  * The L2 test at the bottom runs the real script on this machine (real processed-data name scan,
    real weights hash) and expects exit 2 / NO_GPU. It is skipped on a machine with a visible GPU or
    without the processed data. It is marked slow (> 60 s on this PC: ~14k names listed over /mnt/c).

Exit codes under test: 0 READY, 1 BLOCKED, 2 NO_GPU (NO_GPU takes precedence).
"""

from __future__ import annotations

import builtins
import functools
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import check_gpu_env as cge  # scripts/ is put on sys.path by conftest.py

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_gpu_env.py"
_REAL_CHECK_SPLIT_FILES = cge.check_split_files  # kept before any monkeypatching
_REAL_CHECK_FORBIDDEN = cge.check_forbidden_packages

# ----------------------------------------------------------------------------- fakes
NO_GPU_TINFO = {"torch": "2.2.2+cpu", "torch_cuda_build": None, "cuda_available": False, "cudnn": None,
                "gpus": [], "kernel_check": None, "error": None}
FAKE_GPU = {"index": 0, "name": "Fake GPU", "capability": "8.6", "total_memory_gib": 24.0}
GPU_TINFO = {"torch": "2.2.2+cu121", "torch_cuda_build": "12.1", "cuda_available": True, "cudnn": 8902,
             "gpus": [FAKE_GPU], "kernel_check": "ok", "error": None}
FAKE_SMI = [{"name": "Fake GPU", "memory_total_mib": "24576", "driver": "550.54"}]

SMALL_LISTS = {"train": ["a1.jpg", "a2.jpg", "a3.png"], "val": ["b1.jpg", "b2.jpg"], "test": ["c1.jpg", "c2.jpg"]}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_splits_dir(root: Path, lists=SMALL_LISTS, eol: str = "\n"):
    """Fake configs/splits: ruod_<split>.txt + split_manifest.json. Returns (dir, expected sha dict,
    expected counts, manifest sha) for the LF version."""
    root.mkdir(parents=True, exist_ok=True)
    expected = {}
    for split, names in lists.items():
        lf = ("\n".join(names) + "\n").encode()
        (root / f"ruod_{split}.txt").write_bytes(lf.replace(b"\n", eol.encode()))
        expected[f"ruod_{split}.txt"] = _sha(lf)
    man = json.dumps({"counts": {k: len(v) for k, v in lists.items()}}, indent=2).encode() + b"\n"
    (root / "split_manifest.json").write_bytes(man)
    counts = {k: len(v) for k, v in lists.items()}
    return root, expected, counts, _sha(man)


def make_data_root(root: Path, lists=SMALL_LISTS, test_bytes: bytes = b"") -> Path:
    """Fake processed RUOD layout (names only). Test-split images get ``test_bytes`` as content."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "ruod.yaml").write_text(f"path: {root.resolve()}\ntrain: images/train\nval: images/val\n"
                                    "test: images/test\nnames: {0: a}\n", encoding="utf-8")
    (root / "prepare_manifest.json").write_text("{}", encoding="utf-8")
    (root / "annotations").mkdir(exist_ok=True)
    for s in ("val", "test"):
        (root / "annotations" / f"instances_{s}.json").write_text("{}", encoding="utf-8")
    for split, names in lists.items():
        (root / "images" / split).mkdir(parents=True, exist_ok=True)
        (root / "labels" / split).mkdir(parents=True, exist_ok=True)
        for n in names:
            (root / "images" / split / n).write_bytes(test_bytes if split == "test" else b"")
            (root / "labels" / split / (Path(n).stem + ".txt")).write_text("0 0.5 0.5 0.1 0.1\n" if split == "test" else "")
    return root


def statuses(checks) -> dict[str, str]:
    return {c.name: c.status for c in checks}


@pytest.fixture
def fake_machine(monkeypatch, tmp_path):
    """Patch the machine-dependent inputs of run_checks/main. Returns a setter:
    setup(tinfo, smi, forbidden=()) -> fake data root (matching SMALL_LISTS)."""

    import importlib.util

    real_find_spec = importlib.util.find_spec
    data_root = make_data_root(tmp_path / "processed")

    def small_split_files(splits_dir, *a, **k):
        return [cge.Check(f"split:{s}", cge.OK, "fake (patched)") for s in cge.SPLITS], dict(SMALL_LISTS)

    def setup(tinfo, smi, forbidden=()):
        def fake_find_spec(name, *a, **k):
            if name in forbidden:
                return SimpleNamespace(name=name, origin=f"/fake/{name}/__init__.py")
            return real_find_spec(name, *a, **k)

        monkeypatch.setattr(cge, "collect_torch_info", lambda: dict(tinfo))
        monkeypatch.setattr(cge, "query_nvidia_smi", lambda *a, **k: list(smi))
        monkeypatch.setattr(cge, "nvidia_driver_version", lambda: "550.54" if smi else None)
        monkeypatch.setattr(cge, "check_forbidden_packages",
                            functools.partial(_REAL_CHECK_FORBIDDEN, find_spec=fake_find_spec))
        monkeypatch.setattr(cge, "check_split_files", small_split_files)
        monkeypatch.setattr(cge, "check_submodule", lambda *a, **k: cge.Check("submodule", cge.OK, "fake (patched)"))
        monkeypatch.setattr(cge, "check_weights", lambda *a, **k: cge.Check("weights", cge.OK, "fake (patched)"))
        return data_root

    return setup


def run_main(capsys, argv):
    rc = cge.main(argv)
    out, err = capsys.readouterr()
    return rc, out, err


# ============================================================================= L1: decide_exit_code
@pytest.mark.l1
@pytest.mark.parametrize("checks,gpu,want", [
    ([], False, (2, "NO_GPU")),
    ([cge.Check("x", cge.FAIL, "")], False, (2, "NO_GPU")),  # NO_GPU takes precedence over FAILs
    ([cge.Check("x", cge.FAIL, ""), cge.Check("y", cge.OK, "")], True, (1, "BLOCKED")),
    ([cge.Check("x", cge.OK, ""), cge.Check("y", cge.WARN, ""), cge.Check("z", cge.INFO, "")], True, (0, "READY")),
    ([], True, (0, "READY")),
])
def test_decide_exit_code(checks, gpu, want):
    assert cge.decide_exit_code(checks, gpu) == want


# ============================================================================= L1: check_gpu
@pytest.mark.l1
def test_check_gpu_nothing_seen():
    checks, present = cge.check_gpu(NO_GPU_TINFO, [])
    assert present is False
    assert statuses(checks) == {"gpu": cge.FAIL}


@pytest.mark.l1
def test_check_gpu_smi_gpu_but_cpu_torch():
    checks, present = cge.check_gpu(NO_GPU_TINFO, FAKE_SMI)
    assert present is True
    assert statuses(checks) == {"gpu": cge.FAIL}
    assert "CPU-only build" in checks[0].detail


@pytest.mark.l1
def test_check_gpu_smi_gpu_cuda_torch_unusable():
    t = dict(GPU_TINFO, cuda_available=False, gpus=[], kernel_check=None, error="CUDA query failed: boom")
    checks, present = cge.check_gpu(t, FAKE_SMI)
    assert present is True and checks[0].status == cge.FAIL and "boom" in checks[0].detail


@pytest.mark.l1
def test_check_gpu_working():
    checks, present = cge.check_gpu(GPU_TINFO, FAKE_SMI)
    assert present is True
    assert statuses(checks) == {"gpu": cge.OK, "cuda_kernel": cge.OK}
    assert "sm_86" in checks[0].detail


@pytest.mark.l1
def test_check_gpu_kernel_failure():
    t = dict(GPU_TINFO, kernel_check="failed: no kernel image is available for execution on the device")
    checks, _ = cge.check_gpu(t, FAKE_SMI)
    assert statuses(checks)["cuda_kernel"] == cge.FAIL
    assert cge.decide_exit_code(checks, True) == (1, "BLOCKED")


@pytest.mark.l1
def test_check_gpu_two_gpus_warns():
    t = dict(GPU_TINFO, gpus=[FAKE_GPU, dict(FAKE_GPU, index=1)])
    checks, _ = cge.check_gpu(t, FAKE_SMI * 2)
    assert statuses(checks) == {"gpu": cge.OK, "gpu_count": cge.WARN, "cuda_kernel": cge.OK}
    assert cge.decide_exit_code(checks, True) == (0, "READY")


# ============================================================================= L1: query_nvidia_smi
@pytest.mark.l1
def test_query_nvidia_smi_parses_csv():
    out = "NVIDIA A100-SXM4-40GB, 40960, 550.54.15\nNVIDIA RTX 4090, 24564, 550.54.15\n"
    seen = {}

    def runner(cmd, *a, **k):
        seen["cmd"] = cmd
        return 0, out

    gpus = cge.query_nvidia_smi(runner=runner)
    assert seen["cmd"][0] == "nvidia-smi"
    assert gpus == [{"name": "NVIDIA A100-SXM4-40GB", "memory_total_mib": "40960", "driver": "550.54.15"},
                    {"name": "NVIDIA RTX 4090", "memory_total_mib": "24564", "driver": "550.54.15"}]


@pytest.mark.l1
@pytest.mark.parametrize("ret", [(None, ""), (9, "NVIDIA-SMI has failed"), (0, ""), (0, "garbage line\n")])
def test_query_nvidia_smi_missing_or_failing(ret):
    assert cge.query_nvidia_smi(runner=lambda *a, **k: ret) == []


# ============================================================================= L1: (d) forbidden packages
@pytest.mark.l1
@pytest.mark.parametrize("present", [(), ("albumentations",), ("flash_attn",), ("albumentations", "flash_attn")])
def test_check_forbidden_packages(present):
    checks = cge.check_forbidden_packages(find_spec=lambda m: object() if m in present else None)
    st = statuses(checks)
    assert set(st) == {"absent:albumentations", "absent:flash_attn"}
    for mod in ("albumentations", "flash_attn"):
        assert st[f"absent:{mod}"] == (cge.FAIL if mod in present else cge.OK)


@pytest.mark.l1
@pytest.mark.parametrize("exc", [ValueError, ImportError])
def test_check_forbidden_packages_broken_install_counts_as_present(exc):
    def fs(m):
        raise exc("broken")

    assert all(c.status == cge.FAIL for c in cge.check_forbidden_packages(find_spec=fs))


# ============================================================================= L1: check_submodule
@pytest.mark.l1
def test_check_submodule_fake_runner():
    sha = "73289949533efac82bb5f72ec19b746618656bd2"
    assert cge.check_submodule(REPO_ROOT, runner=lambda *a, **k: (0, sha + "\n")).status == cge.OK
    outs = iter([(0, sha), (0, "0" * 40)])
    assert cge.check_submodule(REPO_ROOT, runner=lambda *a, **k: next(outs)).status == cge.FAIL
    assert cge.check_submodule(REPO_ROOT, runner=lambda *a, **k: (None, "")).status == cge.FAIL


# ============================================================================= L1: (e) split files
@pytest.mark.l1
def test_check_split_files_ok(tmp_path):
    d, exp, counts, msha = make_splits_dir(tmp_path / "splits")
    checks, lists = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha=msha)
    assert all(c.status == cge.OK for c in checks), [(c.name, c.detail) for c in checks]
    assert lists == SMALL_LISTS


@pytest.mark.l1
def test_check_split_files_crlf_is_sha_fail(tmp_path):
    _, exp, counts, msha = make_splits_dir(tmp_path / "lf")
    d, *_ = make_splits_dir(tmp_path / "crlf", eol="\r\n")
    checks, lists = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha=msha)
    st = statuses(checks)
    assert all(st[f"split:{s}"] == cge.FAIL for s in cge.SPLITS)
    assert "sha256" in next(c for c in checks if c.name == "split:train").detail
    assert lists == SMALL_LISTS  # names are still parsed (split() drops the CR)


@pytest.mark.l1
def test_check_split_files_changed_line_is_sha_fail(tmp_path):
    d, exp, counts, msha = make_splits_dir(tmp_path / "s")
    (d / "ruod_val.txt").write_text("b1.jpg\nbX.jpg\n", encoding="utf-8")  # same count, one name changed
    checks, _ = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha=msha)
    st = statuses(checks)
    assert st["split:val"] == cge.FAIL and st["split:train"] == cge.OK and st["split:test"] == cge.OK


@pytest.mark.l1
def test_check_split_files_wrong_count(tmp_path):
    d, exp, counts, msha = make_splits_dir(tmp_path / "s")
    checks, _ = cge.check_split_files(d, expected={}, expected_counts=dict(counts, test=4200),
                                      expected_manifest_sha=msha)
    st = statuses(checks)
    assert st["split:test"] == cge.FAIL and st["split:train"] == cge.OK
    assert "expected 4200" in next(c for c in checks if c.name == "split:test").detail


@pytest.mark.l1
def test_check_split_files_manifest_count_mismatch(tmp_path):
    d, exp, counts, _ = make_splits_dir(tmp_path / "s")
    (d / "split_manifest.json").write_text(json.dumps({"counts": dict(counts, train=99)}), encoding="utf-8")
    checks, _ = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha=None)
    st = statuses(checks)
    assert st["split:train"] == cge.FAIL and st["split:val"] == cge.OK
    assert "split_manifest.json counts 99" in next(c for c in checks if c.name == "split:train").detail


@pytest.mark.l1
def test_check_split_files_manifest_sha_mismatch(tmp_path):
    d, exp, counts, msha = make_splits_dir(tmp_path / "s")
    checks, _ = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha="0" * 64)
    assert statuses(checks)["split_manifest"] == cge.FAIL


@pytest.mark.l1
@pytest.mark.parametrize("missing", ["ruod_test.txt", "split_manifest.json"])
def test_check_split_files_missing_file(tmp_path, missing):
    d, exp, counts, msha = make_splits_dir(tmp_path / "s")
    (d / missing).unlink()
    checks, lists = cge.check_split_files(d, expected=exp, expected_counts=counts, expected_manifest_sha=msha)
    name = "split:test" if missing == "ruod_test.txt" else "split_manifest"
    assert statuses(checks)[name] == cge.FAIL
    if missing == "ruod_test.txt":
        assert "test" not in lists


@pytest.mark.l1
def test_committed_split_lists_match_script_constants():
    """The constants in the script equal the committed (LF) split lists: the real defaults pass."""
    checks, lists = cge.check_split_files(REPO_ROOT / "configs" / "splits")
    assert all(c.status == cge.OK for c in checks), [(c.name, c.detail) for c in checks]
    assert {k: len(v) for k, v in lists.items()} == cge.EXPECTED_SPLIT_COUNTS


# ============================================================================= L1: (e)/(f) dataset layout
@pytest.mark.l1
def test_check_dataset_ok(tmp_path):
    root = make_data_root(tmp_path / "p")
    checks = cge.check_dataset(root, SMALL_LISTS)
    assert all(c.status == cge.OK for c in checks), [(c.name, c.detail) for c in checks]
    assert {c.name for c in checks} >= {"data_yaml", "data:train", "data:val", "data:test"}


@pytest.mark.l1
@pytest.mark.parametrize("where", ["missing", "is_file"])
def test_check_dataset_missing_root_is_fail_not_crash(tmp_path, where):
    root = tmp_path / "nope"
    if where == "is_file":
        root.write_text("x")
    checks = cge.check_dataset(root, SMALL_LISTS)
    assert statuses(checks) == {"data_root": cge.FAIL}


@pytest.mark.l1
def test_check_dataset_missing_images_dir(tmp_path):
    root = make_data_root(tmp_path / "p")
    shutil.rmtree(root / "images" / "val")
    st = statuses(cge.check_dataset(root, SMALL_LISTS))
    assert st["data:val"] == cge.FAIL and st["data:train"] == cge.OK


@pytest.mark.l1
@pytest.mark.parametrize("change", ["extra", "missing"])
def test_check_dataset_image_names_differ(tmp_path, change):
    root = make_data_root(tmp_path / "p")
    if change == "extra":
        (root / "images" / "train" / "zz.jpg").write_bytes(b"")
        (root / "labels" / "train" / "zz.txt").write_text("")
    else:
        (root / "images" / "train" / "a1.jpg").unlink()
        (root / "labels" / "train" / "a1.txt").unlink()
    c = next(c for c in cge.check_dataset(root, SMALL_LISTS) if c.name == "data:train")
    assert c.status == cge.FAIL and "differ from the split list" in c.detail


@pytest.mark.l1
def test_check_dataset_image_without_label(tmp_path):
    root = make_data_root(tmp_path / "p")
    (root / "labels" / "test" / "c2.txt").unlink()
    c = next(c for c in cge.check_dataset(root, SMALL_LISTS) if c.name == "data:test")
    assert c.status == cge.FAIL and "labels differ from images" in c.detail


@pytest.mark.l1
@pytest.mark.parametrize("yaml_text", ["path: /somewhere/else\n", "path: relative/dir\n", "train: x\n", ": : bad"])
def test_check_dataset_yaml_path_wrong(tmp_path, yaml_text):
    root = make_data_root(tmp_path / "p")
    (root / "ruod.yaml").write_text(yaml_text, encoding="utf-8")
    assert statuses(cge.check_dataset(root, SMALL_LISTS))["data_yaml"] == cge.FAIL


@pytest.mark.l1
@pytest.mark.parametrize("rel", ["prepare_manifest.json", "annotations/instances_val.json",
                                 "annotations/instances_test.json", "ruod.yaml"])
def test_check_dataset_missing_side_files(tmp_path, rel):
    root = make_data_root(tmp_path / "p")
    (root / rel).unlink()
    st = statuses(cge.check_dataset(root, SMALL_LISTS))
    name = "data_yaml" if rel == "ruod.yaml" else f"data_file:{rel}"
    assert st[name] == cge.FAIL


# ============================================================================= L1: weights
@pytest.mark.l1
def test_check_weights(tmp_path):
    w = tmp_path / "w.pt"
    assert cge.check_weights(w, "0" * 64).status == cge.FAIL  # missing
    w.write_bytes(b"weights")
    assert cge.check_weights(w, "0" * 64).status == cge.FAIL  # wrong hash
    assert cge.check_weights(w, _sha(b"weights")).status == cge.OK


# ============================================================================= L1: main() verdicts (a)(b)(c)(d)(e)(f)(g)
def _json_main(capsys, argv):
    rc, out, err = run_main(capsys, argv + ["--json"])
    assert "Traceback" not in out and "Traceback" not in err
    rep = json.loads(out)
    assert {"verdict", "exit_code", "checks"} <= set(rep)
    assert rep["exit_code"] == rc
    for c in rep["checks"]:
        assert {"name", "status", "detail"} <= set(c) and c["status"] in {cge.OK, cge.WARN, cge.FAIL, cge.INFO}
    return rc, rep


def _fails(rep):
    return {c["name"] for c in rep["checks"] if c["status"] == cge.FAIL}


@pytest.mark.l1
def test_main_no_gpu_exit2(fake_machine, capsys):  # (a)
    root = fake_machine(NO_GPU_TINFO, [])
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert (rc, rep["verdict"]) == (2, "NO_GPU")
    assert _fails(rep) == {"gpu"}


@pytest.mark.l1
def test_main_no_gpu_text_output(fake_machine, capsys):  # (a), text mode
    root = fake_machine(NO_GPU_TINFO, [])
    rc, out, err = run_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert rc == 2 and "VERDICT: NO_GPU (exit 2)" in out and "Traceback" not in out + err


@pytest.mark.l1
def test_main_gpu_visible_cpu_torch_exit1(fake_machine, capsys):  # (b)
    root = fake_machine(NO_GPU_TINFO, FAKE_SMI)
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert (rc, rep["verdict"]) == (1, "BLOCKED")
    assert _fails(rep) == {"gpu"}


@pytest.mark.l1
def test_main_working_gpu_exit0(fake_machine, capsys):  # (c)
    root = fake_machine(GPU_TINFO, FAKE_SMI)
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert _fails(rep) == set(), rep["checks"]
    assert (rc, rep["verdict"]) == (0, "READY")
    assert rep["facts"]["nvidia_driver"] == "550.54"


@pytest.mark.l1
@pytest.mark.parametrize("pkg", ["albumentations", "flash_attn"])
def test_main_forbidden_package_exit1(fake_machine, capsys, pkg):  # (d)
    root = fake_machine(GPU_TINFO, FAKE_SMI, forbidden=(pkg,))
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert (rc, rep["verdict"]) == (1, "BLOCKED")
    assert _fails(rep) == {f"absent:{pkg}"}


@pytest.mark.l1
def test_main_forbidden_package_no_gpu_still_exit2(fake_machine, capsys):  # precedence
    root = fake_machine(NO_GPU_TINFO, [], forbidden=("albumentations",))
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert rc == 2 and _fails(rep) == {"gpu", "absent:albumentations"}


@pytest.mark.l1
@pytest.mark.parametrize("damage", ["split_count", "split_sha"])
def test_main_split_mismatch_exit1(fake_machine, monkeypatch, capsys, tmp_path, damage):  # (e)
    root = fake_machine(GPU_TINFO, FAKE_SMI)
    d, exp, counts, msha = make_splits_dir(tmp_path / "splits")
    if damage == "split_count":
        counts = dict(counts, val=1470)
    else:
        exp = dict(exp, **{"ruod_train.txt": "f" * 64})
    # the REAL check_split_files (fake_machine replaced it) on the fake splits dir with fake expectations
    monkeypatch.setattr(cge, "check_split_files",
                        lambda _ignored, *a, **k: _REAL_CHECK_SPLIT_FILES(d, expected=exp, expected_counts=counts,
                                                                         expected_manifest_sha=msha))
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert (rc, rep["verdict"]) == (1, "BLOCKED")
    assert _fails(rep) == {"split:val" if damage == "split_count" else "split:train"}


@pytest.mark.l1
def test_main_image_name_mismatch_exit1(fake_machine, capsys):  # (e) data root vs split list
    root = fake_machine(GPU_TINFO, FAKE_SMI)
    (root / "images" / "val" / "b2.jpg").unlink()
    rc, rep = _json_main(capsys, ["--data-root", str(root), "--min-free-gb", "0"])
    assert rc == 1 and "data:val" in _fails(rep)


@pytest.mark.l1
@pytest.mark.parametrize("tinfo,smi,want", [(GPU_TINFO, FAKE_SMI, 1), (NO_GPU_TINFO, [], 2)])
def test_main_nonexistent_data_root_reported(fake_machine, capsys, tmp_path, tinfo, smi, want):  # (f)
    fake_machine(tinfo, smi)
    rc, rep = _json_main(capsys, ["--data-root", str(tmp_path / "does" / "not" / "exist"), "--min-free-gb", "0"])
    assert rc == want
    assert "data_root" in _fails(rep)
    assert "internal" not in {c["name"] for c in rep["checks"]}  # a check failure, not a caught crash


@pytest.mark.l1
def test_main_internal_error_is_reported_not_raised(monkeypatch, capsys):
    def boom(*a, **k):
        raise RuntimeError("synthetic failure")

    monkeypatch.setattr(cge, "run_checks", boom)
    rc, rep = _json_main(capsys, ["--data-root", "/x"])
    assert (rc, rep["verdict"]) == (1, "BLOCKED")
    assert rep["checks"][0]["name"] == "internal" and "synthetic failure" in rep["checks"][0]["detail"]


# ============================================================================= L1: (h) test-split pixels are never opened
@pytest.mark.l1
def test_never_opens_test_split_files(fake_machine, monkeypatch, capsys, tmp_path):
    """Record every file open (builtins/io/os.open, Path.open/read_bytes/read_text, PIL, cv2) during a
    full main() run and during check_dataset; no path under images/test or labels/test may appear."""
    # synthetic JPEG-like bytes so that an accidental decode would be observable
    root = fake_machine(GPU_TINFO, FAKE_SMI)
    for p in (root / "images" / "test").iterdir():
        p.write_bytes(b"\xff\xd8\xff\xe0" + b"\x00" * 64)
    opened: list[str] = []

    def rec(fn):
        @functools.wraps(fn)
        def w(file, *a, **k):
            opened.append(os.fspath(file) if isinstance(file, (str, bytes, os.PathLike)) else repr(file))
            return fn(file, *a, **k)
        return w

    def rec_method(fn):
        @functools.wraps(fn)
        def w(self, *a, **k):
            opened.append(str(self))
            return fn(self, *a, **k)
        return w

    monkeypatch.setattr(builtins, "open", rec(builtins.open))
    monkeypatch.setattr(io, "open", rec(io.open))
    monkeypatch.setattr(os, "open", rec(os.open))
    for m in ("open", "read_bytes", "read_text"):
        monkeypatch.setattr(Path, m, rec_method(getattr(Path, m)))
    try:
        from PIL import Image

        monkeypatch.setattr(Image, "open", rec(Image.open))
    except ImportError:
        pass
    try:
        import cv2

        monkeypatch.setattr(cv2, "imread", rec(cv2.imread))
    except ImportError:
        pass

    rc, out, err = run_main(capsys, ["--data-root", str(root), "--min-free-gb", "0", "--json"])
    assert rc == 0, out
    checks = cge.check_dataset(root, SMALL_LISTS)
    assert all(c.status == cge.OK for c in checks)
    # sanity: the recorder works (the yaml was read through a patched function)
    assert any(s.endswith("ruod.yaml") for s in opened), opened
    bad = [s for s in opened if any(seg in s.replace("\\", "/") for seg in ("images/test", "labels/test"))]
    assert bad == [], bad


# ============================================================================= L2 / slow: real script on this PC
def _gpu_visible() -> bool:
    try:
        import torch

        if torch.cuda.is_available():
            return True
    except Exception:
        pass
    return shutil.which("nvidia-smi") is not None and subprocess.run(
        ["nvidia-smi", "-L"], capture_output=True).returncode == 0


@pytest.mark.l2
def test_script_subprocess_no_gpu_tiny_root(tmp_path):
    """Real script, real torch facts, tiny fake data root: on a CPU-only machine exit 2, NO_GPU, no traceback."""
    if _gpu_visible():
        pytest.skip("a GPU is visible on this machine; the NO_GPU path cannot be checked here")
    root = make_data_root(tmp_path / "p")
    p = subprocess.run([sys.executable, str(SCRIPT), "--data-root", str(root), "--json"], cwd=REPO_ROOT,
                       capture_output=True, text=True, timeout=600)
    assert "Traceback" not in p.stdout + p.stderr, p.stderr
    rep = json.loads(p.stdout)
    assert p.returncode == 2 and rep["verdict"] == "NO_GPU" and rep["exit_code"] == 2
    assert "gpu" in {c["name"] for c in rep["checks"] if c["status"] == cge.FAIL}


@pytest.mark.l2
@pytest.mark.slow
def test_script_real_run_this_pc_no_gpu():
    """Real script, default data root (real processed RUOD, names only) on this CPU PC: exit 2, NO_GPU.
    Only `gpu` may FAIL. Takes > 60 s here (lists ~14k names over /mnt/c)."""
    if _gpu_visible():
        pytest.skip("a GPU is visible on this machine")
    if not (REPO_ROOT / "data" / "processed" / "ruod" / "ruod.yaml").exists() or not (REPO_ROOT / "weights" / "yolov13n.pt").exists():
        pytest.skip("processed RUOD or weights/yolov13n.pt absent")
    p = subprocess.run([sys.executable, str(SCRIPT), "--json"], cwd=REPO_ROOT, capture_output=True, text=True,
                       timeout=900)
    assert "Traceback" not in p.stdout + p.stderr, p.stderr
    rep = json.loads(p.stdout)
    assert p.returncode == 2 and rep["verdict"] == "NO_GPU"
    fails = {c["name"] for c in rep["checks"] if c["status"] == cge.FAIL}
    assert fails == {"gpu"}, [c for c in rep["checks"] if c["status"] == cge.FAIL]


def test_fp16_matmul_check_does_not_overflow():
    """BUG-009: a correct fp16 matmul must pass (the old fp16 sum overflowed to inf on every device)."""
    import torch

    assert cge.fp16_matmul_check("cpu") == "ok"
    if torch.cuda.is_available():
        assert cge.fp16_matmul_check("cuda:0") == "ok"
