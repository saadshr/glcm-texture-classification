# DTD Dataset Preparation Plan

## Current Result: Preparation Blocked by Official Content Duplicates

The official archive was downloaded and extracted without modifying images or annotations. All 5,640 images decoded successfully, and every extracted file matched its archive bytes. The selected official split has exactly 960 distinct paths: 120 per selected category, with 40 training, 40 validation, and 40 test paths per category (320 per partition).

However, these 960 paths contain only **944 unique SHA-256 file hashes**. There are **16 byte-identical pairs**, all in `dotted`: eight pairs occur within one partition and **eight pairs cross partition boundaries**. For example, `dotted/dotted_0143.jpg` is in training and has the same bytes as test image `dotted/dotted_0133.jpg`.

Thus path-disjoint partitions are not content-disjoint. Preserving every official split-1 member and simultaneously forbidding repeated image content across splits is impossible for this selection. No files were deleted or reassigned. An experiment-ready `dtd_split1_manifest.csv` is deliberately **not created**.

Instead, `data/metadata/dtd_split1_official_audit.csv` records all 960 official entries, original dimensions, labels, and memberships for inspection only. **Do not use this audit CSV as a training manifest.** `data/metadata/dtd_split1_integrity.json` records all duplicate pairs, measured counts, hashes, and the blocked status. A change to the data policy requires an explicit decision: excluding duplicate observations reduces the requested counts, while retaining the complete official split retains content leakage. Neither change is silently applied.

Measured local results on November 28, 2026:

- Downloaded archive: 625,239,812 bytes (596.28 MiB).
- Extracted regular-file contents: 633,496,239 bytes (604.15 MiB), across 5,673 files. This is logical content size, not filesystem allocation.
- Archive SHA-256: `e42855a52a4950a3b59612834602aa253914755c95b0cff9ead6d07395f8e205` (locally computed).
- Selected image widths: 300 to 900 pixels; heights: 300 to 778 pixels. Some measured dimensions exceed the website's stated 640-pixel upper bound. Dimensions are measured from the unchanged originals, not clamped to the description.
- All 30 official partition annotation files are preserved. All 5,640 JPEGs passed full decoding; no unreadable images were found.

The transfer encountered a connection reset and was resumed from the partial file. The completed file matched the server's Content-Length and passed gzip integrity checks. An initial validation pass stopped at the first duplicate; the final validator records the complete duplicate audit and rejects experiment readiness.

## Scope and Scientific Interpretation

This experiment uses the Describable Textures Dataset (DTD), release R1.0.1, from [Oxford VGG](https://www.robots.ox.ac.uk/~vgg/data/dtd/). DTD describes perceptual texture attributes in natural images. It is not a dataset of physical material identities: a prediction of `woven` or `striped` must not be reported as identifying a material such as fabric or metal.

The source describes 5,640 images across 47 categories, with 120 images per category, and ten predefined train/validation/test partitions. Images vary in size; the source describes dimensions between 300 and 640 pixels. Actual selected dimensions are measured during validation and recorded in the integrity report.

The related publication is M. Cimpoi, S. Maji, I. Kokkinos, S. Mohamed, and A. Vedaldi, *Describing Textures in the Wild*, CVPR 2014. Cite this work when reporting experiments using DTD.

## Official Source and Acquisition

- Dataset website: <https://www.robots.ox.ac.uk/~vgg/data/dtd/>
- Archive: <https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz>
- Official README: <https://www.robots.ox.ac.uk/~vgg/data/dtd/download/README.txt>
- The archive URL redirects to `https://thor.robots.ox.ac.uk/dtd/dtd-r1.0.1.tar.gz`, another Oxford host. No unofficial mirror is used.

The website provides the dataset for research purposes. The repository's software license does not grant rights to the source images. Preserve the upstream documentation and consult the dataset maintainers before uses beyond the stated research scope; this project does not assert an additional image license.

The archive is retained locally under `data/downloads/`. Its measured byte length and locally computed SHA-256 are recorded in `data/metadata/dtd_split1_integrity.json`. That fingerprint supports future byte-for-byte comparison; it is not a checksum independently published by Oxford.

## Selected Categories and Partition Policy

The requested categories are `banded`, `chequered`, `dotted`, `fibrous`, `knitted`, `woven`, `cracked`, and `striped`. The class label is the primary attribute encoded in the image's parent directory. Joint attributes are retained in the raw annotations but are not used as multilabel targets in this experiment.

Only the official partition files `labels/train1.txt`, `labels/val1.txt`, and `labels/test1.txt` determine membership. Filter these files by the eight category names. Do not shuffle, randomly split, move observations between partitions, or combine lists from different split IDs. Other official split files remain in the raw extraction for provenance.

Expected counts, enforced by validation rather than assumed, are:

- Eight categories, 120 images per category, 960 selected images in total.
- For each category: 40 training, 40 validation, and 40 test images.
- Across categories: 320 training, 320 validation, and 320 test images.

The manifest uses split labels `train`, `validation`, and `test`. These map exactly to `train1.txt`, `val1.txt`, and `test1.txt`, respectively.

## Storage and Manifest Contract

Keep the complete original archive structure under `data/raw/dtd/`, including `images/`, `labels/`, `imdb/`, and any upstream files. Do not create separate train/validation/test image directories. The manifest is the subset: its rows reference the original files without duplicating them.

The intended `data/metadata/dtd_split1_manifest.csv` is UTF-8 CSV with these columns. In the current blocked run, only `dtd_split1_official_audit.csv` is written with this schema:

- `relative_image_path`: Forward-slash path relative to the repository root, for example `data/raw/dtd/images/banded/banded_0001.jpg` (illustrative filename).
- `class_label`: One of the eight selected category names.
- `split`: `train`, `validation`, or `test`.
- `width`: Original decoded image width in pixels.
- `height`: Original decoded image height in pixels.

Rows follow training, validation, then test order; within each split, paths are sorted lexicographically. No image resizing, recompression, color conversion, feature extraction, or augmentation occurs during preparation.

## Integrity and Reproducibility Protocol

The implementation is `scripts/prepare_dtd.py`. It uses Python's standard library and an already available Pillow installation; it does not install packages.

Before a usable manifest is written, the script must:

1. Read the gzip stream through EOF to verify its CRC and length trailer.
2. Reject unsafe paths, archive links, unsupported entry types, and duplicate archive paths.
3. Check extraction space and refuse to overwrite an existing `data/raw/dtd/` when extraction is requested.
4. Compare the size and SHA-256 of every extracted file with its corresponding archive member.
5. Verify and fully decode all 5,640 JPEG images, collecting original dimensions.
6. Check the full dataset has 47 categories with 120 images each.
7. Check full split 1 contains 1,880 entries per partition and 40 images per category in each partition.
8. Reject duplicate annotation paths and all pairwise partition overlaps; require the partition union to equal the full image set.
9. Require the selected union to equal all original images in the eight category directories, with the expected per-category and per-split counts.
10. Audit exact duplicate file contents using SHA-256. Block a usable manifest if any identical content crosses partitions, and record all duplicate groups, including within-partition pairs.
11. Confirm that all 30 official train/validation/test annotation files are preserved.
12. Write metadata using exclusive creation. On cross-partition content duplication, write only an official-membership audit CSV and a blocked integrity report, then exit with code 2. Otherwise write the manifest and integrity JSON. Never replace existing metadata.

The integrity JSON records archive and metadata CSV hashes, split annotation hashes, byte sizes, category counts, split counts, measured dimension ranges, duplicate groups, software versions, and a validation timestamp. CSV ordering is deterministic; the validation timestamp is intentionally run-specific.

For a clean reproduction, follow [data/README.md](../data/README.md). Existing raw data can be revalidated without `--extract` if the output metadata paths do not already exist. To compare a second preparation with existing metadata, use a separate checkout and compare CSV SHA-256 values. Do not delete existing files merely to rerun preparation. If a run fails, inspect its exception and any partial outputs before proceeding; never treat a partial extraction or a blocked audit as experiment-ready.

## Future Experiment Boundaries and Limitations

- Use training data to fit learned preprocessing and models. Use validation data for configuration selection, keeping the test set untouched until final evaluation.
- This eight-category, split-1 subset is not the full 47-category, ten-split DTD benchmark. Results must be labeled accordingly and should not be directly presented as the published benchmark protocol.
- Balanced categories do not remove variations in illumination, viewpoint, resolution, color, scale, or background. Native dimensions are retained for a later explicit preprocessing policy.
- Attributes may coexist in one image. A single primary-label classifier simplifies this richer annotation structure.
- Exact file hashes detect byte-identical duplicates, not visually similar or re-encoded images. Official split preservation does not prove independence of physical sources or remove near-duplicate leakage.
- No claim is made that category labels identify the underlying physical material.
- Dataset preparation produces no GLCMs, Haralick descriptors, trained models, performance scores, or interface.

The root project README is the earlier design document. This dataset plan and the measured integrity report specify the current DTD selection and preparation protocol.
