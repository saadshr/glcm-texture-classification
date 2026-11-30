"""Export the existing manifest as 72 features plus four traceability columns.

Run from the repository root: python -m scripts.extract_features
No learned transform, partition reassignment, image write, or overwrite occurs.
All rows are validated in memory before exclusive creation of the output CSV.
"""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath

import numpy as np

from glcm_texture import (
    FEATURE_COLUMNS, compute_glcm, flatten_glcm_features,
    load_image, quantize_grayscale, to_grayscale,
)
from scripts.create_leakage_free_splits import CLASSES, SPLITS, hash_file

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = Path("data/metadata/dtd_split1_clean_manifest.csv")
DEFAULT_OUTPUT = Path("data/processed/dtd_split1_features.csv")
CSV_COLUMNS = ("image_path", "sha256", "label", "partition", *FEATURE_COLUMNS)


def extract_image_features(path: str | Path) -> np.ndarray:
    """Image-only computation; labels and partition names are never inputs."""
    return _features_from_bgr(load_image(path))


def _features_from_bgr(image: np.ndarray) -> np.ndarray:
    return flatten_glcm_features(compute_glcm(quantize_grayscale(to_grayscale(image))))


def read_manifest(manifest: Path) -> list[dict[str, str]]:
    required = {"relative_image_path", "class_label", "experimental_split", "sha256", "width", "height"}
    with manifest.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if (not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames))
                or not required.issubset(reader.fieldnames)):
            raise ValueError("Manifest schema is missing required or unique columns.")
        rows = list(reader)
    if not rows:
        raise ValueError("Manifest must contain images.")
    paths, digests = set(), set()
    for row in rows:
        if None in row or any(not row.get(field) for field in required):
            raise ValueError("Malformed or incomplete manifest row.")
        if row["class_label"] not in CLASSES or row["experimental_split"] not in SPLITS:
            raise ValueError("Unknown class or partition in manifest.")
        if not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise ValueError("Invalid manifest SHA-256.")
        path = PurePosixPath(row["relative_image_path"])
        if (path.is_absolute() or ".." in path.parts or "\\" in row["relative_image_path"]
                or len(path.parts) != 6 or path.parts[:4] != ("data", "raw", "dtd", "images")
                or path.parts[4] != row["class_label"] or path.suffix != ".jpg"):
            raise ValueError("Image path does not match the original layout or class.")
        if int(row["width"]) <= 0 or int(row["height"]) <= 0:
            raise ValueError("Invalid manifest dimensions.")
        if row["relative_image_path"] in paths or row["sha256"] in digests:
            raise ValueError("Repeated image path or SHA-256 in clean manifest.")
        paths.add(row["relative_image_path"])
        digests.add(row["sha256"])
    return rows


def extract_dataset(manifest: Path, output: Path, *, root: Path = ROOT) -> dict:
    """Preserve manifest order and metadata; write only inside data/processed/."""
    manifest, output, root = Path(manifest), Path(output), Path(root)
    if not output.resolve().is_relative_to((root / "data/processed").resolve()) or output.suffix != ".csv":
        raise ValueError("Feature output must be a CSV inside this project's data/processed/ directory.")
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing CSV: {output}")
    source_hash = hash_file(manifest)
    rows = read_manifest(manifest)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    counts = Counter()
    for index, row in enumerate(rows, start=1):
        path = root.joinpath(*PurePosixPath(row["relative_image_path"]).parts)
        if not path.resolve().is_relative_to((root / "data/raw/dtd/images").resolve()):
            raise ValueError("Image resolves outside the original image directory.")
        if hash_file(path) != row["sha256"]:
            raise ValueError(f"Source image SHA-256 mismatch: {path}")
        image = load_image(path)
        if image.shape[:2] != (int(row["height"]), int(row["width"])):
            raise ValueError(f"Image dimensions differ from manifest: {path}")
        # The same image-only pipeline is used for every label and partition.
        values = _features_from_bgr(image)
        if values.shape != (72,) or not np.isfinite(values).all():
            raise ValueError(f"Expected 72 finite feature values: {path}")
        if hash_file(path) != row["sha256"]:
            raise ValueError(f"Image changed while extracting features: {path}")
        writer.writerow([row["relative_image_path"], row["sha256"], row["class_label"],
                         row["experimental_split"], *(format(float(value), ".17g") for value in values)])
        counts[row["class_label"], row["experimental_split"]] += 1
        if index % 100 == 0 or index == len(rows):
            print(f"Extracted {index}/{len(rows)} images", flush=True)
    if hash_file(manifest) != source_hash:
        raise ValueError("Source manifest changed during extraction.")
    content = stream.getvalue().encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as target:
        target.write(content)
    return {
        "rows": len(rows), "numeric_columns": len(FEATURE_COLUMNS), "total_columns": len(CSV_COLUMNS),
        "manifest_sha256": source_hash, "output_sha256": hashlib.sha256(content).hexdigest(),
        "split_counts": {split: sum(counts[label, split] for label in CLASSES) for split in SPLITS},
        "class_split_counts": {label: {split: counts[label, split] for split in SPLITS} for label in CLASSES},
        "all_features_finite": True, "output": str(output),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    output = args.output if args.output.is_absolute() else ROOT / args.output
    if manifest.resolve() == (ROOT / DEFAULT_MANIFEST).resolve():
        report = json.loads((ROOT / "data/metadata/dtd_split1_clean_integrity.json").read_text(encoding="utf-8"))
        if hash_file(manifest) != report["manifest_sha256"]:
            raise ValueError("Default clean manifest differs from its validated integrity report.")
    print(json.dumps(extract_dataset(manifest, output), indent=2))


if __name__ == "__main__":
    main()
