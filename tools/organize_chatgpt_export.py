#!/usr/bin/env python3
"""Safely organize one or more ChatGPT Library ZIP parts into this repository.

Preserves file bytes, records SHA-256 hashes, rejects unsafe ZIP paths and symlinks,
and never overwrites an existing destination.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

MAX_REGULAR_GIT_FILE = 100 * 1024 * 1024
ROOT_METADATA = {"EXPORT_INDEX_AR.md", "MANIFEST_SHA256.txt"}


def safe_parts(member_name: str) -> list[str]:
    normalized = member_name.replace("\\", "/")
    candidate = PurePosixPath(normalized)
    if candidate.is_absolute() or re.match(r"^[A-Za-z]:", normalized):
        raise ValueError(f"Absolute ZIP path is not allowed: {member_name!r}")
    if any(part in {"", ".", ".."} for part in candidate.parts):
        raise ValueError(f"Unsafe ZIP path: {member_name!r}")
    parts = list(candidate.parts)
    if parts and parts[0] == "Library_Root":
        parts = parts[1:]
    if not parts:
        raise ValueError(f"Empty ZIP path after normalization: {member_name!r}")
    return parts


def classify_root_file(filename: str) -> str:
    name = filename.lower()

    if "miniaudio" in name or name.startswith(("ma_", "ma-")):
        return "02-miniaudio"

    if (
        "corp_engine" in name
        or name.startswith(tuple(f"wp{i}_" for i in range(1, 9)))
        or "memory_phase" in name
        or "memory_layer" in name
        or "memory_manager" in name
        or "abi_" in name
        or "abi-" in name
    ):
        return "01-Corp_Engine"

    if (
        re.search(r"(^|[_-])area\d*", name)
        or "basmachee" in name
        or "terrain" in name
        or "bridge" in name
        or "blender" in name
        or name.endswith((".map", ".rsc"))
        or "grp_" in name
        or "prj_" in name
    ):
        return "03-Carnivores/Map-Research"

    if (
        "legacy-project" in name
        or "legacy-archive" in name
        or name.startswith(("pic-001", "platform-001"))
        or "audio_engine" in name
        or "audio-engine" in name
    ):
        return "03-Carnivores/Remake"

    if (
        "iceage" in name
        or "ice_age" in name
        or "ai19" in name
        or "carnivores" in name
        or "bigfoot" in name
        or "poacher" in name
        or "hunter" in name
        or "huntsoft" in name
        or name.endswith(".car")
    ):
        return "03-Carnivores/General-Research"

    return "90-Needs-Classification"


def destination_for(parts: list[str]) -> Path:
    if len(parts) == 1 and parts[0] in ROOT_METADATA:
        if parts[0] == "EXPORT_INDEX_AR.md":
            return Path("00-Metadata/EXPORT_INDEX_AR.md")
        return Path("00-Metadata/ORIGINAL_MANIFEST_SHA256.txt")

    if parts[0] == "Carnivores_Remake" and len(parts) > 1:
        return Path("03-Carnivores/Remake").joinpath(*parts[1:])

    if parts[0] == "Carnivores Ice Age Research" and len(parts) > 1:
        return Path("03-Carnivores/Ice-Age-Research").joinpath(*parts[1:])

    if len(parts) == 1:
        return Path(classify_root_file(parts[0])) / parts[0]

    return Path("90-Needs-Classification/Original-Folders").joinpath(*parts)


def unique_destination(repo: Path, relative: Path) -> Path:
    candidate = repo / relative
    if not candidate.exists():
        return candidate

    suffix = candidate.suffix
    stem = candidate.name[:-len(suffix)] if suffix else candidate.name
    number = 2
    while True:
        alternate = candidate.with_name(f"{stem}__duplicate_{number}{suffix}")
        if not alternate.exists():
            return alternate
        number += 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        required=True,
        nargs="+",
        type=Path,
        help="One full ZIP or all ZIP parts, in any order",
    )
    parser.add_argument("--repo", default=Path("."), type=Path, help="Local Git repository directory")
    args = parser.parse_args()

    archives = [path.expanduser().resolve() for path in args.archive]
    repo = args.repo.expanduser().resolve()

    for archive in archives:
        if not archive.is_file():
            parser.error(f"Archive not found: {archive}")
    if not repo.is_dir() or not (repo / ".git").exists():
        parser.error(f"Repository directory is not a Git checkout: {repo}")

    metadata_dir = repo / "00-Metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, object]] = []
    skipped: list[dict[str, str]] = []
    duplicate_count = 0
    total_bytes = 0

    for archive in archives:
        with zipfile.ZipFile(archive, "r") as package:
            members = sorted(
                (item for item in package.infolist() if not item.is_dir()),
                key=lambda item: item.filename.casefold(),
            )

            for info in members:
                try:
                    parts = safe_parts(info.filename)
                except ValueError as error:
                    skipped.append({"archive": archive.name, "archive_path": info.filename, "reason": str(error)})
                    continue

                unix_mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(unix_mode):
                    skipped.append({
                        "archive": archive.name,
                        "archive_path": info.filename,
                        "reason": "symbolic-link entry is not imported",
                    })
                    continue

                if info.file_size > MAX_REGULAR_GIT_FILE:
                    raise RuntimeError(
                        f"{info.filename} is {info.file_size} bytes (>100 MiB). "
                        "Configure Git LFS or move it to a release asset before importing."
                    )

                relative = destination_for(parts)
                destination = unique_destination(repo, relative)
                if destination != repo / relative:
                    duplicate_count += 1

                destination.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                written = 0

                # Reading to EOF makes ZipExtFile validate the member CRC.
                with package.open(info, "r") as source, destination.open("xb") as target:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        target.write(chunk)
                        digest.update(chunk)
                        written += len(chunk)

                if written != info.file_size:
                    raise RuntimeError(
                        f"Size mismatch for {info.filename}: expected {info.file_size}, wrote {written}"
                    )

                records.append({
                    "archive": archive.name,
                    "archive_path": info.filename,
                    "repository_path": destination.relative_to(repo).as_posix(),
                    "size_bytes": written,
                    "extension": destination.suffix.lower(),
                    "sha256": digest.hexdigest(),
                })
                total_bytes += written

    catalog_path = metadata_dir / "FILE_CATALOG.csv"
    with catalog_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["archive", "archive_path", "repository_path", "size_bytes", "extension", "sha256"],
        )
        writer.writeheader()
        writer.writerows(records)

    manifest_path = metadata_dir / "MANIFEST_SHA256.txt"
    with manifest_path.open("w", encoding="utf-8", newline="\n") as stream:
        for item in sorted(records, key=lambda row: str(row["repository_path"]).casefold()):
            stream.write(f'{item["sha256"]}  {item["repository_path"]}\n')

    report = {
        "archives": [archive.name for archive in archives],
        "archive_count": len(archives),
        "files_imported": len(records),
        "total_payload_bytes": total_bytes,
        "total_payload_mib": round(total_bytes / (1024 * 1024), 2),
        "duplicate_destination_renames": duplicate_count,
        "skipped_entries": skipped,
        "zip_crc_check": "PASS",
        "sha256_manifest": "00-Metadata/MANIFEST_SHA256.txt",
        "file_catalog": "00-Metadata/FILE_CATALOG.csv",
    }
    report_path = metadata_dir / "ARCHIVE_IMPORT_REPORT.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("\nReview the generated catalog and 90-Needs-Classification/ before committing.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
