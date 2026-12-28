"""L1 tests of the crash-safe run wrapper (scripts/run_protocol.py) and the BUG-010 log filter."""

from __future__ import annotations

import json
import sys

import pytest
import torch

from conftest import REPO_ROOT

for d in ("scripts", "tests/l3"):
    if str(REPO_ROOT / d) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / d))
import check_quick_final as Q  # noqa: E402
import run_protocol as R  # noqa: E402

pytestmark = pytest.mark.l1


def make_run(tmp_path, epoch=None, backup=None):
    d = tmp_path / "run_s0"
    (d / "weights").mkdir(parents=True)
    if epoch is not None:
        torch.save({"epoch": epoch}, d / "weights/last.pt")
    if backup is not None:
        (d / "weights/backup").mkdir()
        torch.save({"epoch": backup}, d / "weights/backup/last.pt")
    return d


def test_decide_normal_states(tmp_path):
    assert R.decide(tmp_path / "none", 100) == ("fresh", 0)
    assert R.decide(make_run(tmp_path / "a"), 100) == ("fresh", 0)  # died before the first checkpoint
    assert R.decide(make_run(tmp_path / "b", epoch=41), 100) == ("resume", 42)
    assert R.decide(make_run(tmp_path / "c", epoch=98), 100) == ("resume", 99)
    assert R.decide(make_run(tmp_path / "d", epoch=99), 100) == ("eval", 100)  # never an extra epoch
    assert R.decide(make_run(tmp_path / "e", epoch=-1), 100) == ("eval", 100)  # stripped


def test_decide_done_needs_both_evaluations(tmp_path):
    d = make_run(tmp_path, epoch=-1)
    ok = json.dumps({"metrics": {"map50_95": 0.5}})
    (d / "avx_val_last.json").write_text(ok)
    assert R.decide(d, 100)[0] == "eval"
    (d / "avx_val_best.json").write_text(ok[:10])  # truncated by a kill
    assert R.decide(d, 100)[0] == "eval"
    (d / "avx_val_best.json").write_text(ok)
    assert R.decide(d, 100)[0] == "done"


def test_truncated_checkpoint_is_restored_from_backup(tmp_path):
    d = make_run(tmp_path, epoch=10, backup=9)
    last = d / "weights/last.pt"
    last.write_bytes(last.read_bytes()[:200])
    assert R.decide(d, 100) == ("resume", 10)
    assert R.load_ckpt(last)["epoch"] == 9
    assert (d / "weights/last_unreadable.pt").exists()


def test_backup_and_trim(tmp_path):
    d = make_run(tmp_path, epoch=3)
    R.backup_checkpoint(d / "weights")
    assert R.load_ckpt(d / "weights/backup/last.pt")["epoch"] == 3
    csv = d / "results.csv"
    csv.write_text("epoch,time\n1,5\n2,6\n3,7\n")
    assert R.trim_results(csv, 2) == 1
    assert csv.read_text() == "epoch,time\n1,5\n2,6\n"
    assert R.trim_results(csv, 2) == 0


NOISE = ('Exception in thread Thread-3 (_pin_memory_loop):\nTraceback (most recent call last):\n'
         '  File "x.py", line 1, in f\n    g()\nConnectionResetError: [Errno 104] Connection reset by peer\n')


def test_bug010_filter_accepts_only_the_teardown_traceback():
    assert Q.strip_teardown_noise("a\n" + NOISE + "b\n") == ("a\nb\n", 1)
    for other in (NOISE.replace("ConnectionResetError", "RuntimeError"),
                  NOISE.replace("_pin_memory_loop", "worker"),
                  NOISE.split("\n", 1)[1]):
        assert "Traceback" in Q.strip_teardown_noise(other)[0]


def test_compare_rule_uses_target_and_seed_std():
    import compare_runs as C

    base = {s: {"m": v} for s, v in enumerate((50.0, 50.4, 50.8))}  # mean 50.4, std 0.4
    assert C.compare(base, {0: {"m": 51.0}}, "m", 0.5)["met"] is True
    assert C.compare(base, {0: {"m": 51.0}}, "m", 0.5)["indicative"] is True
    assert C.compare(base, {0: {"m": 50.7}}, "m", 0.2)["met"] is False  # above target, inside the std
    r = C.compare(base, {s: {"m": v} for s, v in enumerate((51.0, 53.0, 55.0))}, "m", 0.5)
    assert r["met"] is True and r["indicative"] is False and r["paired"][0] == 1.0
    assert C.compare({0: {"m": 1.0}}, {0: {"m": 9.0}}, "m", 0.5)["met"] is None  # no std at all
