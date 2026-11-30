"""Render frozen phase-06 results and retrospective examples, without training."""

import argparse
from pathlib import Path

from glcm_texture.reporting import generate_figures

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root",type=Path,default=Path("docs/screenshots"))
    args=parser.parse_args()
    output=args.output_root if args.output_root.is_absolute() else ROOT/args.output_root
    manifest=generate_figures(ROOT,output)
    print(f"Generated {len(manifest['figures'])} PNG figures at 300 dpi: {output}")


if __name__ == "__main__":
    main()
