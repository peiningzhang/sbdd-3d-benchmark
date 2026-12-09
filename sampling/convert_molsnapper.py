#!/usr/bin/env python3
"""Turn MolSnapper's output folders into <pocket>_generated.sdf.gz files for scripts/evaluate.py.

Takes the first 100 shifted molecules (those placed in the receptor frame) of every pocket in
every given run folder.

  python sampling/convert_molsnapper.py --out data/samples/MolSnapper-100 --table <pocket folder>/test_table.csv \
      <run output folder> [<run output folder> ...]
"""
import argparse
import csv
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("runs", type=Path, nargs="+", help="folders given to run.sh as the output folder")
parser.add_argument("--table", type=Path, required=True, help="test_table.csv of the pocket folder")
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()

ligands = {l.split("/")[1][:-len(".sdf")]: l for l in (ROOT / "config/crossdocked_test_ligands.txt").read_text().split()}
ligand_of_uuid = {r["uuid"]: ligands[r["molecule_name"]] for r in csv.DictReader(args.table.open())}
args.out.mkdir(parents=True, exist_ok=True)
seen = set()
for folder in sorted(f for run in args.runs for f in run.glob("*_SDF/*") if f.is_dir()):
    ligand = ligand_of_uuid[folder.name]
    assert ligand not in seen, f"pocket {ligand} appears in two runs"
    seen.add(ligand)
    files = sorted(folder.glob("*_shifted.sdf"), key=lambda f: int(f.stem.split("_")[0]))[:100]
    with gzip.open(args.out / f"{ligand.replace('/', '_')[:-len('.sdf')]}_generated.sdf.gz", "wt") as handle:
        handle.write("".join(f.read_text().rstrip("\n") + "\n$$$$\n" for f in files))
    print(ligand, len(files))
print(len(seen), "pockets")
