"""Evaluate a checkpoint (.pt) or ONNX model on RUOD val (default) or test (ONCE per version).

    # validation (any number of times; all loops use val only)
    python scripts/evaluate.py --weights runs/train/v1_lacfm_dc_s0/weights/last.pt --version V1 --seed 0
    # test split: ONLY when Tracking requests the version close (CLAUDE.md §5, rule 5)
    python scripts/evaluate.py --weights runs/train/v1_lacfm_dc_s0/weights/last.pt --version V1 --seed 0 \
        --split test --confirm-test-close

Test-once rule: test evaluations are recorded in ``runs/test_eval_ledger.json`` keyed by
(version, seed). A second test evaluation of the same key is refused. There is no override
flag: a re-run needs a user DEC, and the ledger entry must then be moved by hand (recorded).
Output: ``--out`` JSON (default runs/eval/<version>_s<seed>_<split>.json) in the
handover/results_template schema. Settings are fixed in training/metrics_io.py.

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from _bootstrap import REPO_ROOT

LEDGER = REPO_ROOT / "runs" / "test_eval_ledger.json"
DEFAULT_DATA = REPO_ROOT / "data" / "processed" / "ruod" / "ruod.yaml"


def main() -> int:
    p = argparse.ArgumentParser(description="Evaluate on RUOD val (default) or test (once per version)")
    p.add_argument("--weights", required=True)
    p.add_argument("--version", required=True, help="e.g. V0, V1, V1-u")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--checkpoint-tag", default="last", choices=["last", "best", "other"])
    p.add_argument("--data", default=str(DEFAULT_DATA))
    p.add_argument("--split", default="val", choices=["val", "test"])
    p.add_argument("--confirm-test-close", action="store_true", help="required for --split test")
    p.add_argument("--device", default="0")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--out", default=None)
    a = p.parse_args()

    if Path(a.data).resolve().parent.name == "ruod_sample":
        raise SystemExit("The smoke sample is not an evaluation dataset.")
    key = f"{a.version}|seed{a.seed}"
    ledger = {}
    if a.split == "test":
        if not a.confirm_test_close:
            raise SystemExit("Test split is used ONCE per version, at close. Pass --confirm-test-close only "
                             "when Tracking has requested the version-close evaluation.")
        if LEDGER.exists():
            ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
        if key in ledger:
            raise SystemExit(f"Test evaluation for {key} already recorded on {ledger[key]['utc']}. "
                             "A re-run needs a user DEC (see docstring).")

    import models  # noqa: F401
    from training.metrics_io import evaluate_weights

    data = Path(a.data).resolve()
    gt = data.parent / "annotations" / f"instances_{a.split}.json"
    name = f"{a.version}_s{a.seed}_{a.split}_{a.checkpoint_tag}"
    res = evaluate_weights(a.weights, data, split=a.split, device=a.device, batch=a.batch,
                           project=REPO_ROOT / "runs" / "eval", name=name, coco_gt=gt if gt.exists() else None)
    res.update({"version": a.version, "seed": a.seed, "checkpoint": a.checkpoint_tag})
    out = Path(a.out) if a.out else REPO_ROOT / "runs" / "eval" / f"{name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")

    if a.split == "test":
        ledger[key] = {"utc": datetime.now(timezone.utc).isoformat(), "weights": str(a.weights),
                       "weights_sha256": res["weights_sha256"], "result_file": str(out)}
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    print(json.dumps(res["metrics"], indent=2))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
