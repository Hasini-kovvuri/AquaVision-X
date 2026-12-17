"""BUG-006 / FIX-006 acceptance: scripts/wsl.sh returns real exit codes and passes arguments verbatim.

The checks live in tests/wsl/wsl_wrapper_acceptance.sh, which must run in Git Bash on Windows (the
environment the wrapper is for: it needs cygpath and wsl.exe). When pytest itself runs inside WSL, the
script is started through Git Bash's bash.exe via WSL interop. The test is SKIPPED, with the reason,
when that is not possible (no Git Bash, no WSL interop, or not on a Windows host).
Override the Git Bash location with AVX_GIT_BASH.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.slow]

REPO = Path(__file__).resolve().parents[1]
SCRIPT = "tests/wsl/wsl_wrapper_acceptance.sh"
GIT_BASH_CANDIDATES = ["/mnt/c/Program Files/Git/bin/bash.exe", "/mnt/c/Program Files/Git/usr/bin/bash.exe"]


def _git_bash() -> tuple[list[str] | None, str]:
    """Command prefix that runs a script in Git Bash, or (None, reason)."""
    if platform.system() == "Windows":  # (no Windows Python in this project, kept for completeness)
        gb = os.environ.get("AVX_GIT_BASH") or shutil.which("bash")
        return ([gb], "") if gb else (None, "Git Bash not found on PATH")
    if platform.system() != "Linux" or "microsoft" not in platform.release().lower():
        return None, "not running on a Windows host (wsl.exe unavailable): the wrapper is Windows-only"
    if not Path("/proc/sys/fs/binfmt_misc/WSLInterop").exists() and not Path(
            "/proc/sys/fs/binfmt_misc/WSLInterop-late").exists():
        return None, "WSL interop is disabled: cannot start Git Bash / wsl.exe from inside WSL"
    for c in [os.environ.get("AVX_GIT_BASH")] + GIT_BASH_CANDIDATES:
        if c and Path(c).exists():
            return [c], ""
    return None, f"Git Bash bash.exe not found (tried {GIT_BASH_CANDIDATES}; set AVX_GIT_BASH)"


def test_wsl_wrapper_acceptance():
    prefix, reason = _git_bash()
    if prefix is None:
        pytest.skip(f"BUG-006 wrapper acceptance not runnable here: {reason}")
    p = subprocess.run([*prefix, SCRIPT], cwd=REPO, capture_output=True, text=True, timeout=600)
    out = p.stdout.replace("\r", "")
    print(out)
    lines = [ln for ln in out.splitlines() if ln.startswith(("PASS ", "FAIL "))]
    assert not [ln for ln in lines if ln.startswith("FAIL ")], out + p.stderr
    assert len(lines) >= 14, out + p.stderr  # every check ran
    assert p.returncode == 0, out + p.stderr
