#!/usr/bin/env bash
# AquaVision-X: one-time, idempotent repo setup for line endings (FIX-007, fixes BUG-007).
#
# Usage (Git Bash on Windows, WSL or Linux; any directory):
#   bash scripts/setup_repo.sh
#
# Problem: Git for Windows checks the third_party/yolov13 submodule out with core.autocrlf=true
# (from its system config), so the working files are CRLF while the index blobs are LF. WSL git has
# no autocrlf, sees every such file as modified, and run manifests report git.dirty=true.
# The superproject is not affected (its .gitattributes forces eol=lf), but .gitattributes does not
# apply inside a submodule, and upstream YOLOv13 content must not be edited (AVX-PATCH register empty).
#
# What it does, in the submodule only:
#   1. refuses (exit 1) if the submodule has staged changes or real content changes
#      (anything beyond CR-at-end-of-line differences) -- nothing is overwritten in that case;
#   2. sets the submodule's LOCAL config core.autocrlf=false, so Windows git writes and compares
#      the blobs byte-for-byte, exactly like WSL/Linux git (core.eol is left unset: it only matters
#      for paths with a text attribute, and the submodule has no .gitattributes);
#   3. rewrites only the files whose working copy has CRLF while the index blob is LF, from the
#      index (git checkout-index -f), then refreshes the index stat cache (files that are
#      byte-identical to their blob but stat-dirty are re-added; index == HEAD is asserted).
# Safe to re-run. On a Linux/Kaggle clone step 3 finds nothing to do (only the config is set).
set -euo pipefail


repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sub_rel="third_party/yolov13"
sub="${repo}/${sub_rel}"

# Work inside the submodule (plain `git`, no -C <path>: works the same in Git Bash, WSL and Linux).
if ! cd "${sub}" 2>/dev/null || [ ! -e .git ] || ! git rev-parse --git-dir >/dev/null 2>&1; then
    echo "setup_repo: ${sub_rel} is not initialised; run: git submodule update --init" >&2
    exit 1
fi

# Files whose index blob is LF but whose working copy has CRLF (or mixed) line endings.
crlf_files() {
    git ls-files -z --eol | while IFS= read -r -d '' rec; do
        info="${rec%%$'\t'*}"
        path="${rec#*$'\t'}"
        case "${info}" in
            i/lf*w/crlf* | i/lf*w/mixed*) printf '%s\0' "${path}" ;;
        esac
    done
}
count_crlf() { crlf_files | tr -cd '\0' | wc -c | tr -d ' '; }

# 1. Refuse on real changes. --ignore-cr-at-eol: only CR-at-EOL differences are tolerated.
if ! git diff --cached --quiet; then
    echo "setup_repo: REFUSED: ${sub_rel} has staged changes; resolve them first." >&2
    exit 1
fi
if ! git -c core.autocrlf=false diff --ignore-cr-at-eol --quiet; then
    echo "setup_repo: REFUSED: ${sub_rel} has real content changes (not only line endings):" >&2
    git -c core.autocrlf=false diff --ignore-cr-at-eol --stat >&2
    exit 1
fi

before="$(count_crlf)"

# 2. Submodule-local config (local git config is not versioned, hence this script).
git config core.autocrlf false

# 3. Re-normalise the CRLF working files from the (LF) index, then refresh the stat cache.
list="$(mktemp)"
trap 'rm -f "${list}"' EXIT
if [ "${before}" != "0" ]; then
    crlf_files >"${list}"
    # checkout-index skips entries whose stat data still matches the index (Windows git recorded
    # them as clean under autocrlf=true), so first invalidate the stat cache by touching the mtime.
    xargs -0 touch -- <"${list}"
    git checkout-index -f -z --stdin <"${list}"
fi
# The index may still hold the old CRLF file sizes, and git treats a size mismatch as "modified"
# without re-reading the file. If (and only if) every working file is now byte-identical to its
# index blob, re-add the stat-dirty files: that stores the SAME blobs and records fresh stat data.
git diff-files -z --name-only >"${list}"
if [ -s "${list}" ]; then
    if ! git diff --quiet; then
        echo "setup_repo: ERROR: working files still differ from the index after normalisation:" >&2
        git diff --stat >&2
        exit 1
    fi
    xargs -0 git add -u -- <"${list}"
fi
git update-index -q --refresh >/dev/null 2>&1 || true
if ! git diff --cached --quiet; then
    echo "setup_repo: ERROR: the index no longer matches HEAD after normalisation:" >&2
    git diff --cached --stat >&2
    exit 1
fi

after="$(count_crlf)"
modified="$(git status --porcelain --untracked-files=no | wc -l | tr -d ' ')"
echo "setup_repo: ${sub_rel}: core.autocrlf=$(git config core.autocrlf);" \
     "CRLF working files (index LF): before=${before} after=${after};" \
     "tracked files reported modified: ${modified}"
if [ "${after}" != "0" ] || [ "${modified}" != "0" ]; then
    echo "setup_repo: WARNING: the submodule is still not clean; investigate before training." >&2
    exit 1
fi
