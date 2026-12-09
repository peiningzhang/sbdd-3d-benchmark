#!/usr/bin/env python3
"""Turn AutoFragDiff's pocket_<index>_mols.sdf files into <pocket>_generated.sdf.gz for scripts/evaluate.py.

  python sampling/convert_autofragdiff.py --out data/samples/AutoFragDiff <results folder>/<name>
"""
import argparse
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("run", type=Path, help="results folder of run.sh, <AFD_RESULTS>/<name>")
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()

args.out.mkdir(parents=True, exist_ok=True)
for index, ligand in enumerate((ROOT / "config/crossdocked_test_ligands.txt").read_text().split()):
    source = args.run / f"pocket_{index}_mols.sdf"
    if not source.is_file():
        print("missing", source)
        continue
    with gzip.open(args.out / f"{ligand.replace('/', '_')[:-len('.sdf')]}_generated.sdf.gz", "wt") as handle:
        handle.write(source.read_text())
