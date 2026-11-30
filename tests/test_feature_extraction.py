"""CSV safety, provenance and real-data integration checks; no model training."""

import csv
from pathlib import Path

import cv2
import numpy as np
import pytest

from glcm_texture.features import FEATURE_COLUMNS
from scripts.extract_features import CSV_COLUMNS, ROOT, extract_dataset, extract_image_features, read_manifest
from scripts.create_leakage_free_splits import hash_file

FIELDS = ("relative_image_path", "class_label", "experimental_split", "sha256", "width", "height")


def write_manifest(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def dataset(tmp_path):
    rows = []
    for index, (label, split) in enumerate(zip(("banded", "chequered", "dotted"), ("train", "validation", "test"))):
        relative = f"data/raw/dtd/images/{label}/{label}_{index}.jpg"
        path = tmp_path / relative
        path.parent.mkdir(parents=True)
        gray = (np.arange(64).reshape(8, 8)*2 + index*30).astype(np.uint8)
        ok, encoded = cv2.imencode(".jpg", cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR))
        assert ok
        path.write_bytes(encoded.tobytes())
        rows.append(dict(zip(FIELDS, (relative, label, split, hash_file(path), "8", "8"))))
    manifest = tmp_path / "data/metadata/subset.csv"
    write_manifest(manifest, rows)
    return tmp_path, manifest, tmp_path / "data/processed/features.csv", rows


def test_export_preserves_order_metadata_finite_values_and_is_byte_reproducible(dataset):
    root, manifest, output, source = dataset
    before_manifest = manifest.read_bytes()
    source_bytes = {row["relative_image_path"]: (root / row["relative_image_path"]).read_bytes() for row in source}
    report = extract_dataset(manifest, output, root=root)
    second = root / "data/processed/repeated.csv"
    extract_dataset(manifest, second, root=root)
    assert output.read_bytes() == second.read_bytes()
    assert report["rows"] == 3 and report["numeric_columns"] == 72 and report["total_columns"] == 76
    assert report["split_counts"] == {"train": 1, "validation": 1, "test": 1}
    with output.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        assert tuple(reader.fieldnames) == CSV_COLUMNS
        rows = list(reader)
    for original, extracted in zip(source, rows):
        assert extracted["image_path"] == original["relative_image_path"]
        assert extracted["label"] == original["class_label"]
        assert extracted["partition"] == original["experimental_split"]
        assert extracted["sha256"] == original["sha256"]
        values = np.array([float(extracted[name]) for name in FEATURE_COLUMNS])
        assert values.shape == (72,) and np.isfinite(values).all()
        np.testing.assert_array_equal(values, extract_image_features(root / original["relative_image_path"]))
    assert manifest.read_bytes() == before_manifest
    assert all((root / relative).read_bytes() == content for relative, content in source_bytes.items())


def test_existing_csv_is_never_overwritten(dataset):
    root, manifest, output, _ = dataset
    output.parent.mkdir(parents=True)
    output.write_bytes(b"user data")
    with pytest.raises(FileExistsError):
        extract_dataset(manifest, output, root=root)
    assert output.read_bytes() == b"user data"


@pytest.mark.parametrize("field,value", [
    ("class_label", "unknown"), ("experimental_split", "unknown"),
    ("sha256", "invalid"), ("width", "0"),
    ("relative_image_path", "../outside.jpg"),
])
def test_invalid_manifest_rows_are_rejected_without_output(dataset, field, value):
    root, manifest, output, rows = dataset
    rows[0][field] = value
    write_manifest(manifest, rows)
    with pytest.raises(ValueError):
        extract_dataset(manifest, output, root=root)
    assert not output.exists()


def test_duplicate_content_across_partitions_is_rejected(dataset):
    root, manifest, output, rows = dataset
    rows[1]["sha256"] = rows[0]["sha256"]
    write_manifest(manifest, rows)
    with pytest.raises(ValueError, match="Repeated"):
        extract_dataset(manifest, output, root=root)
    assert not output.exists()


@pytest.mark.parametrize("problem", ["missing", "corrupt", "hash", "dimensions"])
def test_image_failures_leave_no_partial_output(dataset, problem):
    root, manifest, output, rows = dataset
    path = root / rows[-1]["relative_image_path"]
    if problem == "missing":
        path.unlink()  # Only this test's temporary synthetic fixture.
    elif problem == "corrupt":
        path.write_bytes(b"not an image")
        rows[-1]["sha256"] = hash_file(path)
    elif problem == "hash":
        rows[-1]["sha256"] = "0"*64
    else:
        rows[-1]["height"] = "9"
    write_manifest(manifest, rows)
    with pytest.raises((ValueError, FileNotFoundError)):
        extract_dataset(manifest, output, root=root)
    assert not output.exists()


def test_output_outside_ignored_processed_directory_is_rejected(dataset):
    root, manifest, _, _ = dataset
    with pytest.raises(ValueError, match="data/processed"):
        extract_dataset(manifest, root / "features.csv", root=root)


def test_label_and_partition_do_not_affect_feature_computation(dataset):
    root, manifest, output, rows = dataset
    original = rows[0]
    first = root / original["relative_image_path"]
    alternate = "data/raw/dtd/images/striped/same_content.jpg"
    second = root / alternate
    second.parent.mkdir(parents=True)
    second.write_bytes(first.read_bytes())  # Synthetic fixtures, never official images.
    write_manifest(manifest, [original])
    extract_dataset(manifest, output, root=root)
    changed = {**original, "relative_image_path": alternate, "class_label": "striped", "experimental_split": "test"}
    second_manifest = root / "data/metadata/alternate.csv"
    second_output = root / "data/processed/alternate.csv"
    write_manifest(second_manifest, [changed])
    extract_dataset(second_manifest, second_output, root=root)
    with output.open(newline="", encoding="utf-8") as stream:
        a = next(csv.DictReader(stream))
    with second_output.open(newline="", encoding="utf-8") as stream:
        b = next(csv.DictReader(stream))
    assert a["label"] != b["label"] and a["partition"] != b["partition"]
    assert [a[name] for name in FEATURE_COLUMNS] == [b[name] for name in FEATURE_COLUMNS]


def test_empty_manifest_is_rejected(tmp_path):
    manifest = tmp_path / "empty.csv"
    write_manifest(manifest, [])
    with pytest.raises(ValueError, match="contain images"):
        read_manifest(manifest)


@pytest.mark.parametrize("split", ["train", "validation", "test"])
def test_two_real_images_per_partition_are_finite_reproducible_and_unchanged(split):
    if not (ROOT / "data/raw/dtd/images").is_dir():
        pytest.skip("Local DTD data absent; run dataset preparation for integration checks.")
    rows = read_manifest(ROOT / "data/metadata/dtd_split1_clean_manifest.csv")
    selected = [row for row in rows if row["experimental_split"] == split][:2]
    assert len(selected) == 2
    for row in selected:
        path = ROOT / row["relative_image_path"]
        assert hash_file(path) == row["sha256"]
        values = extract_image_features(path)
        assert values.shape == (72,) and np.isfinite(values).all()
        np.testing.assert_array_equal(values, extract_image_features(path))
        assert hash_file(path) == row["sha256"]
