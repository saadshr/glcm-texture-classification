"""Validate DTD and create a split-1 manifest or blocked audit; no image writes.

Requires an already available Pillow installation. Does not install dependencies.
Run from any directory: python scripts/prepare_dtd.py [--extract]
Existing extraction and metadata files are never overwritten.
Cross-split duplicate content produces an audit/report instead of a usable
manifest and exits with code 2.
"""

import argparse
import csv
import gzip
import hashlib
import json
import platform
import shutil
import tarfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import PIL
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/downloads/dtd-r1.0.1.tar.gz"
RAW = ROOT / "data/raw"
DTD = RAW / "dtd"
METADATA = ROOT / "data/metadata"
CLASSES = (
    "banded", "chequered", "dotted", "fibrous", "knitted", "woven",
    "cracked", "striped",
)
SPLITS = {"train": "train1.txt", "validation": "val1.txt", "test": "test1.txt"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inspect_archive():
    require(ARCHIVE.is_file(), f"Missing official archive: {ARCHIVE}")
    # Read through EOF so gzip validates its CRC and uncompressed-length trailer.
    with gzip.open(ARCHIVE, "rb") as stream:
        while stream.read(1024 * 1024):
            pass
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        members = archive.getmembers()
    seen = set()
    for member in members:
        path = PurePosixPath(member.name)
        require(not path.is_absolute() and ".." not in path.parts,
                f"Unsafe archive member: {member.name}")
        require(path.parts and path.parts[0] == "dtd" and "\\" not in member.name,
                f"Unexpected archive path: {member.name}")
        require(member.isfile() or member.isdir(), f"Unsupported member: {member.name}")
        require(path.as_posix() not in seen, f"Duplicate archive entry: {member.name}")
        seen.add(path.as_posix())
    for name in ("train1.txt", "val1.txt", "test1.txt"):
        require(f"dtd/labels/{name}" in seen, f"Missing split annotation: {name}")
    return members


def extract(members):
    require(not DTD.exists(), f"Refusing to overwrite existing extraction: {DTD}")
    size = sum(member.size for member in members if member.isfile())
    require(shutil.disk_usage(ROOT).free > size + 1024 ** 3,
            "Insufficient disk space for extraction plus 1 GiB margin")
    RAW.mkdir(parents=True, exist_ok=True)
    with tarfile.open(ARCHIVE, "r|gz") as archive:
        for member in archive:
            destination = RAW.joinpath(*PurePosixPath(member.name).parts)
            if member.isdir():
                destination.mkdir(parents=True, exist_ok=True)
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, destination.open("xb") as target:
                shutil.copyfileobj(source, target)
    print("Extraction complete; original archive structure preserved", flush=True)


def validate(members):
    manifest_path = METADATA / "dtd_split1_manifest.csv"
    report_path = METADATA / "dtd_split1_integrity.json"
    audit_path = METADATA / "dtd_split1_official_audit.csv"
    require(not manifest_path.exists() and not report_path.exists() and not audit_path.exists(),
            "Metadata output already exists; refusing to overwrite it")
    # Compare every extracted file to its archive bytes, including annotations.
    verified_files = 0
    with tarfile.open(ARCHIVE, "r|gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            path = RAW.joinpath(*PurePosixPath(member.name).parts)
            require(path.is_file() and path.stat().st_size == member.size,
                    f"Missing or wrong-sized extracted file: {path}")
            digest = hashlib.sha256()
            with archive.extractfile(member) as source:
                for block in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(block)
            require(sha256(path) == digest.hexdigest(), f"Archive mismatch: {path}")
            verified_files += 1
            if verified_files % 1000 == 0:
                print(f"Verified {verified_files} extracted files against archive", flush=True)
    print("All extracted file bytes match the archive", flush=True)

    images = sorted((DTD / "images").glob("*/*.jpg"))
    full_counts = Counter(path.parent.name for path in images)
    require(len(full_counts) == 47 and len(images) == 5640, "Unexpected full DTD counts")
    require(set(full_counts.values()) == {120}, "Expected 120 images in every DTD class")
    dimensions = {}
    for path in images:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            image.load()  # Decode actual pixels, not just JPEG headers.
            require(image.width > 0 and image.height > 0, f"Invalid dimensions: {path}")
            dimensions[path.relative_to(DTD / "images").as_posix()] = image.size
    print(f"Decoded all {len(images)} original images successfully", flush=True)

    seen = set()
    selected_seen = set()
    content_splits = {}
    rows = []
    split_hashes = {}
    full_split_counts = {}
    counts = {label: {} for label in CLASSES}
    for split, filename in SPLITS.items():
        annotation = DTD / "labels" / filename
        entries = annotation.read_text(encoding="utf-8").splitlines()
        require(all(line and line == line.strip() for line in entries),
                f"Blank or whitespace-padded annotation in {filename}")
        require(len(entries) == len(set(entries)), f"Duplicate paths in {filename}")
        require(not seen.intersection(entries), f"Split overlap involving {filename}")
        seen.update(entries)
        full_split_counts[split] = len(entries)
        require(len(entries) == 1880, f"Unexpected full split size: {filename}")
        labels = Counter()
        for entry in sorted(entries):
            relative = PurePosixPath(entry)
            require(len(relative.parts) == 2 and entry in dimensions,
                    f"Invalid or missing annotation image: {entry}")
            label = relative.parts[0]
            labels[label] += 1
            if label not in CLASSES:
                continue
            selected_seen.add(entry)
            path = DTD / "images" / entry
            digest = sha256(path)
            content_splits.setdefault(digest, []).append({"path": entry, "split": split})
            width, height = dimensions[entry]
            rows.append({"relative_image_path": path.relative_to(ROOT).as_posix(),
                         "class_label": label, "split": split,
                         "width": width, "height": height})
        require(len(labels) == 47 and set(labels.values()) == {40},
                f"Expected 40 images per class in {filename}")
        for label in CLASSES:
            counts[label][split] = labels[label]
        split_hashes[filename] = sha256(annotation)

    require(seen == set(dimensions), "Full split-1 union differs from the original images")
    selected_originals = {entry for entry in dimensions if entry.split("/")[0] in CLASSES}
    require(selected_seen == selected_originals and len(rows) == 960,
            "Selected split union differs from the eight original class directories")
    totals = dict(Counter(row["split"] for row in rows))
    require(totals == {"train": 320, "validation": 320, "test": 320},
            f"Unexpected selected split totals: {totals}")
    for index in range(1, 11):
        for prefix in ("train", "val", "test"):
            require((DTD / "labels" / f"{prefix}{index}.txt").is_file(),
                    f"Missing preserved official split: {prefix}{index}.txt")

    duplicates = [
        {"sha256": digest, "images": records,
         "cross_split": len({record["split"] for record in records}) > 1}
        for digest, records in content_splits.items() if len(records) > 1
    ]
    cross_split_duplicates = [group for group in duplicates if group["cross_split"]]
    blocked = bool(cross_split_duplicates)
    output_path = audit_path if blocked else manifest_path
    report = {
        "status": "blocked_cross_split_duplicate_content" if blocked else "passed",
        "experiment_ready": not blocked,
        "source_url": "https://www.robots.ox.ac.uk/~vgg/data/dtd/",
        "archive_url": "https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz",
        "official_redirect_url": "https://thor.robots.ox.ac.uk/dtd/dtd-r1.0.1.tar.gz",
        "release": "R1.0.1", "split_id": 1,
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(), "pillow_version": PIL.__version__,
        "archive_bytes": ARCHIVE.stat().st_size, "archive_sha256": sha256(ARCHIVE),
        "archive_checksum_note": "Locally computed fingerprint; not an independently published vendor checksum.",
        "extracted_file_bytes": sum(m.size for m in members if m.isfile()),
        "extracted_file_count": sum(m.isfile() for m in members),
        "full_dataset_image_count": len(images), "full_dataset_class_count": len(full_counts),
        "full_split_counts": full_split_counts, "selected_classes": list(CLASSES),
        "selected_image_count": len(rows), "per_class_split_counts": counts,
        "selected_unique_image_sha256_count": len(content_splits),
        "duplicate_content_groups": duplicates,
        "cross_split_duplicate_group_count": len(cross_split_duplicates),
        "metadata_csv": output_path.relative_to(ROOT).as_posix(),
        "errors": (["Official split 1 repeats exact image content across partitions. "
                    "An experiment-ready manifest was withheld. Keeping all 960 paths and "
                    "eliminating content leakage requires a change to the requested policy."]
                   if blocked else []),
        "selected_split_counts": totals, "split_annotation_sha256": split_hashes,
        "selected_width_range": [min(r["width"] for r in rows), max(r["width"] for r in rows)],
        "selected_height_range": [min(r["height"] for r in rows), max(r["height"] for r in rows)],
        "integrity_checks": {
            "gzip_crc_and_length": "passed", "safe_archive_paths": "passed",
            "all_extracted_files_byte_identical_to_archive": "passed",
            "all_5640_images_verified_and_decoded": "passed",
            "all_30_official_split_files_preserved": "passed",
            "full_split1_paths_disjoint_and_complete": "passed",
            "selected_paths_disjoint_and_complete": "passed",
            "selected_image_sha256_unique": "failed" if duplicates else "passed",
            "selected_cross_split_content_disjoint": "failed" if blocked else "passed",
        },
        "limitations": ["SHA-256 uniqueness detects exact file duplicates, not near-duplicates.",
                         "DTD labels describe perceptual attributes, not physical material identities."],
    }
    METADATA.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    report["metadata_csv_sha256"] = sha256(output_path)
    with report_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2), flush=True)
    return not blocked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Extract into a new data/raw/dtd directory")
    args = parser.parse_args()
    members = inspect_archive()
    print(f"Validated gzip and {len(members)} archive entries", flush=True)
    if args.extract:
        extract(members)
    if not validate(members):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
