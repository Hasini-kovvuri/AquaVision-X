"""Read-only check of the DEC-019 quick smoke (tests/l3/run_quick_final.sh, TR-006).

Run via:  bash scripts/wsl.sh python tests/l3/check_quick_final.py [--expect-commit SHA]
Per config: exit 0; manifest git.commit == expected and git.dirty is False; data YAML is ruod_quick;
remap 898 source / 847 loaded / 51 skipped (nc 80 -> 10, DEC-005); 1 epoch; finite losses; no
Traceback / nan / inf in the log; last.pt + best.pt saved; val JSONs on the val split.
GPU runs only: the known harmless dataloader-teardown traceback (BUG-010) is counted, not failed.
Writes runs/smoke_quick_final/quick_summary.json. Smoke metrics are NOT results and are not reported.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import subprocess
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]
Q = R / "runs/smoke_quick_final"

# BUG-010 (TR-010): the pin-memory thread of a finished dataloader loses its worker's socket. Only this
# exact thread + exception matches; a traceback of any other kind, or a chained one, still fails.
TEARDOWN = re.compile(
    r"Exception in thread Thread-\d+ \(_pin_memory_loop\):\n"
    r"Traceback \(most recent call last\):\n"
    r"(?:[ \t]+.*\n)+"
    r"ConnectionResetError: \[Errno 104\] Connection reset by peer(?:\n|$)"
)


def strip_teardown_noise(log: str) -> tuple[str, int]:
    return TEARDOWN.subn("", log)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--expect-commit", default=None)
    a = ap.parse_args()
    expect = a.expect_commit or subprocess.run(["git", "rev-parse", "HEAD"], cwd=R, capture_output=True,
                                               text=True).stdout.strip()
    codes = {}
    for ln in (Q / "logs/exit_codes.tsv").read_text().splitlines():
        c, rc, secs, _t = ln.split("\t")
        codes[c] = (int(rc), int(secs))
    rows, ok_all = [], True
    for c, (rc, secs) in codes.items():
        cfg = yaml.safe_load((R / f"configs/train/{c}.yaml").read_text())
        d = Q / f"{cfg['name']}_s0"
        log = (Q / f"logs/{c}.log").read_text(errors="replace")
        log, n_teardown = strip_teardown_noise(log)
        rep = json.loads((d / "avx_remap_report.json").read_text()) if (d / "avx_remap_report.json").exists() else {}
        man = json.loads((d / "avx_manifest.json").read_text()) if (d / "avx_manifest.json").exists() else {}
        res = list(csv.DictReader(open(d / "results.csv"))) if (d / "results.csv").exists() else []
        losses = [float(v) for r in res for k, v in r.items() if "loss" in k]
        git = man.get("git") or {}
        vl = [json.loads((d / f"avx_val_{t}.json").read_text()) if (d / f"avx_val_{t}.json").exists() else None
              for t in ("last", "best")]
        chk = {
            "exit_0": rc == 0,
            "manifest_clean_at_commit": git.get("dirty") is False and git.get("commit") == expect,
            "data_is_ruod_quick": "ruod_quick" in json.dumps(man),
            "remap_898_847_51_nc80to10": (rep.get("source_tensors"), rep.get("loaded_tensors"), rep.get("skipped_tensors"),
                                          rep.get("source_nc"), rep.get("target_nc")) == (898, 847, 51, 80, 10),
            "one_epoch": len(res) == 1,
            "losses_finite": bool(losses) and all(math.isfinite(x) for x in losses),
            "no_traceback": "Traceback" not in log,
            "no_nan_inf_in_log": not re.search(r"\b(nan|inf)\b", log, re.I),
            "last_best_pt": (d / "weights/last.pt").exists() and (d / "weights/best.pt").exists(),
            "val_json_on_val_split": all(v is not None and v.get("split") == "val" for v in vl),
        }
        info = {"config": c, "run_dir": str(d.relative_to(R)), "exit": rc, "secs": secs,
                "git_commit": git.get("commit"), "git_dirty": git.get("dirty"),
                "remap": {k: rep.get(k) for k in ("source_tensors", "loaded_tensors", "skipped_tensors")},
                "bug010_teardown_tracebacks": n_teardown, "checks": chk, "pass": all(chk.values())}
        ok_all &= info["pass"]
        rows.append(info)
        bad = [k for k, v in chk.items() if not v]
        print(f"{c:28s} exit {rc} {secs:4d}s dirty {git.get('dirty')} commit {str(git.get('commit'))[:7]} "
              f"remap {rep.get('loaded_tensors')}/{rep.get('source_tensors')} skip {rep.get('skipped_tensors')} "
              f"{'PASS' if info['pass'] else 'FAIL ' + ','.join(bad)}")
    (Q / "quick_summary.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"configs checked: {len(rows)}; " + ("ALL PASS" if ok_all else "NOT ALL PASS"))
    return 0 if ok_all and len(rows) == 11 else 1


if __name__ == "__main__":
    raise SystemExit(main())
