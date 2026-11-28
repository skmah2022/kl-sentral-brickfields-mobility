"""
Stage 1 - Evidence record (protocol Section 6.1).

Scans data/raw/<source_id>/ for files a team member has downloaded by hand
(see docs/download_checklist.md) and writes data/processed/source_manifest.csv
with retrieval timestamp, file size and SHA256 checksum for each one.

This does NOT download anything itself: the government and OSM portals are
not reachable from an unattended script in most course environments, and
several of them require clicking through a landing page. Each student
downloads their assigned source(s) in their own browser, drops the file in
data/raw/<source_id>/, and reruns this script so the manifest stays accurate
and reproducible.

Usage:
    python scripts/01_build_manifest.py
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

from utils import sha256_of_file

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_PATH = ROOT / "data" / "processed" / "source_manifest.csv"

FIELDS = [
    "source_id", "filename", "retrieved_at", "size_bytes", "sha256",
    "relative_path",
]


def scan_raw_dir() -> list[dict]:
    rows = []
    if not RAW_DIR.exists():
        return rows
    for source_dir in sorted(p for p in RAW_DIR.iterdir() if p.is_dir()):
        source_id = source_dir.name
        for f in sorted(source_dir.rglob("*")):
            if f.is_file() and f.name != ".gitkeep":
                rows.append({
                    "source_id": source_id,
                    "filename": f.name,
                    "retrieved_at": dt.datetime.fromtimestamp(
                        f.stat().st_mtime, tz=dt.timezone.utc
                    ).isoformat(),
                    "size_bytes": f.stat().st_size,
                    "sha256": sha256_of_file(f),
                    "relative_path": str(f.relative_to(ROOT)),
                })
    return rows


def main() -> None:
    rows = scan_raw_dir()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    if not rows:
        print(
            "No files found under data/raw/<source_id>/. Follow "
            "docs/download_checklist.md, save each download into its "
            "source_id folder (e.g. data/raw/D1/rapidrail_2026_daily.parquet), "
            "then rerun this script."
        )
    else:
        print(f"Wrote manifest for {len(rows)} file(s) to {OUT_PATH}")
        for r in rows:
            print(f"  {r['source_id']:4s} {r['filename']:45s} {r['sha256'][:12]}...")


if __name__ == "__main__":
    main()
