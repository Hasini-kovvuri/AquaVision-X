"""Per-config L3 smoke artefact check (Testing agent, TR-003). Read-only on runs/.

Run inside WSL from the repo root after tests/l3/run_l3.sh:   python tests/l3/check_l3.py [--expect-commit SHA]
(default expected commit: the current HEAD; every manifest must record it with git.dirty == false, BUG-007)
Reads runs/tests/l3/exit_codes.tsv (real exit codes) and each runs/smoke/<name>_s0/ run dir; writes
runs/tests/l3/l3_summary.json and prints one line per config. Exit 0 only if every config passes every check.
Expected values: DEC-005 remap (898 source / 847 loaded / 51 skipped, nc 80 -> 10); CABW files only for
beta > 0; avx_lambda_log.csv only for models with gated AVX layers, exactly one row per trained epoch.
Smoke metrics are NOT results and are not checked or reported.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]


def epochs_of(p: Path) -> list[int] | None:
    if not p.exists():
        return None
    with open(p, newline="", encoding="utf-8") as f:
        return [int(r["epoch"]) for r in csv.DictReader(f)]


def main() -> int:
    import argparse
    import subprocess

    ap = argparse.ArgumentParser()
    ap.add_argument("--expect-commit", default=None, help="gate commit (default: current HEAD)")
    a = ap.parse_args()
    expect = a.expect_commit or subprocess.run(["git", "rev-parse", "HEAD"], cwd=R, capture_output=True,
                                               text=True).stdout.strip()
    sys.path.insert(0, str(R))
    codes = {}
    for ln in (R / "runs/tests/l3/exit_codes.tsv").read_text().splitlines():
        c, rc, secs, _t = ln.split("\t")
        codes[c] = (int(rc), int(secs))  # last entry per config wins
    rows, all_ok = [], True
    for c, (rc, secs) in codes.items():
        cfg = yaml.safe_load((R / f"configs/train/{c}.yaml").read_text())
        d = R / "runs/smoke" / f"{cfg['name']}_s0"
        log = (R / f"runs/tests/l3/{c}.log").read_text(errors="replace")
        rep = json.loads((d / "avx_remap_report.json").read_text()) if (d / "avx_remap_report.json").exists() else {}
        res = list(csv.DictReader(open(d / "results.csv"))) if (d / "results.csv").exists() else []
        losses = [float(v) for r in res for k, v in r.items() if "loss" in k]
        man = json.loads((d / "avx_manifest.json").read_text()) if (d / "avx_manifest.json").exists() else {}
        beta = float((cfg.get("cabw") or {}).get("beta", 0.0))
        has_avx = bool(rep.get("avx_layers_left_at_init"))
        vl = {t: json.loads((d / f"avx_val_{t}.json").read_text()) if (d / f"avx_val_{t}.json").exists() else None
              for t in ("last", "best")}
        lam_ep, cabw_ep = epochs_of(d / "avx_lambda_log.csv"), epochs_of(d / "cabw_log.csv")
        want_ep = list(range(len(res)))
        mi = (vl["last"] or {}).get("model_info", {})
        info = {
            "config": c, "exit": rc, "secs": secs, "run_dir": str(d.relative_to(R)),
            "git_commit": (man.get("git") or {}).get("commit"), "git_dirty": (man.get("git") or {}).get("dirty"),
            "git_dirty_eol_only_submodules": (man.get("git") or {}).get("dirty_eol_only_submodules"),
            "remap": {k: rep.get(k) for k in ("source_tensors", "loaded_tensors", "skipped_tensors", "source_nc", "target_nc")},
            "avx_layers_left_at_init": len(rep.get("avx_layers_left_at_init") or {}),
            "params": mi.get("params"), "gflops_640": mi.get("gflops_640"),
            "lambda_log_epochs": lam_ep, "cabw_log_epochs": cabw_ep, "cabw_beta": beta,
        }
        chk = {
            "exit_0": rc == 0,
            "remap_898_847_51_nc80to10": (rep.get("source_tensors"), rep.get("loaded_tensors"), rep.get("skipped_tensors"),
                                          rep.get("source_nc"), rep.get("target_nc")) == (898, 847, 51, 80, 10),
            "manifest_clean_at_gate_commit": (man.get("git") or {}).get("dirty") is False
                                             and (man.get("git") or {}).get("commit") == expect,
            "one_epoch_trained": len(res) == 1,
            "losses_finite": bool(losses) and all(math.isfinite(x) for x in losses),
            "no_nan_inf_in_log": not re.search(r"\b(nan|inf)\b", log, re.I),
            "no_traceback": "Traceback" not in log,
            "last_best_pt": (d / "weights/last.pt").exists() and (d / "weights/best.pt").exists(),
            "avx_val_json_on_val_split": all(v is not None and v.get("split") == "val" for v in vl.values()),
            "predictions_json_no_suffix_dirs": all((d / f"avx_val_{t}/predictions.json").exists() for t in ("last", "best"))
                                               and not any(re.match(r"avx_val_(last|best)\d+$", p.name) for p in d.iterdir()),
            "params_gflops_present": isinstance(mi.get("params"), int) and (mi.get("gflops_640") or 0) > 0,
            "lambda_log_one_row_per_epoch": (lam_ep == want_ep) if has_avx else lam_ep is None,
            "cabw_files": ((d / "weights/cabw_state.pt").exists() and cabw_ep == want_ep) if beta > 0
                          else (not (d / "weights/cabw_state.pt").exists() and cabw_ep is None),
        }
        info["checks"] = chk
        info["pass"] = all(chk.values())
        all_ok &= info["pass"]
        rows.append(info)
        failed = [k for k, v in chk.items() if not v]
        print(f"{c:28s} exit {rc} {secs:4d}s  dirty {info['git_dirty']}  remap {rep.get('loaded_tensors')}/{rep.get('source_tensors')} "
              f"skip {rep.get('skipped_tensors')}  params {mi.get('params')} GFLOPs {mi.get('gflops_640')}  "
              f"lam {lam_ep} cabw {cabw_ep}  {'PASS' if info['pass'] else 'FAIL ' + ','.join(failed)}")
    (R / "runs/tests/l3/l3_summary.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("ALL PASS" if all_ok else "NOT ALL PASS")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
