# RUOD dataset (data/)

**Dataset:** RUOD, Real-world Underwater Object Detection, 10 classes. This is the only dataset in this project ([DEC-001](../docs/tracking/decisions.md#dec-001)).
**Citation:** C. Fu, R. Liu, X. Fan, P. Chen, H. Fu, W. Yuan, M. Zhu, Z. Luo, "Rethinking general underwater object detection: Datasets, challenges, and solutions," *Neurocomputing*, vol. 517, pp. 243–256, 2023. DOI: [10.1016/j.neucom.2022.10.039](https://doi.org/10.1016/j.neucom.2022.10.039) (BibTeX key `fu2023ruod` in `docs/research/references.bib`).
**Official source:** https://github.com/dlut-dimt/RUOD

## Licence status: licence unconfirmed
**Licence: unconfirmed.** The official repository contains a standard Apache-2.0 `LICENSE` file (unfilled copyright line). That file covers the repository; neither it nor either README states that it covers the dataset images or annotations, which are hosted outside that repository. The download mirror used here (https://github.com/xiaoDetection/RUOD) states no licence. Any dataset terms in the paper have not been verified. We therefore use RUOD for academic research only, cite the paper above, and **do not redistribute** RUOD images or annotations. Details and source URLs: [`docs/research/dataset_source_record.md`](../docs/research/dataset_source_record.md) (checked 2026-12-18).

## Download source used
- GitHub release of `xiaoDetection/RUOD` (linked from the official README), tag `untagged-4f7c7ab75187d68b6449`: `RUOD.tar.partaa` (2,097,152,000 B) and `RUOD.tar.partab` (1,616,302,080 B). Fetched with `scripts/download_ruod.py` on 2026-12-17.
- No checksums are published. SHA256 values recorded on first download (`configs/data/ruod_checksums.json`):
  - `RUOD.tar.partaa` `a2ca5015e267a7c5faa0e7c2f33cb6ec9e73c479dfadce29a7c493eefd84c6bb`
  - `RUOD.tar.partab` `e71df1af718eb376030221c262a095b1efe8bb74cb4430ada8a441217a325f43`
- Other official mirrors (Google Drive, DLUT Pan, Baidu Pan) are listed in the two READMEs and need a browser.

## Local layout (git-ignored: `data/raw/` and `data/processed/` are in `.gitignore`)
- `data/raw/ruod_download/`: the two parts and the joined `RUOD.tar`
- `data/raw/ruod/RUOD/`: extracted archive (`RUOD_pic/{train,test}`, `RUOD_ANN/instances_{train,test}.json`, `Environment_pic/`, `Environmet_ANN/`; spelling as in the archive)
- `data/processed/ruod/`: YOLO-format images and labels plus `ruod.yaml` (made by `scripts/prepare_ruod.py`)
- `data/processed/ruod_sample/`: smoke-test sample (≤ 200 images, `scripts/make_sample.py`); `data/processed/ruod_quick/`: quick-smoke sample, 24 train + 8 val ([DEC-019](../docs/tracking/decisions.md#dec-019), [TR-004](../docs/test_reports/TR-004.md)). Both are drawn from train/val only.

## Splits (committed in `configs/splits/`)
- Official split: 9,800 train / 4,200 test.
- Project split ([DEC-003](../docs/tracking/decisions.md#dec-003)): 8,330 train / 1,470 val (15% of the official train set, near-duplicate-aware, seed 0) / 4,200 test (unchanged). Files: `ruod_train.txt`, `ruod_val.txt`, `ruod_test.txt`, `split_manifest.json`. Changing them requires a recorded user decision.
- Classes (id order): holothurian, echinus, scallop, starfish, fish, corals, diver, cuttlefish, turtle, jellyfish.

## What this repository does and does not contain
- It contains: scripts to download, verify and convert RUOD; split files (image file names only); checksums and manifests.
- It does not contain: any RUOD image or annotation file. Users must download RUOD themselves from the official links and follow its terms.

## Links
- Depends on: [dataset_source_record.md](../docs/research/dataset_source_record.md), [MSG-064](../docs/comms/inbox/development.md#msg-064), `scripts/download_ruod.py`, `configs/data/ruod_checksums.json`, `configs/splits/split_manifest.json`, [DEC-001](../docs/tracking/decisions.md#dec-001), [DEC-003](../docs/tracking/decisions.md#dec-003)
- Used by: L0 dataset validation (user request 2026-12-18, item 5), [MSG-065](../docs/comms/inbox/research.md#msg-065)
