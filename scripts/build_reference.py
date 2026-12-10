#!/usr/bin/env python3
"""Fit the reference bond and angle distributions that Validity3D compares against."""
import argparse
import sys
from hashlib import sha256
from pathlib import Path

from common import (REFERENCE_NAME, REFERENCE_SETTINGS, REFERENCES, ROOT, reference_files,
                    use_genbench3d)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdf", required=True, type=Path,
                        help="S2_LigBoundConf_minimized.sdf, or crossdocked_ligands_train.sdf")
    parser.add_argument("--reference", choices=REFERENCES, default=REFERENCE_NAME)
    parser.add_argument("--cache", type=Path, default=ROOT / "reference_cache")
    parser.add_argument("--genbench3d")
    args = parser.parse_args()

    reference = REFERENCES[args.reference]
    if sha256(args.sdf.read_bytes()).hexdigest() != reference["sha256"]:
        sys.exit(f"{args.sdf} is not the {args.reference} file (SHA-256 mismatch).")
    if all(path.is_file() for path in reference_files(args.cache, args.reference)):
        sys.exit(f"The reference is already cached in {args.cache}.")
    args.cache.mkdir(parents=True, exist_ok=True)

    use_genbench3d(args.genbench3d)
    from genbench3d.data.source.sdf_source import SDFSource
    from genbench3d.geometry import ReferenceGeometry

    source = SDFSource(str(args.sdf), name=args.reference, **reference["source"])
    ReferenceGeometry(source=source, root=str(args.cache), **REFERENCE_SETTINGS)
    print("Wrote", *reference_files(args.cache, args.reference), sep="\n  ")


if __name__ == "__main__":
    main()
