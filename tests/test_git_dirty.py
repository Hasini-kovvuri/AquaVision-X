"""BUG-007 / FIX-007 acceptance: ``git.dirty`` in run manifests is accurate (training/env_info.py).

The live work tree is never modified. Each case builds a throwaway superproject with a submodule in
tmp_path (local ``git``, no network) that contains a byte-identical copy of the real
``training/env_info.py`` (it derives REPO_ROOT from its own location), and calls ``git_info()`` in a
subprocess there. Cases: clean (repeatedly), CRLF-only change in the submodule (clean, reported in
``dirty_eol_only_submodules``), real content changes in the submodule / superproject (staged or not),
a submodule at another commit, and combinations. A live-tree check verifies the real repo is
reported clean whenever it is clean by an independent ground truth.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.l2

REPO = Path(__file__).resolve().parents[1]
ENV_INFO = REPO / "training" / "env_info.py"
GIT_ENV = ["-c", "user.name=avx-test", "-c", "user.email=avx-test@example.invalid", "-c", "init.defaultBranch=main",
           "-c", "core.autocrlf=false", "-c", "protocol.file.allow=always"]

if shutil.which("git") is None:
    pytest.skip("git not available", allow_module_level=True)


def git(cwd: Path, *args: str) -> str:
    p = subprocess.run(["git", *GIT_ENV, *args], cwd=cwd, capture_output=True, text=True)
    assert p.returncode == 0, f"git {args} failed: {p.stderr}"
    return p.stdout


def git_info_at(repo: Path) -> dict:
    code = ("import json, sys; sys.path.insert(0, sys.argv[1]); import training.env_info as e; "
            "print(json.dumps({'module_file': e.__file__, **e.git_info()}))")
    p = subprocess.run([sys.executable, "-c", code, str(repo)], cwd=repo, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    gi = json.loads(p.stdout.strip().splitlines()[-1])
    # the copy under test must be the one imported (not the live repo's training package)
    assert Path(gi.pop("module_file")).resolve() == (repo / "training" / "env_info.py").resolve()
    return gi


@pytest.fixture()
def repo(tmp_path):
    """super/ (tracked: training/env_info.py, cfg.yaml) + submodule super/third_party/sub (LF text files)."""
    sub_src = tmp_path / "sub_src"
    sub_src.mkdir()
    git(sub_src, "init", "-q")
    (sub_src / "pkg").mkdir()
    (sub_src / "pkg" / "a.py").write_bytes(b"x = 1\ny = 2\n")
    (sub_src / "README.md").write_bytes(b"line one\nline two\n")
    git(sub_src, "add", "-A")
    git(sub_src, "commit", "-q", "-m", "sub v1")
    sup = tmp_path / "super"
    (sup / "training").mkdir(parents=True)
    git(sup, "init", "-q")
    shutil.copy2(ENV_INFO, sup / "training" / "env_info.py")
    (sup / "training" / "__init__.py").write_bytes(b"")
    (sup / "cfg.yaml").write_bytes(b"epochs: 300\n")
    git(sup, "submodule", "add", "-q", str(sub_src), "third_party/sub")
    git(sup, "add", "-A")
    git(sup, "commit", "-q", "-m", "super v1")
    sub = sup / "third_party" / "sub"
    git(sub, "config", "core.autocrlf", "false")
    return sup, sub


def test_env_info_copy_is_identical(repo):
    sup, _ = repo
    assert (sup / "training" / "env_info.py").read_bytes() == ENV_INFO.read_bytes()


def test_clean_checkout_reports_clean_repeatedly(repo):
    sup, _ = repo
    head = git(sup, "rev-parse", "HEAD").strip()
    for _ in range(3):
        gi = git_info_at(sup)
        assert gi["dirty"] is False and gi["dirty_eol_only_submodules"] == []
        assert gi["commit"] == head


def test_crlf_only_submodule_change_is_clean_and_reported(repo):
    sup, sub = repo
    f = sub / "pkg" / "a.py"
    orig = f.read_bytes()
    f.write_bytes(orig.replace(b"\n", b"\r\n"))  # what a Windows autocrlf=true checkout produces
    try:
        assert "third_party/sub" in git(sup, "status", "--porcelain", "--untracked-files=no")  # git itself: modified
        for _ in range(2):
            gi = git_info_at(sup)
            assert gi["dirty"] is False and gi["dirty_eol_only_submodules"] == ["third_party/sub"]
    finally:
        f.write_bytes(orig)
    assert git_info_at(sup)["dirty_eol_only_submodules"] == []


@pytest.mark.parametrize("staged", [False, True], ids=["unstaged", "staged"])
def test_real_submodule_change_is_dirty(repo, staged):
    sup, sub = repo
    f = sub / "pkg" / "a.py"
    orig = f.read_bytes()
    f.write_bytes(orig + b"z = 3\n")
    if staged:
        git(sub, "add", "pkg/a.py")
    gi = git_info_at(sup)
    assert gi["dirty"] is True and gi["dirty_eol_only_submodules"] == []


def test_real_change_plus_crlf_in_submodule_is_dirty(repo):
    sup, sub = repo
    (sub / "README.md").write_bytes(b"line one\r\nline two\r\n")  # EOL only
    (sub / "pkg" / "a.py").write_bytes(b"x = 1\ny = 999\n")  # real change
    assert git_info_at(sup)["dirty"] is True


@pytest.mark.parametrize("staged", [False, True], ids=["unstaged", "staged"])
def test_real_superproject_change_is_dirty(repo, staged):
    sup, _ = repo
    (sup / "cfg.yaml").write_bytes(b"epochs: 301\n")
    if staged:
        git(sup, "add", "cfg.yaml")
    assert git_info_at(sup)["dirty"] is True


def test_superproject_change_plus_crlf_submodule_is_dirty(repo):
    sup, sub = repo
    (sub / "README.md").write_bytes(b"line one\r\nline two\r\n")
    (sup / "cfg.yaml").write_bytes(b"epochs: 1\n")
    assert git_info_at(sup)["dirty"] is True


def test_submodule_at_other_commit_is_dirty(repo):
    sup, sub = repo
    (sub / "pkg" / "b.py").write_bytes(b"b = 1\n")
    git(sub, "add", "-A")
    git(sub, "commit", "-q", "-m", "sub v2")  # clean submodule work tree, but a different commit
    gi = git_info_at(sup)
    assert gi["dirty"] is True


def test_live_repo_reported_clean_when_clean():
    """The real checkout: repeated calls agree, and a tree that is clean by an independent ground truth
    (no superproject diff vs HEAD, submodule at its recorded commit, no submodule diff ignoring CR at
    EOL) is reported clean. Skipped while the live tree has real uncommitted changes."""
    sys.path.insert(0, str(REPO))
    from training.env_info import git_info

    runs = [git_info() for _ in range(3)]
    assert all(r == runs[0] for r in runs)
    sub = REPO / "third_party" / "yolov13"
    super_diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--ignore-submodules=all"], cwd=REPO).returncode
    sub_diff = subprocess.run(["git", "diff", "--ignore-cr-at-eol", "--quiet", "HEAD"], cwd=sub).returncode
    recorded = subprocess.run(["git", "ls-tree", "HEAD", "third_party/yolov13"], cwd=REPO, capture_output=True,
                              text=True).stdout.split()[2]
    sub_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=sub, capture_output=True, text=True).stdout.strip()
    if super_diff != 0 or sub_diff != 0 or recorded != sub_head:
        pytest.skip("live tree has real uncommitted changes; the clean case is covered by the tmp-repo tests")
    assert runs[0]["dirty"] is False
    assert runs[0]["submodule_yolov13_commit"] == recorded
