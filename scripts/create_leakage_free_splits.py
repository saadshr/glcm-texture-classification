"""Derive exact-byte-disjoint DTD partitions without changing official data.

Uses the standard library and the existing Pillow installation. Creation refuses
to overwrite outputs. --verify re-audits sources and outputs without writing.
"""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
CLASSES = ("banded", "chequered", "dotted", "fibrous", "knitted", "woven", "cracked", "striped")
SPLITS = ("train", "validation", "test")
OFFICIAL_CSV = "data/metadata/dtd_split1_official_audit.csv"
OFFICIAL_JSON = "data/metadata/dtd_split1_integrity.json"
MANIFEST = "data/metadata/dtd_split1_clean_manifest.csv"
INTEGRITY = "data/metadata/dtd_split1_clean_integrity.json"
DOCUMENT = "docs/data_cleaning_report.md"
FIELDS = ("relative_image_path", "class_label", "experimental_split", "sha256",
          "width", "height", "official_split", "group_official_splits")
SEED = 42


def require(condition, message):
    if not condition:
        raise ValueError(message)


def hash_bytes(content):
    return hashlib.sha256(content).hexdigest()


def hash_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass(frozen=True)
class Record:
    path: str
    label: str
    official_split: str
    sha256: str
    width: int
    height: int


def read_image(root, row):
    """Resolve a source row strictly inside the original image directory."""
    relative = PurePosixPath(row["relative_image_path"])
    require(row["class_label"] in CLASSES, "Unknown class in source manifest")
    require(row["split"] in SPLITS, "Unknown official partition")
    require(not relative.is_absolute() and ".." not in relative.parts
            and "\\" not in row["relative_image_path"], "Unsafe image path")
    require(len(relative.parts) == 6
            and relative.parts[:4] == ("data", "raw", "dtd", "images")
            and relative.parts[4] == row["class_label"] and relative.suffix == ".jpg",
            "Image path disagrees with class or original layout")
    path = root.joinpath(*relative.parts)
    require(path.resolve().is_relative_to((root / "data/raw/dtd/images").resolve()),
            "Image path escapes raw data directory")
    require(path.is_file(), f"Missing image: {relative}")
    before = hash_file(path)
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        image.load()
        dimensions = image.size
    require(dimensions == (int(row["width"]), int(row["height"]))
            and min(dimensions) > 0, f"Dimension mismatch: {relative}")
    require(hash_file(path) == before, f"Image changed during decoding: {relative}")
    return Record(relative.as_posix(), row["class_label"], row["split"], before, *dimensions)


def group_records(records):
    grouped = defaultdict(list)
    paths = set()
    for record in records:
        require(record.path not in paths, f"Repeated source path: {record.path}")
        require(record.label in CLASSES and record.official_split in SPLITS,
                "Unknown class or partition")
        paths.add(record.path)
        grouped[record.sha256].append(record)
    for digest, members in grouped.items():
        require(len({member.label for member in members}) == 1,
                f"Conflicting labels for identical content: {digest}")
        require(len({(member.width, member.height) for member in members}) == 1,
                f"Inconsistent dimensions within group: {digest}")
        members.sort(key=lambda member: member.path)
    return dict(grouped)


def source_snapshot(root):
    """Fingerprint metadata, preparation code, and all official split files."""
    protected = [OFFICIAL_CSV, OFFICIAL_JSON, "scripts/prepare_dtd.py"]
    protected.extend(f"data/raw/dtd/labels/{prefix}{index}.txt"
                     for prefix in ("train", "val", "test") for index in range(1, 11))
    return {path: hash_file(root / path) for path in sorted(protected)}


def audit_source(root):
    report = json.loads((root / OFFICIAL_JSON).read_text(encoding="utf-8"))
    require(hash_file(root / OFFICIAL_CSV) == report["metadata_csv_sha256"],
            "Official audit CSV differs from its integrity report")
    with (root / OFFICIAL_CSV).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["relative_image_path", "class_label", "split", "width", "height"],
                "Unexpected official audit schema")
        rows = list(reader)
    annotation_members = set()
    for split, filename in zip(SPLITS, ("train1.txt", "val1.txt", "test1.txt")):
        annotation = root / "data/raw/dtd/labels" / filename
        require(hash_file(annotation) == report["split_annotation_sha256"][filename],
                f"Official annotation changed: {filename}")
        for entry in annotation.read_text(encoding="utf-8").splitlines():
            if entry.split("/")[0] in CLASSES:
                annotation_members.add((f"data/raw/dtd/images/{entry}", split))
    require(len(rows) == 960 and len(annotation_members) == 960,
            "Expected 960 selected official entries")
    require({(row["relative_image_path"], row["split"]) for row in rows} == annotation_members,
            "Audit CSV disagrees with official split-1 annotations")
    require(Counter((row["class_label"], row["split"]) for row in rows)
            == Counter({(label, split): 40 for label in CLASSES for split in SPLITS}),
            "Official per-class partition counts differ from 40/40/40")
    records = [read_image(root, row) for row in rows]
    groups = group_records(records)
    observed = {
        digest: {(member.path.removeprefix("data/raw/dtd/images/"), member.official_split)
                 for member in members}
        for digest, members in groups.items() if len(members) > 1
    }
    documented = {
        group["sha256"]: {(member["path"], member["split"]) for member in group["images"]}
        for group in report["duplicate_content_groups"]
    }
    require(observed == documented, "Fresh duplicate audit differs from the official integrity report")
    require(len(groups) == report["selected_unique_image_sha256_count"],
            "Fresh unique-content count differs from official audit")
    return records, groups


def seeded_rank(seed, *parts):
    """Stable tie breaker, independent of Python's random/hash implementation."""
    return int.from_bytes(hashlib.sha256("\0".join((str(seed), *parts)).encode("utf-8")).digest()[:8], "big")


def balanced_targets(count):
    """Largest-remainder thirds; tied extra items go to train, then validation."""
    quotient, remainder = divmod(count, len(SPLITS))
    return {split: quotient + (index < remainder) for index, split in enumerate(SPLITS)}


def assign_class(groups, seed):
    """Exact dynamic program: balance first, minimize origin changes, then seed.

    States count train/validation allocations; test count follows from depth.
    Scores are (groups assigned outside all official origins, seeded tie sum).
    This avoids redistributing unaffected classes just to achieve random splits.
    """
    ordered = sorted(groups, key=lambda digest: (seeded_rank(seed, "group", digest), digest))
    targets = balanced_targets(len(ordered))
    costs = {(0, 0): (0, 0)}
    history = []
    for index, digest in enumerate(ordered):
        next_costs, parents = {}, {}
        origins = {member.official_split for member in groups[digest]}
        for (train, validation), score in costs.items():
            used = {"train": train, "validation": validation, "test": index - train - validation}
            for split in SPLITS:
                if used[split] >= targets[split]:
                    continue
                state = (train + (split == "train"), validation + (split == "validation"))
                candidate = (score[0] + (split not in origins),
                             score[1] + seeded_rank(seed, "allocation", digest, split))
                if state not in next_costs or candidate < next_costs[state]:
                    next_costs[state] = candidate
                    parents[state] = ((train, validation), split)
        costs = next_costs
        history.append(parents)
    state = (targets["train"], targets["validation"])
    require(state in costs, "No feasible balanced allocation")
    assignment = {}
    for digest, parents in zip(reversed(ordered), reversed(history)):
        state, split = parents[state]
        assignment[digest] = split
    return assignment


def make_manifest(groups, seed):
    rows = []
    for label in CLASSES:
        selected = {digest: members for digest, members in groups.items() if members[0].label == label}
        require(selected, f"Empty selected class: {label}")
        for digest, split in assign_class(selected, seed).items():
            members = selected[digest]
            candidates = [member for member in members if member.official_split == split] or members
            representative = min(candidates,
                                 key=lambda member: (seeded_rank(seed, "representative", member.path), member.path))
            rows.append({"relative_image_path": representative.path, "class_label": label,
                         "experimental_split": split, "sha256": digest,
                         "width": representative.width, "height": representative.height,
                         "official_split": representative.official_split,
                         "group_official_splits": ";".join(s for s in SPLITS
                                                          if any(m.official_split == s for m in members))})
    return sorted(rows, key=lambda row: (SPLITS.index(row["experimental_split"]),
                                        row["class_label"], row["relative_image_path"]))


def manifest_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def validate_manifest(root, rows, groups):
    require(len(rows) == len(groups), "Clean count does not equal unique source count")
    digests, paths = set(), set()
    per_class = {label: Counter() for label in CLASSES}
    for row in rows:
        digest, path = row["sha256"], row["relative_image_path"]
        require(digest not in digests and path not in paths, "Repeated clean image or SHA-256")
        require(digest in groups, "Invented content hash")
        require(row["class_label"] in CLASSES and row["experimental_split"] in SPLITS,
                "Unknown clean class or experimental partition")
        members = groups[digest]
        require(any(member.path == path and member.label == row["class_label"]
                    and member.official_split == row["official_split"] for member in members),
                "Representative provenance mismatch")
        origins = ";".join(s for s in SPLITS if any(m.official_split == s for m in members))
        require(row["group_official_splits"] == origins, "Group origin provenance mismatch")
        decoded = read_image(root, {"relative_image_path": path, "class_label": row["class_label"],
                                    "split": row["official_split"], "width": row["width"], "height": row["height"]})
        require(decoded.sha256 == digest, f"Clean image hash mismatch: {path}")
        digests.add(digest)
        paths.add(path)
        per_class[row["class_label"]][row["experimental_split"]] += 1
    require(digests == set(groups), "Missing unique source content")
    for label, counts in per_class.items():
        source_count = sum(members[0].label == label for members in groups.values())
        require(dict(counts) == balanced_targets(source_count), f"Unbalanced class: {label}")
    return {label: {split: per_class[label][split] for split in SPLITS} for label in CLASSES}


def build(root, seed):
    before = source_snapshot(root)
    records, groups = audit_source(root)
    print(f"Audited {len(records)} readable files; {len(groups)} unique SHA-256 values", flush=True)
    rows = make_manifest(groups, seed)
    counts = validate_manifest(root, rows, groups)
    content = manifest_bytes(rows)
    # Regenerate from reversed input, not the first run's row order or RNG state.
    require(content == manifest_bytes(make_manifest(group_records(list(reversed(records))), seed)),
            "Manifest is not reproducible")
    require(source_snapshot(root) == before, "Protected source changed during generation")
    retained = {row["sha256"]: row for row in rows}
    duplicate_groups = []
    for digest, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        row = retained[digest]
        duplicate_groups.append({
            "sha256": digest, "class_label": members[0].label,
            "cross_official_splits": len({m.official_split for m in members}) > 1,
            "members": [{"relative_image_path": m.path, "official_split": m.official_split} for m in members],
            "retained_path": row["relative_image_path"], "experimental_split": row["experimental_split"],
            "excluded_manifest_paths": [m.path for m in members if m.path != row["relative_image_path"]],
        })
    moved = [{"relative_image_path": row["relative_image_path"], "sha256": row["sha256"],
              "official_split": row["official_split"], "experimental_split": row["experimental_split"]}
             for row in rows if row["official_split"] != row["experimental_split"]]
    report = {
        "schema_version": 1, "status": "passed_exact_byte_deduplication", "seed": seed,
        "scope": "Eight-class derived experiment; exact file-content leakage only, not near-duplicate detection.",
        "strategy": {
            "target": "Equal thirds per class; largest remainder ties: train, validation, test.",
            "optimization": "Minimize groups assigned outside all original partitions, then SHA-256 seeded tie sum.",
            "representative": "Prefer a member from the assigned partition; seeded path rank breaks ties.",
            "seed_rank": "First 8 SHA-256 bytes of UTF-8 null-delimited seed and purpose identifiers, big endian.",
        },
        "classes": list(CLASSES), "official_path_count": len(records),
        "official_class_split_counts": {label: {split: sum(r.label == label and r.official_split == split
                                                          for r in records) for split in SPLITS} for label in CLASSES},
        "clean_image_count": len(rows), "excluded_reference_count": len(records) - len(rows),
        "duplicate_group_count": len(duplicate_groups),
        "cross_official_split_duplicate_group_count": sum(g["cross_official_splits"] for g in duplicate_groups),
        "clean_class_split_counts": counts,
        "clean_split_counts": {split: sum(counts[label][split] for label in CLASSES) for split in SPLITS},
        "duplicate_groups": duplicate_groups, "retained_reassignment_count": len(moved),
        "retained_reassignments": moved, "protected_source_sha256": before,
        "source_image_hash_inventory_sha256": hash_bytes("".join(
            f"{r.path}\t{r.sha256}\n" for r in sorted(records, key=lambda r: r.path)).encode("utf-8")),
        "manifest": MANIFEST, "manifest_sha256": hash_bytes(content),
        "checks": {name: True for name in (
            "all_960_sources_readable_dimensions_verified", "fresh_hashes_match_original_audit",
            "no_unknown_classes", "no_missing_images", "no_repeated_clean_paths_or_hashes",
            "zero_cross_experimental_split_hash_overlap", "one_representative_per_unique_source_hash",
            "balanced_class_targets", "manifest_byte_reproducible_with_reversed_source_order",
            "all_30_official_split_files_and_source_metadata_unchanged")},
        "limitations": [
            "Exact byte hashing does not detect re-encoded copies, near-duplicates, or shared physical sources.",
            "Dotted has 104 unique images; seven other classes have 120. No duplication, synthesis, or undersampling balances classes.",
            "This derived single split is not the complete official DTD benchmark or a physical-material label dataset.",
            "Partitions and seed must be fixed before future feature/model selection; test data remain reserved.",
        ],
    }
    return content, report


def render_document(report):
    counts = report["clean_class_split_counts"]
    lines = [
        "# Rapport de nettoyage expérimental du jeu DTD", "",
        "## Périmètre et audit recalculé", "",
        "Cette séparation dérivée porte sur les huit catégories DTD sélectionnées. Les images et les annotations officielles restent intactes. Aucun fichier image n’est supprimé, déplacé, modifié ou copié. Seules des références sont écartées du nouveau manifeste.", "",
        f"Les {report['official_path_count']} fichiers référencés ont été relus, vérifiés, intégralement décodés et hachés en SHA-256. Leurs dimensions et leurs appartenances officielles ont été comparées au CSV et aux annotations train1/val1/test1. L’audit confirme {report['clean_image_count']} contenus uniques et {report['duplicate_group_count']} paires identiques, toutes dans `dotted`, dont {report['cross_official_split_duplicate_group_count']} paires inter-partitions officielles.", "",
        "## Stratégie déterministe", "",
        f"La graine fixe est `{report['seed']}`. Les groupes sont définis par l’égalité exacte des SHA-256 ; un conflit de classes au sein d’un groupe provoque un échec. Un unique représentant est conservé pour chaque contenu.", "",
        "Les cibles sont des tiers par classe, arrondis par la méthode des plus forts restes. En cas d’égalité, les unités restantes sont attribuées à `train`, puis `validation`, puis `test`. Une programmation dynamique satisfait exactement ces cibles et minimise d’abord le nombre de groupes affectés hors de toutes leurs partitions d’origine. Une somme de rangs SHA-256 dépendant de la graine départage ensuite les solutions. L’ordre des entrées n’influence pas le résultat.", "",
        "Le représentant est choisi de préférence parmi les membres dont la partition officielle correspond à la partition expérimentale retenue ; les égalités sont départagées par un rang SHA-256 du chemin et de la graine. Les départages utilisent les huit premiers octets du SHA-256, interprétés comme un entier non signé en ordre big endian. Les champs sont encodés en UTF-8 et séparés par un octet nul.", "",
        "## Effectifs réels", "",
    ]
    for label in CLASSES:
        c = counts[label]
        lines.append(f"- `{label}` : entraînement {c['train']}, validation {c['validation']}, test {c['test']} ; total {sum(c.values())}.")
    totals = report["clean_split_counts"]
    lines.extend(["", f"Total : entraînement {totals['train']}, validation {totals['validation']}, test {totals['test']} ; **{report['clean_image_count']} images uniques**.", "",
                  "La classe `dotted` ne possède que 104 contenus uniques, contre 120 pour chacune des sept autres classes. L’équilibre entre classes ne peut donc pas être parfait sans supprimer d’autres contenus ou créer des observations artificielles. Ces options ne sont pas appliquées. Les effectifs par partition diffèrent au maximum d’une image pour chaque classe.", "",
                  "## Traçabilité par rapport aux partitions officielles", "",
                  f"Le nouveau manifeste écarte {report['excluded_reference_count']} références redondantes. Nombre de représentants conservés dont la partition expérimentale diffère de leur partition officielle : **{report['retained_reassignment_count']}**. Il s’agit d’affectations logiques ; aucun déplacement physique n’a lieu.", "",
                  "Le JSON fournit tous les membres, leurs partitions officielles, le représentant retenu, la partition expérimentale et les chemins écartés pour chacune des paires ci-dessous. Un membre écarté n’appartient à aucune partition expérimentale. Cela distingue l’exclusion d’une référence d’une réaffectation du représentant.", ""])
    for group in report["duplicate_groups"]:
        members = "; ".join(f"`{m['relative_image_path'].removeprefix('data/raw/dtd/images/')}` ({m['official_split']})" for m in group["members"])
        lines.append(f"- {members} → `{group['retained_path'].removeprefix('data/raw/dtd/images/')}` dans `{group['experimental_split']}`.")
    lines.extend(["", "## Fichiers et reproduction", "",
                  "- [Manifeste expérimental](../data/metadata/dtd_split1_clean_manifest.csv).",
                  "- [Rapport d’intégrité et traçabilité complète](../data/metadata/dtd_split1_clean_integrity.json).",
                  "- [Script de génération et de vérification](../scripts/create_leakage_free_splits.py).", "",
                  "Le CSV utilise des chemins relatifs à la racine du dépôt, une classe, `experimental_split`, `sha256`, les dimensions natives, `official_split` du représentant et `group_official_splits` pour les origines de son groupe. Les images restent sous `data/raw/dtd/images/`.", "",
                  "```powershell", "# Création uniquement si les trois sorties sont absentes",
                  f"python scripts/create_leakage_free_splits.py --seed {report['seed']}",
                  "# Vérification complète sans modifier les sorties existantes",
                  f"python scripts/create_leakage_free_splits.py --verify --seed {report['seed']}",
                  "python -m unittest discover -s tests -v", "```", "",
                  "Aucune dépendance n’est installée : la bibliothèque standard et l’installation existante de Pillow suffisent. Le script refuse d’écraser les sorties et contrôle les empreintes des métadonnées officielles, du script de préparation et des 30 fichiers de partitions avant et après l’opération. La vérification régénère le manifeste depuis les sources, recalcule les SHA-256 et relit les images. Elle compare aussi les trois sorties à leur contenu attendu.", "",
                  f"Empreinte SHA-256 du manifeste : `{report['manifest_sha256']}`.", "",
                  "## Contrôles d’intégrité et limites scientifiques", "",
                  "Les contrôles automatiques imposent zéro empreinte partagée entre partitions expérimentales, zéro image identique comptée plusieurs fois, la présence et la lisibilité des images, des classes connues, les cibles par classe et une reproduction octet par octet à partir d’entrées inversées. Le JSON contient les résultats détaillés. Les tests unitaires couvrent aussi les entrées invalides et les cas de réaffectation nécessaires.", "",
                  "L’absence de fuite de données (Data Leakage) est établie uniquement pour les contenus identiques octet par octet. Les copies réencodées, les quasi-doublons et les sources physiques communes ne sont pas détectés : une indépendance visuelle ou sémantique générale n’est pas démontrée. Les partitions officielles restent inchangées et demeurent historiquement concernées par les huit paires inter-partitions.", "",
                  "Cette séparation expérimentale dérivée ne doit pas être présentée comme le protocole officiel DTD complet. DTD décrit des attributs perceptifs, et non des identités de matériaux physiques. La graine et les partitions doivent être figées avant tout choix de caractéristiques ou de modèle ; le test reste réservé à l’évaluation finale. Aucun calcul GLCM, descripteur de Haralick ou entraînement de modèle n’a été réalisé.", ""])
    return "\n".join(lines).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--verify", action="store_true", help="Re-audit and compare outputs; do not write")
    args = parser.parse_args()
    outputs = (MANIFEST, INTEGRITY, DOCUMENT)
    for relative in outputs:
        require((ROOT / relative).is_file() if args.verify else not (ROOT / relative).exists(),
                f"{'Missing output' if args.verify else 'Refusing to overwrite'}: {relative}")
    content, report = build(ROOT, args.seed)
    rendered = (content, (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
                render_document(report))
    for relative, expected in zip(outputs, rendered):
        path = ROOT / relative
        if args.verify:
            require(path.read_bytes() == expected, f"Output differs from reproducible generation: {relative}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(expected)
    print(json.dumps({key: report[key] for key in (
        "status", "seed", "clean_class_split_counts", "clean_split_counts",
        "retained_reassignment_count", "manifest_sha256", "checks")}, indent=2))


if __name__ == "__main__":
    main()
