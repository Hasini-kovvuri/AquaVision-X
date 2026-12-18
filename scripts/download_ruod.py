"""Download RUOD from the GitHub release mirror, verify, reassemble and extract.

Source: https://github.com/xiaoDetection/RUOD (linked from the official
https://github.com/dlut-dimt/RUOD README). Direct, non-interactive release assets:
  RUOD.tar.partaa  2,097,152,000 B
  RUOD.tar.partab  1,616,302,080 B   (total 3,713,454,080 B, about 3.46 GiB)
No checksums are published (GitHub API digest: null). On the FIRST verified download the
SHA256 of each part is written to configs/data/ruod_checksums.json (commit that file);
later downloads are verified against it.

    python scripts/download_ruod.py                      # download (resumable) + verify + extract
    python scripts/download_ruod.py --skip-download      # parts already present: verify + extract
    python scripts/download_ruod.py --no-extract

Default locations: parts in data/raw/ruod_download/, extraction into data/raw/ruod/.
Existing complete parts are never re-downloaded or deleted.
Status: executed 2026-12-17 (both part sizes matched; SHA256 recorded on that first
download in configs/data/ruod_checksums.json; see data/README.md).
"""

from __future__ import annotations

import _bootstrap  # noqa: F401

import argparse
import hashlib
import json
import tarfile
import urllib.request
from pathlib import Path

from _bootstrap import REPO_ROOT

BASE = "https://github.com/xiaoDetection/RUOD/releases/download/untagged-4f7c7ab75187d68b6449/"
PARTS = {"RUOD.tar.partaa": 2_097_152_000, "RUOD.tar.partab": 1_616_302_080}
CHECKSUMS = REPO_ROOT / "configs" / "data" / "ruod_checksums.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: Path, size: int) -> None:
    """Resumable download with an HTTP Range request; stops if the final size is wrong."""
    have = dest.stat().st_size if dest.exists() else 0
    if have == size:
        print(f"{dest.name}: complete ({size} B), not downloading")
        return
    if have > size:
        raise SystemExit(f"{dest} is larger than expected ({have} > {size}); inspect it by hand (not deleted).")
    req = urllib.request.Request(url, headers={"Range": f"bytes={have}-", "User-Agent": "python-urllib"})
    with urllib.request.urlopen(req, timeout=60) as r:
        if have and r.status != 206:
            raise SystemExit(f"server ignored the Range request (status {r.status}); refusing to overwrite {dest}")
        with open(dest, "ab") as f:
            done = have
            while True:
                block = r.read(1 << 22)
                if not block:
                    break
                f.write(block)
                done += len(block)
                print(f"\r{dest.name}: {done / 1e9:.2f}/{size / 1e9:.2f} GB", end="", flush=True)
    print()
    if dest.stat().st_size != size:
        raise SystemExit(f"{dest.name}: size {dest.stat().st_size} != expected {size}; re-run to resume")


def safe_extract(tar_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    root = out_dir.resolve()
    with tarfile.open(tar_path) as tf:
        for m in tf.getmembers():
            target = (out_dir / m.name).resolve()
            if (target != root and root not in target.parents) or m.issym() or m.islnk() or m.isdev():
                raise SystemExit(f"unsafe tar member {m.name!r}; extraction aborted")
        try:
            tf.extractall(out_dir, filter="data")  # Python >= 3.11.4
        except TypeError:
            tf.extractall(out_dir)


def main() -> int:
    p = argparse.ArgumentParser(description="Download/verify/extract RUOD (GitHub release parts)")
    p.add_argument("--dir", default=str(REPO_ROOT / "data" / "raw" / "ruod_download"))
    p.add_argument("--extract-to", default=str(REPO_ROOT / "data" / "raw" / "ruod"))
    p.add_argument("--skip-download", action="store_true")
    p.add_argument("--no-extract", action="store_true")
    a = p.parse_args()

    d = Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    known = json.loads(CHECKSUMS.read_text(encoding="utf-8")) if CHECKSUMS.exists() else {}
    for name, size in PARTS.items():
        if not a.skip_download:
            download(BASE + name, d / name, size)
        if not (d / name).exists() or (d / name).stat().st_size != size:
            raise SystemExit(f"{name}: missing or wrong size (expected {size} B)")

    recorded = dict(known.get("sha256") or {})
    new = False
    for name in PARTS:
        h = sha256(d / name)
        print(f"{name}  sha256 {h}")
        if recorded.get(name):
            if recorded[name] != h:
                raise SystemExit(f"{name}: SHA256 {h} differs from recorded {recorded[name]}")
        else:
            recorded[name] = h
            new = True
    if new:
        known.update({"sha256": recorded, "sizes": PARTS, "source": BASE,
                      "note": "recorded on first verified download (no published checksums)"})
        CHECKSUMS.write_text(json.dumps(known, indent=2), encoding="utf-8")
        print(f"recorded checksums in {CHECKSUMS} (commit this file)")

    if a.no_extract:
        return 0
    tar_path = d / "RUOD.tar"
    total = sum(PARTS.values())
    if not tar_path.exists() or tar_path.stat().st_size != total:
        with open(tar_path, "wb") as out:
            for name in sorted(PARTS):
                with open(d / name, "rb") as f:
                    while block := f.read(1 << 24):
                        out.write(block)
    safe_extract(tar_path, Path(a.extract_to))
    print(f"extracted to {a.extract_to}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
