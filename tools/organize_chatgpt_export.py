#!/usr/bin/env python3
"""Safely organize the 2026-12-31 ChatGPT Library export into this repository.

The script preserves file bytes, records SHA-256 hashes, rejects unsafe ZIP paths,
and never overwrites an existing destination.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath


MAX_REGULAR_GIT_FILE = 100 * 1024 * 1024
ROOT_METADATA = {"EXPORT_INDEX_AR.md", "MANIFEST_SHA256.txt"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_parts(member_name: str) -> list[str]:
    normalized = member_name.replace("\\\\", "/")
    candidate = PurePosixPath(normalized)
    if candidate.is_absolute() or any(part in {"", ".", ".."} for part in candidate.parts):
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
        or name.startswith(("wp1_", "wp2_", "wp3_", "wp4_", "wp5_", "wp6_", "wp7_", "wp8_"))
        or "memory_phase" in name
        or "memory_layer" in name
        or "memory_manager" in name
        or "abi_" in name
        or "abi-" in name
    ):
        return "01-Corp_Engine"

    if (
        re.search(r"(^|[_-])area\\d*", name)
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
    # Export metadata lives at the ZIP root.
    if len(parts) == 1 and parts[0] in ROOT_METADATA:
        if parts[0] == "EXPORT_INDEX_AR.md":
            return Path("00-Metadata/EXPORT_INDEX_AR.md")
        return Path("00-Metadata/ORIGINAL_MANIFEST_SHA256.txt")

    # Existing project folder context is stronger than filename heuristics.
    if parts[0] == "Carnivores_Remake":
        return Path("03-Carnivores/Remake").joinpath(*parts[1:])
    if parts[0] == "Carnivores Ice Age Research":
        return Path("03-Carnivores/Ice-Age-Research").joinpath(*parts[1:])

    if len(parts) == 1:
        return Path(classify_root_file(parts[0])) / parts[0]

    # Preserve any other pre-existing folder hierarchy under an explicit review area.
    return Path("90-Needs-Classification/Original-Folders").joinpath(*parts)


def unique_path(root: Path, relative: Path) -> Path:
    candidate = root / relative
    if not candidate.exists():
        return candidate

    parent = candidate.parent
    suffix = candidate.suffix
    stem = candidate.name[:-len(suffix)] if suffix else candidate.name
    number = 2
    while True:
        alternate = parent / f"{stem}__duplicate_{number}{suffix}"
        if not alternate.exists():
            return alternate
        number += 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="Downloaded ChatGPT Library ZIP")
    parser.add_argument("--repo", default=Path("."), type=Path, help="Local repository directory")
    args = parser.parse_args()

    archive = args.archive.expanduser().resolve()
    repo = args.repo.expanduser().resolve()
    if not archive.is_file():
        parser.error(f"Archive not found: {archive}")
    if not repo.is_dir() or not (repo / ".git").exists():
        parser.error(f"Repository directory is not a Git checkout: {repo}")

    metadata_dir = repo / "00-Metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, object]] = []
    duplicate_count = 0
    skipped: list[dict[str, str]] = []
    total_bytes = 0

    with zipfile.ZipFile(archive, "r") as package:
        bad_member = package.testzip()
        if bad_member is not None:
            raise RuntimeError(f"ZIP CRC check failed for member: {bad_member}")

        members = sorted(
            (info for info in package.infolist() if not info.is_dir()),
            key=lambda info: info.filename.casefold(),
        )

        for info in members:
            try:
                parts = safe_parts(info.filename)
            except ValueError as exc:
                skipped.append({"archive_path": info.filename, "reason": str(exc)})
                continue

            # Reject Unix symbolic links. All accepted payload is copied as regular bytes.
            unix_mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(unix_mode):
                skipped.append({"archive_path": info.filename, "reason": "symbolic link entry"})
                continue

            if info.file_size > MAX_REGULAR_GIT_FILE:
                raise RuntimeError(
                    f"{info.filename} is {info.file_size} bytes (>100 MiB). "
                    "Stop and configure Git LFS before importing."
                )

            relative = destination_for(parts)
            destination = unique_path(repo, relative)
            if destination != repo / relative:
                duplicate_count += 1

            destination.parent.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256()
            written = 0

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

            checksum = digest.hexdigest()
            total_bytes += written
            records.append({
                "archive_path": info.filename,
                "repository_path": destination.relative_to(repo).as_posix(),
                "size_bytes": written,
                "sha256": checksum,
                "extension": destination.suffix.lower(),
            })

    catalog_path = metadata_dir / "FILE_CATALOG.csv"
    with catalog_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["archive_path", "repository_path", "size_bytes", "extension", "sha256"],
        )
        writer.writeheader()
        writer.writerows(records)

    manifest_path = metadata_dir / "MANIFEST_SHA256.txt"
    with manifest_path.open("w", encoding="utf-8", newline="\\n") as stream:
        for record in sorted(records, key=lambda item: str(item["repository_path"]).casefold()):
            stream.write(f'{record["sha256"]}  {record["repository_path"]}\\n')

    report = {
        "archive": archive.name,
        "files_imported": len(records),
        "total_payload_bytes": total_bytes,
        "total_payload_mib": round(total_bytes / (1024 * 1024), 2),
        "duplicate_destination_renames": duplicate_count,
        "skipped_entries": skipped,
        "zip_crc_check": "PASS",
        "sha256_manifest": "00-Metadata/MANIFEST_SHA256.txt",
        "file_catalog": "00-Metadata/FILE_CATALOG.csv",
    }
    (metadata_dir / "ARCHIVE_IMPORT_REPORT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )

    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("\\nReview the generated catalog and 90-Needs-Classification/ before committing.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
