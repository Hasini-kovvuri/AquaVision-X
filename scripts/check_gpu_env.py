"""Pre-flight check for a training machine (Linux + NVIDIA GPU). Run it BEFORE any training.

    python scripts/check_gpu_env.py                       # human-readable report
    python scripts/check_gpu_env.py --json                # machine-readable report (stdout)
    python scripts/check_gpu_env.py --data-root /path/to/processed/ruod

What it checks (README_TRAINING.md §4):
  * GPU model(s) and VRAM (torch and nvidia-smi), NVIDIA driver, CUDA availability, the torch build's
    CUDA version, cuDNN, and a tiny fp16 matmul on GPU 0 (catches "no kernel image" builds).
  * Python, PyTorch, torchvision and ultralytics versions; ultralytics must be the vendored YOLOv13
    fork in third_party/yolov13 (found with importlib, not imported), at the submodule commit that
    the superproject records.
  * DEC-014: albumentations must NOT be importable (it silently changes the augmentation recipe).
    DEC-004: flash-attn must NOT be importable.
  * Free disk space at the repo root and at the data root.
  * RUOD: the committed split lists configs/splits/ruod_{train,val,test}.txt have the expected SHA256
    and line counts (8330 / 1470 / 4200, = split_manifest.json "counts"); the processed YOLO layout
    under the data root exists; for each split the image FILENAMES equal the split list and every
    image has a label file; ruod.yaml's `path` points at the data root.
  * weights/yolov13n.pt SHA256 against configs/train/common.yaml `pretrained_sha256` (the same source
    training/train.py uses).

Test-split rule (CLAUDE.md §6 rule 5): for images/test and labels/test this script only LISTS and COUNTS
file names. It never opens a test image or label file and never runs a model.

Exit codes:
  0  READY    a CUDA GPU works and nothing blocking was found (warnings may remain; read them)
  1  BLOCKED  a GPU is present but at least one blocking problem was found
  2  NO_GPU   no NVIDIA GPU visible (neither torch nor nvidia-smi). The other checks still run and
              are reported, so the same command is useful on a CPU-only machine.
An NVIDIA GPU that torch cannot use (e.g. a CPU-only torch build) is BLOCKED (1), not NO_GPU.

Pure functions + main(argv) so tests can call each check with temporary directories.
Status: written 2026-12-18 (Development, autonomous-run step 3). First run on a GPU machine 2026-12-28
(NVIDIA B200), which exposed BUG-009 (fixed: fp16_matmul_check).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401  (puts the repo root on sys.path)

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

from _bootstrap import REPO_ROOT
from training.env_info import ENV_PROFILES, nvidia_driver_version, sha256_file, torch_major_minor

# ----------------------------------------------------------------------------- expected values
# SHA256 of the committed split lists (LF line endings, git blob content), as committed in 1288747
# (DEC-006 commit; unchanged since) and recorded in docs/tracking/experiments.md (split row).
# They live here because configs/ is frozen under DEC-019; prepare_ruod.py reuses these files.
EXPECTED_SPLIT_SHA256: dict[str, str] = {
    "ruod_train.txt": "79d474aec4046a21e04a2819f7f406d3f376d9c56cc7088c06932860230aac2c",
    "ruod_val.txt": "90335af967f51ff4066739f3b2ffd5842e7372424a9f293dad3275486cd7b2fa",
    "ruod_test.txt": "05821b3b6dd564b930ac963bc34bbb970517889b6d775edbabdcc41145a6e876",
}
EXPECTED_SPLIT_MANIFEST_SHA256 = "92cd51e3b77cf0505a2757f67f44f68c8d3d3f3b4bfe10107d5f887487badb96"
EXPECTED_SPLIT_COUNTS: dict[str, int] = {"train": 8330, "val": 1470, "test": 4200}
SPLITS = ("train", "val", "test")
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
FORBIDDEN_PACKAGES: dict[str, str] = {
    "albumentations": "DEC-014: if importable, Ultralytics silently adds albumentations transforms, "
                      "which changes the frozen augmentation recipe. pip uninstall albumentations",
    "flash_attn": "DEC-004: flash-attn is disabled for training and ONNX export; it must not be "
                  "installed. pip uninstall flash-attn",
}
DEFAULT_MIN_FREE_GB = 10.0  # heuristic warning threshold only (README_TRAINING.md §1), not measured

OK, WARN, FAIL, INFO = "ok", "warn", "fail", "info"


@dataclass
class Check:
    """One check result. status: ok / warn / fail (blocking) / info."""

    name: str
    status: str
    detail: str
    data: dict[str, Any] = field(default_factory=dict)


# ----------------------------------------------------------------------------- small helpers
def _run(cmd: list[str], cwd: Path | None = None, timeout: int = 30) -> tuple[int | None, str]:
    """(returncode, stdout) of a command; (None, '') if it cannot be started."""
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return out.returncode, out.stdout
    except (OSError, subprocess.SubprocessError):
        return None, ""


def _load_yaml(path: Path) -> dict[str, Any]:
    import yaml

    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _existing_ancestor(path: Path) -> Path:
    p = path.resolve()
    while not p.exists() and p != p.parent:
        p = p.parent
    return p


def _list_names(d: Path, exts: set[str] | None = None) -> list[str]:
    """File names in a directory (no file is opened)."""
    return sorted(p.name for p in d.iterdir() if p.is_file() and (exts is None or p.suffix.lower() in exts))


# ----------------------------------------------------------------------------- GPU / CUDA
def query_nvidia_smi(runner: Callable[..., tuple[int | None, str]] = _run) -> list[dict[str, str]]:
    """GPUs listed by nvidia-smi ([] if nvidia-smi is missing or fails)."""
    rc, out = runner(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                      "--format=csv,noheader,nounits"])
    if rc != 0:
        return []
    gpus = []
    for line in out.strip().splitlines():
        parts = [s.strip() for s in line.split(",")]
        if len(parts) >= 3:
            gpus.append({"name": parts[0], "memory_total_mib": parts[1], "driver": parts[2]})
    return gpus


def fp16_matmul_check(device: str) -> str:
    """'ok' if a 64x64 fp16 matmul on `device` is correct, else 'wrong result ...'. May raise.

    FIX-009 (BUG-009): the sum is taken in fp32. The expected total, 64**3 = 262144, exceeds the
    fp16 maximum (65504), so an fp16 sum is inf on every device even when the matmul is right.
    """
    import torch

    a = torch.ones(64, 64, device=device, dtype=torch.float16)
    val = float((a @ a).float().sum().item())
    return "ok" if val == 64.0 * 64 * 64 else f"wrong result {val}"


def collect_torch_info() -> dict[str, Any]:
    """torch / CUDA / cuDNN facts. Never raises: errors are reported in 'error'."""
    info: dict[str, Any] = {"torch": None, "torch_cuda_build": None, "cuda_available": False,
                            "cudnn": None, "gpus": [], "kernel_check": None, "error": None}
    try:
        import torch
    except Exception as e:  # ImportError or a broken install
        info["error"] = f"import torch failed: {e}"
        return info
    info["torch"] = torch.__version__
    info["torch_cuda_build"] = torch.version.cuda  # None for a CPU-only build
    try:
        info["cudnn"] = torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None
        info["cuda_available"] = bool(torch.cuda.is_available())
        if info["cuda_available"]:
            for i in range(torch.cuda.device_count()):
                prop = torch.cuda.get_device_properties(i)
                info["gpus"].append({"index": i, "name": prop.name,
                                     "capability": f"{prop.major}.{prop.minor}",
                                     "total_memory_gib": round(prop.total_memory / 2**30, 2)})
            try:  # a tiny fp16 matmul: fails with "no kernel image" if the build lacks this GPU's arch
                info["kernel_check"] = fp16_matmul_check("cuda:0")
            except Exception as e:
                info["kernel_check"] = f"failed: {e}"
    except Exception as e:
        info["error"] = f"CUDA query failed: {e}"
    return info


def check_gpu(tinfo: dict[str, Any], smi: list[dict[str, str]]) -> tuple[list[Check], bool]:
    """Checks for GPU / CUDA. Returns (checks, gpu_present); gpu_present = any NVIDIA GPU seen."""
    checks: list[Check] = []
    gpu_present = bool(tinfo.get("gpus")) or bool(smi)
    data = {"torch_gpus": tinfo.get("gpus"), "nvidia_smi_gpus": smi,
            "torch_cuda_build": tinfo.get("torch_cuda_build"), "cudnn": tinfo.get("cudnn")}
    if not gpu_present:
        checks.append(Check("gpu", FAIL, "no NVIDIA GPU visible (torch.cuda.is_available() is False and "
                                         "nvidia-smi lists no GPU). Training needs one CUDA GPU.", data))
        return checks, False
    if not tinfo.get("cuda_available"):
        why = ("torch is a CPU-only build (torch.version.cuda is None); reinstall torch from a CUDA index"
               if tinfo.get("torch") and not tinfo.get("torch_cuda_build")
               else tinfo.get("error") or "torch cannot use the GPU (driver / CUDA mismatch?)")
        checks.append(Check("gpu", FAIL, f"nvidia-smi sees {len(smi)} GPU(s) but torch cannot use CUDA: {why}", data))
        return checks, True
    names = ", ".join(f"{g['name']} ({g['total_memory_gib']} GiB, sm_{g['capability'].replace('.', '')})"
                      for g in tinfo["gpus"])
    checks.append(Check("gpu", OK, f"{len(tinfo['gpus'])} CUDA GPU(s): {names}", data))
    if len(tinfo["gpus"]) > 1:
        checks.append(Check("gpu_count", WARN, "more than one GPU visible; training/train.py uses ONE GPU "
                                               "(--device 0). Set CUDA_VISIBLE_DEVICES to pin it."))
    kc = tinfo.get("kernel_check")
    checks.append(Check("cuda_kernel", OK if kc == "ok" else FAIL,
                        "fp16 matmul on cuda:0 " + (kc or "not run")
                        + ("" if kc == "ok" else " (torch build may lack this GPU's architecture)")))
    return checks, True


# ----------------------------------------------------------------------------- software
def check_versions(tinfo: dict[str, Any], find_spec: Callable[[str], Any] = importlib.util.find_spec,
                   repo_root: Path = REPO_ROOT) -> list[Check]:
    """Python / torch / torchvision / ultralytics versions and the install profile."""
    checks: list[Check] = []
    py = sys.version.split()[0]
    checks.append(Check("python", OK if py.startswith("3.11.") else WARN,
                        f"Python {py}" + ("" if py.startswith("3.11.") else " (the project pins Python 3.11)")))
    tv = tinfo.get("torch")
    if tv is None:
        checks.append(Check("torch", FAIL, tinfo.get("error") or "torch not importable"))
    else:
        mm = torch_major_minor(tv)
        prof = [k for k, v in ENV_PROFILES.items() if v["torch"] == mm]
        checks.append(Check("torch", OK if prof else WARN,
                            f"torch {tv} (CUDA build {tinfo.get('torch_cuda_build')}, cuDNN {tinfo.get('cudnn')}); "
                            + (f"matches install profile {prof[0]}" if prof else
                               "matches no documented profile (A: 2.2.x/cu121, B: 2.7.x/cu128); "
                               "allowed only if the SAME build is used for every run, and recorded"),
                            {"profile": prof[0] if prof else None}))
    try:
        import torchvision

        checks.append(Check("torchvision", OK, f"torchvision {torchvision.__version__}"))
    except Exception as e:
        checks.append(Check("torchvision", FAIL, f"torchvision not importable: {e}"))
    # ultralytics: locate without importing (import has side effects such as a settings file)
    spec = find_spec("ultralytics")
    fork = (repo_root / "third_party" / "yolov13").resolve()
    if spec is None or not spec.origin:
        checks.append(Check("ultralytics", FAIL, "ultralytics not installed; run pip install -r requirements.txt"))
    else:
        origin = Path(spec.origin).resolve()
        try:
            from importlib.metadata import version as _ver

            uv = _ver("ultralytics")
        except Exception:
            uv = "unknown"
        if origin.is_relative_to(fork):
            checks.append(Check("ultralytics", OK, f"ultralytics {uv} from the vendored fork ({origin.parent})"))
        else:
            checks.append(Check("ultralytics", FAIL, f"ultralytics {uv} is imported from {origin.parent}, not from "
                                                     f"{fork}: the PyPI package is installed. pip uninstall "
                                                     "ultralytics, then pip install -r requirements.txt"))
    return checks


def check_forbidden_packages(find_spec: Callable[[str], Any] = importlib.util.find_spec) -> list[Check]:
    """DEC-014 (albumentations) and DEC-004 (flash-attn) must not be importable."""
    checks = []
    for mod, why in FORBIDDEN_PACKAGES.items():
        try:
            present = find_spec(mod) is not None
        except (ImportError, ValueError):
            present = True  # a broken install still counts as present
        checks.append(Check(f"absent:{mod}", FAIL if present else OK,
                            f"{mod} is importable. {why}" if present else f"{mod} not installed"))
    return checks


def check_submodule(repo_root: Path = REPO_ROOT, runner: Callable[..., tuple[int | None, str]] = _run) -> Check:
    """The YOLOv13 submodule HEAD must equal the commit recorded by the superproject."""
    rc1, want = runner(["git", "rev-parse", "HEAD:third_party/yolov13"], cwd=repo_root)
    rc2, have = runner(["git", "rev-parse", "HEAD"], cwd=repo_root / "third_party" / "yolov13")
    want, have = want.strip(), have.strip()
    if rc1 != 0 or rc2 != 0 or not want or not have:
        return Check("submodule", FAIL, "cannot read the third_party/yolov13 submodule commit "
                                        "(clone with --recursive, then git submodule update --init)")
    if want != have:
        return Check("submodule", FAIL, f"third_party/yolov13 is at {have[:12]}, the repo records {want[:12]}; "
                                        "run git submodule update --init")
    return Check("submodule", OK, f"third_party/yolov13 at {have[:12]} (as recorded)")


# ----------------------------------------------------------------------------- disk
def check_disk(paths: dict[str, Path], min_free_gb: float) -> list[Check]:
    checks = []
    for label, p in paths.items():
        base = _existing_ancestor(p)
        free_gb = shutil.disk_usage(base).free / 1e9
        st = OK if free_gb >= min_free_gb else WARN
        checks.append(Check(f"disk:{label}", st, f"{free_gb:.1f} GB free at {base}"
                            + ("" if st == OK else f" (below the {min_free_gb:g} GB heuristic)"),
                            {"path": str(base), "free_gb": round(free_gb, 2)}))
    return checks


# ----------------------------------------------------------------------------- data
def check_split_files(splits_dir: Path, expected: dict[str, str] = EXPECTED_SPLIT_SHA256,
                      expected_counts: dict[str, int] = EXPECTED_SPLIT_COUNTS,
                      expected_manifest_sha: str | None = EXPECTED_SPLIT_MANIFEST_SHA256,
                      ) -> tuple[list[Check], dict[str, list[str]]]:
    """SHA256 + line counts of the committed split lists. Returns (checks, {split: names})."""
    checks: list[Check] = []
    lists: dict[str, list[str]] = {}
    man_path = splits_dir / "split_manifest.json"
    man_counts: dict[str, int] = {}
    if man_path.exists():
        h = sha256_file(man_path)
        ok = expected_manifest_sha is None or h == expected_manifest_sha
        checks.append(Check("split_manifest", OK if ok else FAIL,
                            f"split_manifest.json sha256 {h[:12]}…" + ("" if ok else f" != expected {expected_manifest_sha[:12]}…"
                                                                       " (CRLF line endings or a changed file)")))
        try:
            man_counts = json.loads(man_path.read_text(encoding="utf-8")).get("counts", {})
        except ValueError as e:
            checks.append(Check("split_manifest", FAIL, f"split_manifest.json unreadable: {e}"))
    else:
        checks.append(Check("split_manifest", FAIL, f"{man_path} missing"))
    for split in SPLITS:
        fname = f"ruod_{split}.txt"
        p = splits_dir / fname
        if not p.exists():
            checks.append(Check(f"split:{split}", FAIL, f"{p} missing (it is committed; check the clone)"))
            continue
        h = sha256_file(p)
        names = p.read_text(encoding="utf-8").split()
        lists[split] = names
        want_n = expected_counts.get(split)
        problems = []
        if expected.get(fname) and h != expected[fname]:
            problems.append(f"sha256 {h[:12]}… != expected {expected[fname][:12]}… (CRLF line endings or a changed split)")
        if want_n is not None and len(names) != want_n:
            problems.append(f"{len(names)} names, expected {want_n}")
        if man_counts.get(split) is not None and man_counts[split] != len(names):
            problems.append(f"split_manifest.json counts {man_counts[split]}")
        checks.append(Check(f"split:{split}", FAIL if problems else OK,
                            f"{fname}: {len(names)} names, sha256 {h[:12]}…" + ("; " + "; ".join(problems) if problems else ""),
                            {"sha256": h, "n": len(names)}))
    return checks, lists


def _diff_summary(want: Iterable[str], have: Iterable[str]) -> str:
    w, h = set(want), set(have)
    miss, extra = sorted(w - h), sorted(h - w)
    return f"{len(miss)} missing (e.g. {miss[:3]}), {len(extra)} unexpected (e.g. {extra[:3]})"


def check_dataset(data_root: Path, lists: dict[str, list[str]]) -> list[Check]:
    """Processed YOLO layout under data_root vs the split lists. Lists names only, opens no image."""
    checks: list[Check] = []
    yaml_path = data_root / "ruod.yaml"
    if not data_root.is_dir():
        return [Check("data_root", FAIL, f"{data_root} does not exist: run scripts/download_ruod.py and "
                                         "scripts/prepare_ruod.py (README_TRAINING.md §3)")]
    if not yaml_path.exists():
        checks.append(Check("data_yaml", FAIL, f"{yaml_path} missing (written by scripts/prepare_ruod.py)"))
    else:
        try:
            ypath = Path(str(_load_yaml(yaml_path).get("path", "")))
            same = ypath.is_absolute() and ypath.resolve() == data_root.resolve()
            checks.append(Check("data_yaml", OK if same else FAIL,
                                f"ruod.yaml path = {ypath}" + ("" if same else f"; expected {data_root.resolve()} "
                                                                               "(re-run prepare_ruod.py on THIS machine)")))
        except Exception as e:
            checks.append(Check("data_yaml", FAIL, f"ruod.yaml unreadable: {e}"))
    for extra in ("prepare_manifest.json", "annotations/instances_val.json", "annotations/instances_test.json"):
        p = data_root / extra
        checks.append(Check(f"data_file:{extra}", OK if p.exists() else FAIL,
                            f"{extra} " + ("present" if p.exists() else "missing (re-run scripts/prepare_ruod.py)")))
    for split in SPLITS:
        img_dir, lab_dir = data_root / "images" / split, data_root / "labels" / split
        if not img_dir.is_dir() or not lab_dir.is_dir():
            checks.append(Check(f"data:{split}", FAIL, f"images/{split} or labels/{split} missing under {data_root}"))
            continue
        imgs = _list_names(img_dir, IMG_EXT)
        labs = _list_names(lab_dir, {".txt"})
        problems = []
        want = lists.get(split)
        if want is not None and set(imgs) != set(want):
            problems.append("images differ from the split list: " + _diff_summary(want, imgs))
        img_stems = {Path(n).stem for n in imgs}
        lab_stems = {Path(n).stem for n in labs}
        if img_stems != lab_stems:
            problems.append("labels differ from images: " + _diff_summary(img_stems, lab_stems))
        checks.append(Check(f"data:{split}", FAIL if problems else OK,
                            f"{split}: {len(imgs)} images, {len(labs)} labels"
                            + (f" (= ruod_{split}.txt)" if want is not None and not problems else "")
                            + ("; " + "; ".join(problems) if problems else ""),
                            {"images": len(imgs), "labels": len(labs)}))
    return checks


def check_weights(weights: Path, expected_sha: str | None) -> Check:
    if not weights.exists():
        return Check("weights", FAIL, f"{weights} missing (download it, README_TRAINING.md §3)")
    h = sha256_file(weights)
    if expected_sha and h != expected_sha:
        return Check("weights", FAIL, f"{weights.name} sha256 {h} != expected {expected_sha} (train.py refuses it)")
    return Check("weights", OK, f"{weights.name} sha256 {h[:12]}… matches configs/train/common.yaml",
                 {"sha256": h})


# ----------------------------------------------------------------------------- verdict
def decide_exit_code(checks: list[Check], gpu_present: bool) -> tuple[int, str]:
    """2 = no GPU (takes precedence); 1 = any blocking (fail) check; 0 = ready."""
    if not gpu_present:
        return 2, "NO_GPU"
    if any(c.status == FAIL for c in checks):
        return 1, "BLOCKED"
    return 0, "READY"


def run_checks(data_root: Path, repo_root: Path = REPO_ROOT, min_free_gb: float = DEFAULT_MIN_FREE_GB,
               ) -> dict[str, Any]:
    common = _load_yaml(repo_root / "configs" / "train" / "common.yaml")
    tinfo = collect_torch_info()
    smi = query_nvidia_smi()
    checks, gpu_present = check_gpu(tinfo, smi)
    checks += check_versions(tinfo, repo_root=repo_root)
    checks += check_forbidden_packages()
    checks.append(check_submodule(repo_root))
    checks += check_disk({"repo": repo_root, "data_root": data_root}, min_free_gb)
    split_checks, lists = check_split_files(repo_root / "configs" / "splits")
    checks += split_checks
    checks += check_dataset(data_root, lists)
    checks.append(check_weights(repo_root / common.get("pretrained_weights", "weights/yolov13n.pt"),
                                common.get("pretrained_sha256")))
    code, verdict = decide_exit_code(checks, gpu_present)
    return {
        "tool": "scripts/check_gpu_env.py",
        "verdict": verdict,
        "exit_code": code,
        "data_root": str(data_root),
        "facts": {"python": sys.version.split()[0], "torch": tinfo.get("torch"),
                  "torch_cuda_build": tinfo.get("torch_cuda_build"), "cuda_available": tinfo.get("cuda_available"),
                  "cudnn": tinfo.get("cudnn"), "gpus": tinfo.get("gpus"), "nvidia_smi_gpus": smi,
                  "nvidia_driver": nvidia_driver_version() if smi else None,
                  "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES")},
        "checks": [asdict(c) for c in checks],
        "test_split_access": "file names listed and counted only; no test image or label opened",
    }


def format_text(report: dict[str, Any]) -> str:
    tag = {OK: "OK  ", WARN: "WARN", FAIL: "FAIL", INFO: "INFO"}
    lines = [f"AquaVision-X GPU pre-flight ({report['tool']})", f"data root: {report['data_root']}", ""]
    for c in report["checks"]:
        lines.append(f"[{tag.get(c['status'], c['status'])}] {c['name']}: {c['detail']}")
    n_fail = sum(c["status"] == FAIL for c in report["checks"])
    n_warn = sum(c["status"] == WARN for c in report["checks"])
    lines += ["", f"VERDICT: {report['verdict']} (exit {report['exit_code']}); {n_fail} blocking, {n_warn} warnings"]
    if report["verdict"] == "NO_GPU":
        lines.append("No NVIDIA GPU: this machine cannot run training (the other checks above still apply).")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="AquaVision-X pre-flight check for a Linux + NVIDIA training machine")
    p.add_argument("--data-root", default=None,
                   help="processed RUOD dir with ruod.yaml (default: the parent of `data` in configs/train/common.yaml)")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    p.add_argument("--min-free-gb", type=float, default=DEFAULT_MIN_FREE_GB,
                   help="warn below this much free disk (heuristic, default %(default)s)")
    a = p.parse_args(argv)
    try:
        if a.data_root:
            data_root = Path(a.data_root)
        else:
            common = _load_yaml(REPO_ROOT / "configs" / "train" / "common.yaml")
            data_root = (REPO_ROOT / common.get("data", "data/processed/ruod/ruod.yaml")).parent
        report = run_checks(data_root.resolve(), min_free_gb=a.min_free_gb)
    except Exception as e:  # report cleanly, never a traceback
        report = {"tool": "scripts/check_gpu_env.py", "verdict": "BLOCKED", "exit_code": 1,
                  "data_root": str(a.data_root), "facts": {},
                  "checks": [asdict(Check("internal", FAIL, f"{type(e).__name__}: {e}"))]}
    print(json.dumps(report, indent=2, default=str) if a.json else format_text(report))
    return int(report["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
