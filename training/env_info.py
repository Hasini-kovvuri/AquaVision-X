"""Environment, git and file-hash information for run manifests and result files.

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import hashlib
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]

# GPU install profiles (README_TRAINING.md §2; Research MSG-018). ONE profile is chosen before
# V0 seed 0 and used for every run of every version. Value = expected torch "major.minor".
ENV_PROFILES: dict[str, dict[str, str]] = {
    "A": {"torch": "2.2", "torchvision": "0.17", "cuda": "12.1", "gpus": "Ampere/Ada/Hopper (default)"},
    "B": {"torch": "2.7", "torchvision": "0.22", "cuda": "12.8", "gpus": "Blackwell / RTX 50xx only"},
}


def torch_major_minor(version: str | None) -> str | None:
    """'2.2.2+cu121' -> '2.2'; None stays None."""
    if not version:
        return None
    parts = version.split("+")[0].split(".")
    return ".".join(parts[:2]) if len(parts) >= 2 else None


def nvidia_driver_version() -> str | None:
    """Driver version from nvidia-smi (first GPU), or None if unavailable."""
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=30,
        )
        lines = out.stdout.strip().splitlines() if out.returncode == 0 else []
        return lines[0].strip() if lines else None
    except (OSError, subprocess.SubprocessError):
        return None


def sha256_file(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def _git(args: list[str], cwd: Path = REPO_ROOT) -> str | None:
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30)
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _git_rc(args: list[str], cwd: Path = REPO_ROOT) -> int | None:
    """Exit status of a git command (None if git cannot run)."""
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, timeout=60).returncode
    except (OSError, subprocess.SubprocessError):
        return None


DIRTY_METHOD = (
    "git status --porcelain=v2 --untracked-files=no; a submodule whose only change is modified "
    "working-tree content (XY '.M', sub 'S.M.') is re-checked with "
    "'git diff --ignore-cr-at-eol --quiet HEAD' inside it and counted clean if that passes"
)


def git_dirty() -> tuple[bool | None, list[str]]:
    """(dirty, eol_only_submodules) for tracked files in the superproject and its submodules.

    BUG-007: on a Windows checkout used from WSL, submodule files can differ from the index only by
    CRLF line endings (Windows git autocrlf vs WSL git), so plain ``git status`` flags the submodule
    as modified depending on stat-cache timing. Real content changes (superproject or submodule,
    staged or not, or a submodule at a different commit) still count as dirty. Submodules are NOT
    ignored: only their CR-at-EOL-only differences are, and the affected paths are reported.
    """
    status = _git(["status", "--porcelain=v2", "--untracked-files=no"])  # tracked changes only
    if status is None:
        return None, []
    dirty = False
    eol_only: list[str] = []
    for line in status.splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split(" ", 8)
        # Ordinary changed entry: "1 XY sub mH mI mW hH hI path"
        if fields[0] == "1" and len(fields) == 9 and fields[1] == ".M" and fields[2].startswith("S.M"):
            sub_path = fields[8]
            rc = _git_rc(["diff", "--ignore-cr-at-eol", "--quiet", "HEAD"], cwd=REPO_ROOT / sub_path)
            if rc == 0:
                eol_only.append(sub_path)
                continue
            if rc is None:
                return None, eol_only
        dirty = True
    return dirty, eol_only


def git_info() -> dict[str, Any]:
    dirty, eol_only = git_dirty()
    return {
        "commit": _git(["rev-parse", "HEAD"]),
        "branch": _git(["rev-parse", "--abbrev-ref", "HEAD"]),
        "dirty": dirty,
        "dirty_method": DIRTY_METHOD,
        "dirty_eol_only_submodules": eol_only,
        "submodule_yolov13_commit": _git(["rev-parse", "HEAD"], cwd=REPO_ROOT / "third_party" / "yolov13"),
    }


def env_info() -> dict[str, Any]:
    info: dict[str, Any] = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor(),
    }
    try:
        import torch

        info["torch"] = torch.__version__
        info["torch_major_minor"] = torch_major_minor(torch.__version__)
        info["cuda_available"] = torch.cuda.is_available()
        info["cuda_version"] = torch.version.cuda
        info["cudnn"] = torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None
        if torch.cuda.is_available():
            info["gpus"] = [
                {
                    "name": torch.cuda.get_device_name(i),
                    "capability": ".".join(map(str, torch.cuda.get_device_capability(i))),
                    "total_memory_bytes": torch.cuda.get_device_properties(i).total_memory,
                }
                for i in range(torch.cuda.device_count())
            ]
            info["nvidia_driver"] = nvidia_driver_version()
    except ImportError:
        info["torch"] = None
        info["torch_major_minor"] = None
    for mod in ("torchvision", "ultralytics", "numpy", "onnx", "onnxruntime", "onnxslim", "cv2", "pycocotools"):
        try:
            m = __import__(mod)
            info[mod] = getattr(m, "__version__", "unknown")
        except ImportError:
            info[mod] = None
    try:
        import ultralytics

        info["ultralytics_path"] = str(Path(ultralytics.__file__).parent)
        default_yaml = Path(ultralytics.__file__).parent / "cfg" / "default.yaml"
        info["ultralytics_default_yaml_sha256"] = sha256_file(default_yaml) if default_yaml.exists() else None
    except ImportError:
        pass
    try:
        from models.registry import flash_attn_disabled

        info["flash_attn_disabled"] = flash_attn_disabled()
    except Exception as e:  # report, never hide
        info["flash_attn_disabled"] = f"unknown ({e})"
    try:
        import flash_attn  # noqa: F401

        info["flash_attn_installed"] = True
    except Exception:  # ImportError, or a broken CUDA build raising at import
        info["flash_attn_installed"] = False
    return info
