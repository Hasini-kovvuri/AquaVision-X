"""Run a list of protocol runs, a few at a time; re-run the same command after a crash to continue.

    python scripts/run_queue.py --parallel 3 v0_baseline:0 v1_lacfm_dc:0 v2_dcep:0 v0_baseline:1 v0_baseline:2

Each item is <config name>:<seed> and is handled by scripts/run_protocol.py, which skips finished runs and
resumes unfinished ones. A run that fails is restarted (and so resumed) at most --retries times.
Logs: runs/queue/<config>_s<seed>.log. State: runs/queue/state.json. Failing runs do not stop the others.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "queue"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("runs", nargs="+")
    p.add_argument("--parallel", type=int, default=3)
    p.add_argument("--retries", type=int, default=3)
    p.add_argument("--max-gb", type=float, default=12.4, help="PyTorch memory cap per run")
    p.add_argument("--stagger", type=float, default=20.0, help="seconds between starts")
    a = p.parse_args()
    items = []
    for r in a.runs:
        cfg, _, seed = r.partition(":")
        if not (ROOT / f"configs/train/{cfg}.yaml").exists() or not seed.isdigit():
            raise SystemExit(f"bad run {r!r}; expected <config name>:<seed>")
        items.append((cfg, seed))
    OUT.mkdir(parents=True, exist_ok=True)
    state = {f"{c}:{s}": {"status": "waiting", "attempts": 0} for c, s in items}
    pending, active = list(items), {}

    def save():
        tmp = OUT / "state.tmp"
        tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
        tmp.replace(OUT / "state.json")

    while pending or active:
        while pending and len(active) < a.parallel:
            c, s = pending.pop(0)
            log = open(OUT / f"{c}_s{s}.log", "a", encoding="utf-8")
            proc = subprocess.Popen([sys.executable, "scripts/run_protocol.py", "--config", f"configs/train/{c}.yaml",
                                     "--seed", s, "--max-gb", str(a.max_gb)], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            st = state[f"{c}:{s}"]
            st.update(status="running", pid=proc.pid, started=time.strftime("%F %T"), attempts=st["attempts"] + 1)
            active[(c, s)] = proc
            print(f"{time.strftime('%F %T')} start {c}:{s} pid {proc.pid} attempt {st['attempts']}", flush=True)
            save()
            time.sleep(a.stagger)
        for key, proc in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            del active[key]
            st = state[":".join(key)]
            st.update(status="done" if rc == 0 else "failed", exit=rc, ended=time.strftime("%F %T"))
            print(f"{time.strftime('%F %T')} end {':'.join(key)} exit {rc}", flush=True)
            if rc and st["attempts"] <= a.retries:
                pending.insert(0, key)
            save()
        time.sleep(5)
    return 0 if all(s["status"] == "done" for s in state.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
