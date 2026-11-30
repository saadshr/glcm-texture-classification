"""Unit tests for exact-content grouping, optimal splitting and input integrity."""

import itertools
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import create_leakage_free_splits as cleaning


def record(name, split="train", label="banded", content=None):
    return cleaning.Record(f"data/raw/dtd/images/{label}/{name}.jpg", label, split,
                           cleaning.hash_bytes((content or name).encode()), 12, 10)


class GroupingTests(unittest.TestCase):
    def test_cross_partition_duplicates_form_one_group(self):
        records = [record("a", content="same"), record("b", "test", content="same")]
        groups = cleaning.group_records(records)
        self.assertEqual(len(groups), 1)
        self.assertEqual({r.official_split for r in next(iter(groups.values()))}, {"train", "test"})

    def test_same_content_with_conflicting_classes_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Conflicting labels"):
            cleaning.group_records([record("a", content="same"),
                                    record("b", label="dotted", content="same")])

    def test_repeated_source_path_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Repeated source path"):
            cleaning.group_records([record("a"), record("a")])

    def test_unknown_class_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown class"):
            cleaning.group_records([record("a", label="unknown")])

    def test_inconsistent_duplicate_dimensions_are_rejected(self):
        first = record("a", content="same")
        second = cleaning.Record(record("b").path, "banded", "test", first.sha256, 20, 10)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            cleaning.group_records([first, second])


class AllocationTests(unittest.TestCase):
    def test_largest_remainder_targets(self):
        self.assertEqual(cleaning.balanced_targets(104), {"train": 35, "validation": 35, "test": 34})
        self.assertEqual(cleaning.balanced_targets(120), dict.fromkeys(cleaning.SPLITS, 40))
        for count in range(1, 130):
            values = list(cleaning.balanced_targets(count).values())
            self.assertEqual(sum(values), count)
            self.assertLessEqual(max(values) - min(values), 1)

    def test_allocator_matches_brute_force_minimum_moves(self):
        groups = cleaning.group_records([
            record("a", content="a"), record("a2", "validation", content="a"),
            record("b"), record("c"), record("d", "test"), record("e", "test"),
        ])
        assignment = cleaning.assign_class(groups, 42)
        origins = {digest: {member.official_split for member in members} for digest, members in groups.items()}
        targets = cleaning.balanced_targets(len(groups))
        optimum = min(
            sum(split not in origins[digest] for digest, split in zip(groups, trial))
            for trial in itertools.product(cleaning.SPLITS, repeat=len(groups))
            if all(trial.count(split) == count for split, count in targets.items())
        )
        observed = sum(split not in origins[digest] for digest, split in assignment.items())
        self.assertEqual(observed, optimum)
        self.assertEqual({s: list(assignment.values()).count(s) for s in cleaning.SPLITS}, targets)

    def test_required_reassignments_are_supported(self):
        groups = cleaning.group_records([record(str(index)) for index in range(4)])
        assignment = cleaning.assign_class(groups, 42)
        self.assertEqual(sum(split != "train" for split in assignment.values()), 2)

    def test_reproducibility_is_independent_of_source_order(self):
        records = [record(f"{label}_{split}", split, label) for label in cleaning.CLASSES for split in cleaning.SPLITS]
        records += [record("duplicate", "test", content="banded_train")]
        original = cleaning.make_manifest(cleaning.group_records(records), 42)
        reversed_rows = cleaning.make_manifest(cleaning.group_records(list(reversed(records))), 42)
        self.assertEqual(cleaning.manifest_bytes(original), cleaning.manifest_bytes(reversed_rows))
        self.assertEqual(len(original), 24)
        self.assertEqual(len({r["sha256"] for r in original}), 24)
        self.assertTrue(all(row["official_split"] == row["experimental_split"] for row in original))
        self.assertEqual(next(row for row in original if row["sha256"] == record("banded_train").sha256)
                         ["group_official_splits"], "train;test")


class ImageAndManifestTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.relative = "data/raw/dtd/images/banded/example.jpg"
        self.path = self.root / self.relative
        self.path.parent.mkdir(parents=True)
        Image.new("RGB", (12, 10), (20, 30, 40)).save(self.path)
        self.row = {"relative_image_path": self.relative, "class_label": "banded",
                    "split": "train", "width": 12, "height": 10}

    def test_decode_preserves_original_image_bytes(self):
        before = self.path.read_bytes()
        decoded = cleaning.read_image(self.root, self.row)
        self.assertEqual(decoded.sha256, cleaning.hash_bytes(before))
        self.assertEqual((decoded.width, decoded.height), (12, 10))
        self.assertEqual(self.path.read_bytes(), before)

    def test_missing_image_is_rejected(self):
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing image"):
            cleaning.read_image(self.root, self.row)

    def test_unreadable_image_is_rejected(self):
        self.path.write_bytes(b"this is not a JPEG image")
        with self.assertRaises(OSError):
            cleaning.read_image(self.root, self.row)

    def test_wrong_dimensions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Dimension mismatch"):
            cleaning.read_image(self.root, {**self.row, "width": 13})

    def test_escaping_path_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsafe image path"):
            cleaning.read_image(self.root, {**self.row, "relative_image_path": "../outside.jpg"})

    def test_output_provenance_and_hash_are_validated(self):
        decoded = cleaning.read_image(self.root, self.row)
        groups = cleaning.group_records([decoded])
        row = {"relative_image_path": self.relative, "class_label": "banded",
               "experimental_split": "train", "sha256": decoded.sha256, "width": 12,
               "height": 10, "official_split": "test", "group_official_splits": "train"}
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            cleaning.validate_manifest(self.root, [row], groups)
        row["official_split"] = "train"
        row["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Invented content"):
            cleaning.validate_manifest(self.root, [row], groups)

    def test_creation_refuses_to_overwrite_existing_output(self):
        output = self.root / cleaning.MANIFEST
        output.parent.mkdir(parents=True)
        output.write_bytes(b"existing user metadata")
        with mock.patch.object(cleaning, "ROOT", self.root), mock.patch.object(sys, "argv", ["script"]):
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
                cleaning.main()
        self.assertEqual(output.read_bytes(), b"existing user metadata")


if __name__ == "__main__":
    unittest.main()
