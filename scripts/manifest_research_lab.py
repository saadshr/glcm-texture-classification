"""Vérifier les captures et produire leur manifeste, sans ouvrir le dataset."""
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main():
    captures = ROOT / "docs/screenshots/10_research_lab"
    records = []
    for image_path in sorted(captures.glob("*.png")):
        with Image.open(image_path) as image:
            image.load()
            assert image.size == (3840, 2160), image_path
            dimensions = list(image.size)
        records.append({"file": image_path.name, "dimensions": dimensions,
                        "viewport": [1920, 1080], "device_scale_factor": 2,
                        "sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
                        "source": "Application Streamlit réelle, capture Playwright native",
                        "scope": "Viewport uniquement ; contenu inférieur accessible par défilement"})
    assert len(records) == 8
    (captures / "manifest.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(records)} captures PNG vérifiées en 3840 × 2160.")


if __name__ == "__main__":
    main()
