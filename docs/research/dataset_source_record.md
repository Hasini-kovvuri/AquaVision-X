# RUOD Dataset Source and Licence Record

**Last updated:** 2026-12-18 · **Version:** 0.1 · **Change summary:** First version. Written for the user's L0 item 5 ("a licence/source record for RUOD in data/README.md"). It establishes the facts that Development's `data/README.md` text is based on ([MSG-064](../comms/inbox/development.md#msg-064)). No data was downloaded for this record. All web checks were made on 2026-12-18.

> Evidence tags follow research.md §3. The **licence status is "licence unconfirmed"** (see §2). This record gives no legal opinion.

<a id="summary"></a>
## 1. Summary

| Item | Finding | Tag / source |
|---|---|---|
| Dataset | RUOD (Real-world Underwater Object Detection), 10 classes | [STATED] `configs/splits/split_manifest.json` (`class_names`) |
| Citation | Fu, Liu, Fan, Chen, Fu, Yuan, Zhu, Luo. "Rethinking general underwater object detection: Datasets, challenges, and solutions." *Neurocomputing* 517:243–256, 2023. DOI 10.1016/j.neucom.2022.10.039 | [STATED] Crossref record `api.crossref.org/works/10.1016/j.neucom.2022.10.039` (re-checked 2026-12-18); `references.bib` key `fu2023ruod` |
| Official repository | https://github.com/dlut-dimt/RUOD | [STATED] linked from both repo READMEs; used in `research_methodology.md` §1 |
| Download source used | GitHub release mirror `xiaoDetection/RUOD`, release "RUOD" (tag `untagged-4f7c7ab75187d68b6449`), assets `RUOD.tar.partaa` + `RUOD.tar.partab` | [STATED] `scripts/download_ruod.py` (`BASE`, `PARTS`); `configs/data/ruod_checksums.json` (`source`) |
| Checksums | No checksums are published (GitHub API `digest: null`). Project-recorded SHA256 values are in §3.2 | [STATED] GitHub releases API (2026-12-18); `configs/data/ruod_checksums.json` |
| Licence | **Licence unconfirmed for the dataset.** The official repo contains a standard Apache-2.0 `LICENSE` file, but nothing states that it covers the images or annotations, which are hosted outside that repo. The mirror that was used has no licence | §2 |
| Redistribution by this project | None. `data/raw/` and `data/processed/` are git-ignored | [STATED] `.gitignore` lines 2–3 |

<a id="licence"></a>
## 2. Licence findings (exact sources)

### 2.1 Official repository: `dlut-dimt/RUOD`
- **GitHub licence API:** `https://api.github.com/repos/dlut-dimt/RUOD/license` returns `key: apache-2.0`, `name: Apache License 2.0`, `spdx_id: Apache-2.0`. [STATED]
- **Repository contents** (`https://api.github.com/repos/dlut-dimt/RUOD/contents/`): three files only: `LICENSE` (11,357 B), `README.md` (395 B) and `RUOD.txt` (74 B). [STATED] **No dataset files are in this repository.**
- **LICENSE text** (`https://raw.githubusercontent.com/dlut-dimt/RUOD/main/LICENSE`): it begins "Apache License / Version 2.0, January 2004 / http://www.apache.org/licenses/". Its appendix copyright line is the unfilled template "Copyright [yyyy] [name of copyright owner]". The file does not mention the dataset, images or annotations. [STATED] It was read through a fetch tool, so a word-for-word comparison with the canonical Apache-2.0 text was **not** made. [UNVERIFIED: unmodified text]
- **Commit history** (`https://api.github.com/repos/dlut-dimt/RUOD/commits`): `LICENSE` was created on 2021-12-13 ("Create LICENSE", commit `915a3214`). That was the repo's first commit and came before the download files and links (2022-11-08 and 2023-07-04). The latest commit is `0040a49e` (2023-07-04, "Update README.md"). [STATED]
- **README** (`https://raw.githubusercontent.com/dlut-dimt/RUOD/main/README.md`): it gives a primary download link to a DLUT file-share page, an alternative link to the GitHub repo `xiaoDetection/RUOD`, and a BibTeX entry (`RUOD23`, *Neurocomputing*). It contains **no licence, terms-of-use or academic/non-commercial-use statement**. [STATED] (It was read through a fetch tool, so the exact text is not reproduced here.)
- **`RUOD.txt`** contains a Baidu Pan download link and its access code, and nothing else. [STATED]

### 2.2 Mirror used for the download: `xiaoDetection/RUOD`
- `https://api.github.com/repos/xiaoDetection/RUOD` returns `license: null`, `fork: false`, description "RUOD dataset". The repo contains only `README.md` (911 B). [STATED]
- README (`https://raw.githubusercontent.com/xiaoDetection/RUOD/main/README.md`): it links the paper (ScienceDirect) and a Zhihu introduction. It gives three download routes: Google Drive (about 3.4 GB), the GitHub release (download both parts, concatenate them into `RUOD.tar`, extract) and the DLUT Pan mirror. It also gives the same `RUOD23` citation. It contains **no licence or terms-of-use statement**. [STATED]
- Release API (`https://api.github.com/repos/xiaoDetection/RUOD/releases`): release id 124197367, name "RUOD", tag `untagged-4f7c7ab75187d68b6449`, created 2024-08-12. Assets: `RUOD.tar.partaa` is 2,097,152,000 B and `RUOD.tar.partab` is 1,616,302,080 B, and both have `digest: null`. [STATED] The sizes match `PARTS` in `scripts/download_ruod.py`.

### 2.3 Paper
- The Crossref `license` array for DOI 10.1016/j.neucom.2022.10.039 lists only Elsevier TDM terms (`elsevier.com/tdm/userlicense/1.0/`, `elsevier.com/legal/tdmrep-license`) and STM article-sharing policies (`doi.org/10.15223/policy-0xx`). It lists **no** CC licence. [STATED] These entries cover the article. They do not cover the dataset. [INTERPRETATION]
- Any dataset terms of use in the paper (for example a data-availability statement) are **not verified**. The full text was not read: ScienceDirect returned HTTP 403, and the bib entry already records "full text NOT read". [UNVERIFIED]

### 2.4 Assessment
- [INTERPRETATION] The Apache-2.0 file is a repository licence. It was added as the repo's first commit with an unfilled copyright line, nearly a year before any dataset link appeared. No statement anywhere extends it to the images or annotations, which are distributed from Baidu Pan, DLUT Pan, Google Drive and the `xiaoDetection` release. It may be the authors' intended licence for the dataset, but no source says so. The status is therefore **"licence unconfirmed"**: an Apache-2.0 file exists in the official repo, but no explicit dataset licence or terms of use were found.
- [INTERPRETATION] Implications for this project:
  1. Use RUOD for academic research only, and cite `fu2023ruod` in every paper or report that uses it.
  2. Do not redistribute RUOD images or annotations from this repository. Today nothing is redistributed, because `data/raw/` and `data/processed/` are git-ignored. Note that `configs/splits/*.txt` contain only image file names, and `prepare_manifest.json` / `split_manifest.json` contain only counts, hashes and names. These are project metadata, not dataset content.
  3. **Kaggle** (paused, DEC-011): uploading RUOD as a Kaggle dataset would be redistribution. It should be reconsidered against this record before it resumes. [INTERPRETATION]
  4. The same applies to the external GPU trainer: the trainer should download RUOD from the official links rather than receive a copy from us. [INTERPRETATION]
  5. To settle the question, the official repo owners (dlut-dimt) could be asked whether Apache-2.0 applies to the dataset. That is the user's decision and was not done.

<a id="download"></a>
## 3. Download actually used by this project

### 3.1 Script and provenance
- `scripts/download_ruod.py` (docstring, `BASE`, `PARTS`): it downloads the two parts from `https://github.com/xiaoDetection/RUOD/releases/download/untagged-4f7c7ab75187d68b6449/`, verifies sizes and SHA256, joins the parts into `data/raw/ruod_download/RUOD.tar` and extracts that into `data/raw/ruod/`. [STATED] The docstring line "Status: written, not executed (RISK-006)" is out of date. The download was completed on 2026-12-17 under APR-002 ([tech_inventory.md](../tracking/tech_inventory.md) Data table). [STATED] That docstring is Development's file, so a correction is listed in [MSG-064](../comms/inbox/development.md#msg-064) as optional.
- Files present locally (names listed only, not opened): `data/raw/ruod_download/RUOD.tar.partaa`, `RUOD.tar.partab`, `RUOD.tar`. Extracted tree: `data/raw/ruod/RUOD/RUOD_ANN/instances_{train,test}.json`, `data/raw/ruod/RUOD/Environmet_ANN/instances_{blur,color,light}.json` (spelling as in the archive), and `data/raw/ruod/RUOD/RUOD_pic/{train,test}` (path from `prepare_manifest.json`). [STATED]

### 3.2 Checksums (recorded by the project; nothing published to compare against)
From `configs/data/ruod_checksums.json`, recorded on the first verified download and checked by Tracking against the files ([tech_inventory.md](../tracking/tech_inventory.md)): [STATED]

| File | Size (B) | SHA256 |
|---|---|---|
| `RUOD.tar.partaa` | 2,097,152,000 | `a2ca5015e267a7c5faa0e7c2f33cb6ec9e73c479dfadce29a7c493eefd84c6bb` |
| `RUOD.tar.partab` | 1,616,302,080 | `e71df1af718eb376030221c262a095b1efe8bb74cb4430ada8a441217a325f43` |

Annotation JSON SHA256 (from `configs/splits/split_manifest.json` `source_json_sha256`): `instances_train.json` `ec124c587382c4e4c89d28490ec3a145497b27ac2ad2ffa0afbf263bdc406310`, `instances_test.json` `b5dee6270231629b2c32fb21996fb325923257ba8caade8134b9d31a042b22fe`. [STATED]

<a id="splits"></a>
## 4. Splits and classes (already recorded)

| Item | Value | Where recorded |
|---|---|---|
| Official split | 9,800 train / 4,200 test | [STATED] `tech_inventory.md` Data table (confirmed from `instances_{train,test}.json`, 2026-12-17). The paper's own statement was not verified (full text not read) |
| Project split ([DEC-003](../tracking/decisions.md#dec-003)) | 8,330 train / 1,470 val / 4,200 test. Val is 15% of the official train set, made with dHash near-duplicate-aware groups (threshold 5 bits), split seed 0. Test is unchanged | [STATED] `configs/splits/split_manifest.json` (`counts`); [experiments.md](../tracking/experiments.md#data-ruod-split) |
| Split files | `configs/splits/ruod_train.txt`, `ruod_val.txt`, `ruod_test.txt`, `split_manifest.json` (SHA256 prefixes in experiments.md) | [STATED] |
| Classes (id order) | 0 holothurian, 1 echinus, 2 scallop, 3 starfish, 4 fish, 5 corals, 6 diver, 7 cuttlefish, 8 turtle, 9 jellyfish | [STATED] `split_manifest.json`; `data/processed/ruod/ruod.yaml` |
| Converted boxes | train 43,939 / val 7,996 / test 22,969; 0 skipped, 0 clipped | [STATED] `data/processed/ruod/prepare_manifest.json` (`conversion`) |
| Known data issues | 887/4,200 test images have a train/val near-duplicate, and 349 are byte-identical ([RISK-012](../tracking/risks.md#risk-012), [TR-005](../test_reports/TR-005.md)); clean test subset of 3,313 images ([DEC-016](../tracking/decisions.md#dec-016)); one EXIF-orientation fix, `008431.jpg` ([DEC-006](../tracking/decisions.md#dec-006)) | [STATED] |

<a id="open"></a>
## 5. Open / unverified items
- [UNVERIFIED] The dataset licence or terms of use: none was found that explicitly covers the data (§2.4).
- [UNVERIFIED] Any data-availability or terms statement in the paper (full text not read; ScienceDirect HTTP 403).
- [UNVERIFIED] Whether the `LICENSE` text matches the canonical Apache-2.0 text word for word.
- [UNVERIFIED] The provenance or copyright of the individual images (not reported in any source read).
- Whether any file under `data/` is tracked in git was **not** checked with `git ls-files` (Research has no shell). Only `.gitignore` was read. The orchestrator should run `git ls-files data/` before committing `data/README.md`.

## Links
- **Depends on:** `scripts/download_ruod.py`; `configs/data/ruod_checksums.json`; `configs/splits/split_manifest.json`; `data/processed/ruod/prepare_manifest.json`; `.gitignore`; [tech_inventory.md](../tracking/tech_inventory.md); [experiments.md](../tracking/experiments.md#data-ruod-split); [references.bib](references.bib) (`fu2023ruod`); [DEC-001](../tracking/decisions.md#dec-001), [DEC-003](../tracking/decisions.md#dec-003), [DEC-006](../tracking/decisions.md#dec-006), [DEC-011](../tracking/decisions.md#dec-011), [DEC-016](../tracking/decisions.md#dec-016); [RISK-012](../tracking/risks.md#risk-012); [TR-005](../test_reports/TR-005.md)
- **Used by:** [MSG-064](../comms/inbox/development.md#msg-064) (proposed `data/README.md` text); `data/README.md` (Development); [research_methodology.md](research_methodology.md#protocol) §1 Dataset row; the L0 item 5 sign-off (Testing/Tracking)
