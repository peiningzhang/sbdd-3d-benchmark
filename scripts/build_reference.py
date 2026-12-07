#!/usr/bin/env python3
"""Fit the LigBoundConf bond and angle distributions that Validity3D compares against."""
import argparse
import sys
from hashlib import sha256
from pathlib import Path

from common import (LIGBOUNDCONF_SHA256, REFERENCE_NAME, REFERENCE_SETTINGS, ROOT,
                    reference_files, use_genbench3d)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdf", required=True, type=Path, help="S2_LigBoundConf_minimized.sdf")
    parser.add_argument("--cache", type=Path, default=ROOT / "reference_cache")
    parser.add_argument("--genbench3d")
    args = parser.parse_args()

    if sha256(args.sdf.read_bytes()).hexdigest() != LIGBOUNDCONF_SHA256:
        sys.exit(f"{args.sdf} is not the minimized LigBoundConf file (SHA-256 mismatch).")
    if all(path.is_file() for path in reference_files(args.cache)):
        sys.exit(f"The reference is already cached in {args.cache}.")
    args.cache.mkdir(parents=True, exist_ok=True)

    use_genbench3d(args.genbench3d)
    from genbench3d.data.source.sdf_source import SDFSource
    from genbench3d.geometry import ReferenceGeometry

    ReferenceGeometry(source=SDFSource(str(args.sdf), name=REFERENCE_NAME),
                      root=str(args.cache), **REFERENCE_SETTINGS)
    print("Wrote", *reference_files(args.cache), sep="\n  ")


if __name__ == "__main__":
    main()
