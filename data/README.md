# Local DTD Data

This directory holds the official Oxford DTD R1.0.1 release locally and versionable metadata for an eight-category experiment using official split 1. See [the dataset plan](../docs/dataset_plan.md) for sources, scientific scope, limitations, and validation requirements.

**Current status: blocked for experimentation.** All images are readable and official counts match, but the selected 960 paths contain only 944 unique file hashes. Eight duplicate pairs cross official partitions. The CSV produced is an **audit of official membership**, not a clean training manifest. Original files and splits are unchanged; see the integrity JSON for every duplicate pair. No experiment-ready manifest is produced until the conflicting count/split/content requirements are resolved explicitly.

## Organization

```text
data/
  README.md
  downloads/dtd-r1.0.1.tar.gz
  raw/dtd/
    images/<category>/<image>.jpg
    labels/train1.txt ... train10.txt
    labels/val1.txt ... val10.txt
    labels/test1.txt ... test10.txt
    labels/labels_joint_anno.txt
    imdb/imdb.mat
    ... other original archive files
  metadata/
    dtd_split1_official_audit.csv
    dtd_split1_integrity.json
```

The selected dataset consists of references to original images, not additional image copies. All 47 categories stay intact in the raw release; only `banded`, `chequered`, `dotted`, `fibrous`, `knitted`, `woven`, `cracked`, and `striped` appear in the selected manifest.

## Clean Preparation on Windows

Run PowerShell from the repository root. Python and Pillow must already be available; no dependency installation is part of this procedure. Check disk space before downloading (allow at least 3 GiB for the archive, extraction, and headroom).

```powershell
Get-PSDrive -Name C
python -c "import PIL; print(PIL.__version__)"
```

For a fresh download, refuse to replace either a completed archive or a partial file:

```powershell
New-Item -ItemType Directory -Path data/downloads -Force | Out-Null
if ((Test-Path data/downloads/dtd-r1.0.1.tar.gz) -or
    (Test-Path data/downloads/dtd-r1.0.1.tar.gz.part)) {
    throw 'Archive or partial download already exists; inspect before proceeding.'
}
curl.exe --location --fail --show-error --output data/downloads/dtd-r1.0.1.tar.gz.part https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz
if ($LASTEXITCODE -ne 0) { throw 'Download failed; retain the partial file for inspection.' }
Rename-Item -LiteralPath data/downloads/dtd-r1.0.1.tar.gz.part -NewName dtd-r1.0.1.tar.gz
python scripts/prepare_dtd.py --extract
if ($LASTEXITCODE -ne 0) { throw 'Preparation failed; inspect the error and partial outputs.' }
```

The official URL redirects to another Oxford server. Follow that redirect; do not substitute a mirror. After inspecting an interrupted `.part` file, explicitly resume it using `curl.exe --continue-at -` with the same official URL and output path. Rename it only after curl completes successfully.

The preparation script validates gzip integrity before extraction, verifies every extracted file against the archive, and fully decodes all images. It never overwrites an existing extraction or metadata outputs. It performs no image transformations. For an extraction already present, omit `--extract`; metadata output paths must still be unused. To repeat preparation without deleting anything, use a separate checkout and compare CSV hashes. Exit code 2 specifically means cross-partition content duplicates were found: inspect the audit/report rather than treating preparation as successful.

## Metadata

The CSV fields are `relative_image_path,class_label,split,width,height`. Image paths use forward slashes and are relative to the repository root, not this directory. Resolve them against the root regardless of the caller's current working directory.

Split membership comes exclusively from `train1.txt`, `val1.txt`, and `test1.txt`; `val1` becomes the CSV label `validation`. Verified counts are 40 paths per class per split, or 320 per split and 960 overall. The script rejects count mismatches, overlapping paths, and missing images. Cross-partition byte-identical images block `dtd_split1_manifest.csv`; the script instead writes `dtd_split1_official_audit.csv` and a blocked report. The JSON records measured counts, all duplicate groups, source URLs, SHA-256 fingerprints, byte sizes, dimension ranges, software versions, and integrity checks.

## Git Protection and Rights

The root `.gitignore` ignores data subdirectories by default, allowing this README and CSV/JSON metadata under `data/metadata/`. Downloaded archives, raw images, temporary downloads, and future generated data remain local. Do not force-add ignored files or upload the image dataset to GitHub. Keep software, documentation, and metadata versionable for a future authorized commit.

Oxford provides DTD for research purposes. The project's software license does not license the source images. Preserve upstream annotations and documentation and cite *Describing Textures in the Wild* (Cimpoi et al., CVPR 2014). No GLCM computation or model training is part of preparation.
