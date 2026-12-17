"""AVXDetectionTrainer: Ultralytics DetectionTrainer + remapped COCO init + optional CABW.

Hooks used (upstream engine/trainer.py and models/yolo/detect/train.py at 7328994):
  * ``get_model``: builds ``DetectionModel`` from the AVX YAML. If Ultralytics passes
    ``weights`` (resume from last.pt, same layout) it uses the stock ``model.load``.
    Otherwise it loads COCO ``yolov13n.pt`` through ``models.weight_remap.load_remapped``
    (explicit index map, fails loudly) and writes ``avx_remap_report.json``.
  * ``_setup_train``: after the parent (which creates the EMA copy), attaches
    ``CABWDetectionLoss`` to the **training** model only when ``cabw.beta > 0``. The EMA copy
    keeps the stock criterion, so the logged validation loss stays the baseline loss.
  * ``save_model``: also writes ``weights/cabw_state.pt`` (CABW EMA) next to last.pt;
    restored on resume (REC-005 L-5). Resuming with ``cabw.beta > 0`` and no side-car is
    refused with ``FileNotFoundError`` (Research MSG-018, D5).
  * callbacks: CABW epoch counter; per-epoch CSV logs of AVX ``lam`` values
    (``avx_lambda_log.csv``) and CABW ``m_c``/``w_c`` (``cabw_log.csv``), written on
    ``on_train_epoch_end`` with one row per epoch index (FIX-005, see ``_cb_train_epoch_end``).

Single GPU only: Ultralytics DDP re-launches a generated script that would drop the AVX
options; train.py refuses multi-device runs.

Status: written, not executed (RISK-006).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import torch
from ultralytics.models.yolo.detect import DetectionTrainer
from ultralytics.nn.tasks import DetectionModel
from ultralytics.utils import DEFAULT_CFG, LOGGER, RANK
from ultralytics.utils.torch_utils import de_parallel

import models  # noqa: F401  (registers AVX modules, disables flash-attn)
from models.modules import AVX_GATED_MODULE_TYPES
from models.registry import disable_flash_attn, flash_attn_disabled
from models.weight_remap import load_remapped
from training.config import CABWOptions
from training.losses import CABWDetectionLoss


class AVXDetectionTrainer(DetectionTrainer):
    def __init__(
        self,
        cfg=DEFAULT_CFG,
        overrides: dict | None = None,
        _callbacks=None,
        avx_pretrained: str | Path | None = None,
        avx_pretrained_layout: str | None = None,
        cabw: CABWOptions | None = None,
    ):
        self.avx_pretrained = Path(avx_pretrained) if avx_pretrained else None
        self.avx_pretrained_layout = avx_pretrained_layout
        self.cabw_opts = cabw or CABWOptions()
        super().__init__(cfg, overrides, _callbacks)
        # D5 (Research MSG-018): refuse to resume a CABW run (beta > 0) whose side-car EMA is
        # missing. A freshly initialised EMA would drive the box/DFL weights mid-run. Checked here,
        # before any manifest, dataloader or training step. ``self.resume`` and ``self.wdir`` are
        # set by the parent (check_resume / save_dir from the checkpoint's args).
        if self.resume and self.cabw_opts.enabled:
            side = self.wdir / "cabw_state.pt"
            if not side.exists():
                raise FileNotFoundError(
                    f"AVX: refusing to resume a CABW run (beta={self.cabw_opts.beta}): {side} is missing. "
                    "Restoring last.pt without the CABW EMA would restart the class weights mid-run "
                    "(protocol deviation, Research MSG-018 D5). Restore cabw_state.pt next to last.pt, "
                    "or restart the run from scratch."
                )
        disable_flash_attn()
        self.add_callback("on_train_epoch_start", _cb_epoch_start)
        # FIX-005 (BUG-005): not on_fit_epoch_end, which upstream fires a second time in final_eval
        self.add_callback("on_train_epoch_end", _cb_train_epoch_end)

    # ---- model -------------------------------------------------------------------------
    def get_model(self, cfg=None, weights=None, verbose=True):
        model = DetectionModel(cfg, nc=self.data["nc"], verbose=verbose and RANK == -1)
        if weights:  # resume / same-layout checkpoint passed by Ultralytics
            model.load(weights)
        elif self.avx_pretrained is not None:
            report = load_remapped(model, self.avx_pretrained, source_layout=self.avx_pretrained_layout)
            LOGGER.info(
                f"AVX remap: transferred {report['transferred_tensors']}/{report['source_tensors']} source tensors; "
                f"nc-dependent skipped {len(report['skipped_nc_dependent'])}; "
                f"AVX layers at init {report['avx_layers_left_at_init']}"
            )
            if RANK in {-1, 0}:
                (Path(self.save_dir) / "avx_remap_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        else:
            LOGGER.warning("AVX: no pretrained weights; training from scratch (not the frozen protocol)")
        return model

    # ---- loss --------------------------------------------------------------------------
    def _setup_train(self, world_size):
        super()._setup_train(world_size)
        if not flash_attn_disabled():
            raise RuntimeError("flash-attn path is enabled; the frozen protocol requires it disabled")
        if self.cabw_opts.enabled:
            m = de_parallel(self.model)
            m.criterion = CABWDetectionLoss(
                m,
                beta=self.cabw_opts.beta,
                gamma=self.cabw_opts.ema,
                warmup_epochs=self.cabw_opts.warmup_epochs,
            )
            LOGGER.info(f"AVX: CABW attached (beta={self.cabw_opts.beta}, ema={self.cabw_opts.ema}, "
                        f"warmup={self.cabw_opts.warmup_epochs}); classification loss unchanged")
            side = self.wdir / "cabw_state.pt"
            if self.resume and side.exists():
                m.criterion.cabw.load_state_dict(torch.load(side, map_location="cpu"))
                LOGGER.info(f"AVX: CABW state restored from {side}")
            elif self.resume:  # backstop; __init__ already refuses this case (D5)
                raise FileNotFoundError(f"AVX: resuming a CABW run but {side} is missing (D5: refuse)")

    def cabw_state(self):
        crit = getattr(de_parallel(self.model), "criterion", None) if self.model is not None else None
        return getattr(crit, "cabw", None)

    def save_model(self):
        super().save_model()
        st = self.cabw_state()
        if st is not None:
            torch.save(st.state_dict(), self.wdir / "cabw_state.pt")


# ---- callbacks (receive the trainer) ------------------------------------------------------
def _cb_epoch_start(trainer: AVXDetectionTrainer) -> None:
    st = trainer.cabw_state()
    if st is not None:
        st.epoch = int(trainer.epoch)


def _append_csv(path: Path, row: dict[str, Any]) -> None:
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def _drop_rows_from_epoch(path: Path, epoch: int) -> None:
    """Remove rows with ``epoch >= epoch`` from a per-epoch CSV (header kept); no-op if none."""
    if not path.exists():
        return
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    keep = [r for r in rows if int(r["epoch"]) < epoch]
    if fields is None or len(keep) == len(rows):
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(keep)


def _cb_train_epoch_end(trainer: AVXDetectionTrainer) -> None:
    """Write the per-epoch AVX logs exactly once per epoch index (FIX-005 for BUG-005).

    Hook choice: ``on_train_epoch_end`` fires once per epoch in the upstream ``_do_train`` loop,
    after the epoch's last optimizer step, and is never fired by ``final_eval`` (which re-fires
    ``on_fit_epoch_end`` after validating best.pt and caused the duplicate row). Nothing between
    this hook and ``on_fit_epoch_end`` changes the training model's ``lam`` or the CABW state
    (validation runs on the EMA copy with the stock criterion; save_model only copies), so the
    logged values are the same end-of-epoch training-model values as before.

    Resume: rows for ``trainer.epoch`` and later are dropped before writing. Normally there are
    none (a resume starts at the checkpoint epoch + 1). They exist only if a previous attempt
    logged an epoch but died before its checkpoint was saved; that epoch is re-trained and its
    stale row is replaced, so every epoch keeps exactly one row and no completed epoch loses one.
    """
    if RANK not in {-1, 0}:
        return
    ep = int(trainer.epoch)
    for name in ("avx_lambda_log.csv", "cabw_log.csv"):
        _drop_rows_from_epoch(Path(trainer.save_dir) / name, ep)
    _cb_log_epoch(trainer)


def _cb_log_epoch(trainer: AVXDetectionTrainer) -> None:
    """Append one row (current ``trainer.epoch``) to each applicable per-epoch CSV."""
    if RANK not in {-1, 0}:
        return
    model = de_parallel(trainer.model)
    lam_row: dict[str, Any] = {"epoch": int(trainer.epoch)}
    for i, layer in enumerate(model.model):
        if isinstance(layer, AVX_GATED_MODULE_TYPES):
            lam_row[f"L{i}_{type(layer).__name__}_lam"] = float(layer.lam.detach())
    if len(lam_row) > 1:
        _append_csv(Path(trainer.save_dir) / "avx_lambda_log.csv", lam_row)
    st = trainer.cabw_state()
    if st is not None:
        names = getattr(model, "names", {i: str(i) for i in range(st.nc)})
        w = st.class_weights()
        row: dict[str, Any] = {"epoch": int(trainer.epoch)}
        for c in range(st.nc):
            n = names.get(c, str(c)) if isinstance(names, dict) else str(c)
            row[f"m_{n}"] = float(st.ema[c]) if bool(st.seen[c]) else ""
            row[f"w_{n}"] = float(w[c])
        _append_csv(Path(trainer.save_dir) / "cabw_log.csv", row)
