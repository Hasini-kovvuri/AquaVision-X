"""Compare finished protocol runs with the frozen targets (validation split, last.pt).

    python scripts/compare_runs.py --base v0_baseline:0,1,2 --new v1_lacfm_dc:0 [--target 0.5]

Reads runs/train/<name>_s<seed>/avx_val_last.json (primary, frozen rule) and avx_val_best.json (secondary).
Differences are in mAP percentage points (DEC-015). "met" applies the frozen tally conditions (1) and (2)
(delta >= target, delta > the larger seed std); cost limits are checked separately. Fewer than 3 seeds on
either side is always labelled indicative (DEC-024). Writes nothing.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("map50_95", "map50", "map75", "precision", "recall")


def load(spec: str, tag: str) -> dict[int, dict]:
    name, _, seeds = spec.partition(":")
    out = {}
    for s in seeds.split(","):
        d = json.loads((ROOT / f"runs/train/{name}_s{s}/avx_val_{tag}.json").read_text(encoding="utf-8"))
        if d["split"] != "val":
            raise SystemExit(f"{name} seed {s}: split is {d['split']}, expected val")
        m = {k: 100 * d["metrics"][k] for k in KEYS}
        small = (d.get("coco") or {}).get("coco_AP_small")
        m["coco_AP_small"] = None if small is None else 100 * small
        m["per_class"] = {c["class_name"]: 100 * c["ap50_95"] for c in d["per_class"]}
        m["per_class_ap50"] = {c["class_name"]: 100 * c["ap50"] for c in d["per_class"]}
        out[int(s)] = m
    return out


def summary(vals: list[float]) -> tuple[float, float | None]:
    return st.mean(vals), (st.stdev(vals) if len(vals) > 1 else None)


def compare(base: dict, new: dict, key: str, target: float | None) -> dict:
    b, sb = summary([r[key] for r in base.values()])
    n, sn = summary([r[key] for r in new.values()])
    r = {"base_mean": b, "base_std": sb, "new_mean": n, "new_std": sn, "delta": n - b,
         "paired": {s: new[s][key] - base[s][key] for s in sorted(set(base) & set(new))}}
    if target is not None:
        stds = [x for x in (sb, sn) if x is not None]
        r["met"] = None if not stds else (n - b >= target and n - b > max(stds))
        r["indicative"] = min(len(base), len(new)) < 3
    return r


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base", required=True)
    p.add_argument("--new", required=True)
    p.add_argument("--target", type=float, default=None, help="target for map50_95 in pp")
    a = p.parse_args()
    for tag in ("last", "best"):
        base, new = load(a.base, tag), load(a.new, tag)
        print(f"== {tag}.pt  {a.new} vs {a.base}  (0-100 scale; delta in pp)")
        for k in (*KEYS, "coco_AP_small"):
            if any(r[k] is None for r in (*base.values(), *new.values())):
                print(f"{k:14s} not measured")
                continue
            r = compare(base, new, k, a.target if k == "map50_95" and tag == "last" else None)
            f = lambda x: "n/a" if x is None else f"{x:.2f}"  # noqa: E731
            line = (f"{k:14s} base {f(r['base_mean'])} (std {f(r['base_std'])})  new {f(r['new_mean'])} "
                    f"(std {f(r['new_std'])})  delta {r['delta']:+.2f}  paired "
                    + " ".join(f"s{s}:{d:+.2f}" for s, d in r["paired"].items()))
            if "met" in r:
                line += f"  target {a.target:+.1f}: conditions (1)+(2) {r['met']}" + (" [INDICATIVE]" if r["indicative"] else "")
            print(line)
        if tag == "last":
            for c in next(iter(base.values()))["per_class"]:
                b, n = (st.mean(r["per_class"][c] for r in x.values()) for x in (base, new))
                print(f"   {c:12s} AP50-95 {b:6.2f} -> {n:6.2f}  {n - b:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
