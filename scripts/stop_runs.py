"""Stop running protocol runs, each one right after its next completed checkpoint, then verify the checkpoints.

    python scripts/stop_runs.py [--at 16:45] [--dry-run]

First ends scripts/run_queue.py (so it cannot restart anything), then for every live run waits until
weights/last.pt AND its atomic copy in weights/backup/ are newer than the stop request, and terminates it.
Only processes of this user whose command line is run_protocol.py and whose PID is in the run's own
avx_sessions.jsonl are touched. Resume later with scripts/run_queue.py. Exit 0 = every checkpoint verified.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import csv
import json
import os
import signal
import time
from pathlib import Path

from _bootstrap import REPO_ROOT


def cmdline(pid: int) -> str:
    try:
        if os.stat(f"/proc/{pid}").st_uid != os.getuid():
            return ""
        if Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z":
            return ""
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode()
    except OSError:
        return ""


def live_runs(project: Path) -> dict[str, int]:
    out = {}
    for f in sorted(project.glob("*/avx_sessions.jsonl")):
        pid = int(json.loads(f.read_text().splitlines()[-1])["pid"])
        if "run_protocol.py" in cmdline(pid):
            out[f.parent.name] = pid
    return out


def saved_since(run: Path, t: float) -> bool:
    try:
        a, b = (run / "weights/last.pt").stat(), (run / "weights/backup/last.pt").stat()
    except OSError:
        return False
    return a.st_mtime > t and b.st_mtime >= a.st_mtime and a.st_size == b.st_size


def verify(run: Path) -> tuple[bool, str]:
    from run_protocol import load_ckpt

    res = []
    for f in ("last.pt", "backup/last.pt"):
        c = load_ckpt(run / "weights" / f)
        if c is None or c.get("optimizer") is None or c.get("ema") is None:
            return False, f"{f} unreadable or incomplete"
        finite = all(bool(v.isfinite().all()) for v in c["ema"].state_dict().values() if v.is_floating_point())
        if not finite:
            return False, f"{f} has non-finite weights"
        res.append(int(c["epoch"]) + 1)
    with open(run / "results.csv", newline="") as fh:
        logged = int(float(list(csv.reader(fh))[-1][0]))
    return res[0] == res[1] == logged, f"epochs: last.pt {res[0]}, backup {res[1]}, results.csv {logged}"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--at", default=None, help="HH:MM today")
    p.add_argument("--project", default=str(REPO_ROOT / "runs/train"))
    p.add_argument("--timeout", type=float, default=900)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    project = Path(a.project)
    say = lambda m: print(time.strftime("%H:%M:%S"), m, flush=True)  # noqa: E731
    if a.dry_run:
        say(f"live runs: {live_runs(project)}")
        return 0
    if a.at:
        t = time.strptime(time.strftime("%Y-%m-%d ") + a.at, "%Y-%m-%d %H:%M")
        say(f"waiting until {a.at}")
        while time.time() < time.mktime(t):
            time.sleep(1)
    start, runs = time.time(), live_runs(project)
    say(f"stop requested; live runs: {runs}")
    if project == REPO_ROOT / "runs/train":
        for d in Path("/proc").glob("[0-9]*"):
            c = cmdline(int(d.name)).split()
            if len(c) > 1 and c[1].endswith("run_queue.py"):
                os.kill(int(d.name), signal.SIGTERM)
                say(f"queue process {d.name} ended")
    waiting = dict(runs)
    while waiting and time.time() - start < a.timeout:
        for name, pid in list(waiting.items()):
            if not cmdline(pid):
                say(f"{name}: already ended")
            elif saved_since(project / name, start):
                os.kill(pid, signal.SIGTERM)
                say(f"{name}: checkpoint saved, stopped pid {pid}")
            else:
                continue
            del waiting[name]
        time.sleep(0.2)
    if waiting:
        say(f"NO NEW CHECKPOINT within {a.timeout:.0f} s, still running: {waiting}")
    time.sleep(8)  # loader workers notice the dead parent within about 5 s
    ok = not waiting
    for name in runs:
        good, msg = verify(project / name)
        ok &= good
        say(f"{name}: {'OK' if good else 'PROBLEM'}  {msg}")
    say("ALL OK" if ok else "NOT ALL OK")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
