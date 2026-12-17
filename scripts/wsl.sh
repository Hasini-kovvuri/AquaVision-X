#!/usr/bin/env bash
# AquaVision-X: the ONE supported way for agents to run a command inside WSL from Git Bash
# on Windows (FIX-006, fixes BUG-006).
#
# Usage (from any directory; the command always runs in the repo root inside WSL):
#   bash scripts/wsl.sh python -m pytest tests/ -p no:cacheprovider -rA
#   bash scripts/wsl.sh python training/train.py --config configs/train/v0_baseline.yaml --smoke --device cpu
#   bash scripts/wsl.sh git status --porcelain
#   bash scripts/wsl.sh bash tests/l3/run_l3.sh          # multi-step work: put it in a script file
#
# Semantics:
#   * Runs `wsl.exe --cd <repo-in-WSL> --exec env GLIBC_TUNABLES=glibc.rtld.execstack=2 <cmd> <args...>`.
#     `--exec` starts the program directly, with NO intermediate Linux shell, so every argument
#     (spaces, single/double quotes, backslashes, `$`) arrives unchanged and nothing is expanded.
#   * If the first argument is `python`, it is mapped to `.venv-linux/bin/python` (the project venv).
#     Anything else runs as given (resolved on the Linux PATH, or relative to the repo root).
#   * The wrapper's own exit status IS the Linux command's exit status. Read it with `$?` in Git
#     Bash AFTER the wrapper returns. Never read `$?` or PIPESTATUS inside a `wsl -- bash -c '...'`
#     string: wsl.exe re-parses that string in another shell and expands them too early (BUG-006).
#   * Side-effect free: it changes no git config and no files.
#
# Environment overrides (optional):
#   AVX_WSL_REPO   Linux path of the repo root (skips the wslpath lookup).
#   AVX_WSL_DISTRO WSL distribution name (default: the WSL default distribution).
set -euo pipefail

if [ "$#" -eq 0 ]; then
    echo "usage: bash scripts/wsl.sh <command> [args...]   (python -> .venv-linux/bin/python)" >&2
    exit 2
fi

# Stop MSYS/Git Bash from rewriting /posix/paths in arguments into C:/... paths.
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL='*'

# Repo root = parent of this script's directory, as a Windows path (C:/...).
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_posix="$(cd "${script_dir}/.." && pwd)"
if command -v cygpath >/dev/null 2>&1; then
    repo_win="$(cygpath -m "${repo_posix}")"
else
    repo_win="$(cd "${repo_posix}" && pwd -W)"
fi

distro_args=()
if [ -n "${AVX_WSL_DISTRO:-}" ]; then
    distro_args=(-d "${AVX_WSL_DISTRO}")
fi

# Linux path of the repo: ask WSL itself (wslpath honours a custom automount root in wsl.conf).
if [ -n "${AVX_WSL_REPO:-}" ]; then
    repo_wsl="${AVX_WSL_REPO}"
else
    repo_wsl="$(wsl.exe "${distro_args[@]}" --exec wslpath -a -u "${repo_win}" | tr -d '\r')"
fi
if [ -z "${repo_wsl}" ]; then
    echo "scripts/wsl.sh: could not resolve the repo path inside WSL (from '${repo_win}')" >&2
    exit 2
fi

cmd="$1"
shift
if [ "${cmd}" = "python" ]; then
    cmd=".venv-linux/bin/python"
fi

rc=0
wsl.exe "${distro_args[@]}" --cd "${repo_wsl}" --exec \
    env GLIBC_TUNABLES=glibc.rtld.execstack=2 "${cmd}" "$@" || rc=$?
exit "${rc}"
