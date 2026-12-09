#!/usr/bin/env python3
"""Make a pocket folder for MolSnapper's scripts/sample.py that samples only some pockets.

sample.py reads test_mol.sdf, test_pockets.pkl, test_table.csv and filetered_uuid.json from
--pocket_dir and samples the pockets whose uuid is in the JSON list. The authors' copy of that
list (in data/crossdocked of their repository) has 73 of the 100 uuids; this makes a folder
with the uuids you give, so the other 27 can be sampled. uuid is the index in the CrossDocked
test set (line number in config/crossdocked_test_ligands.txt, starting at 0).
"""
import argparse
import json
import os
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--molsnapper", type=Path, required=True, help="MolSnapper checkout")
parser.add_argument("--out", type=Path, required=True, help="pocket folder to create")
parser.add_argument("uuids", type=int, nargs="*", help="default: the pockets the authors leave out")
args = parser.parse_args()

data = args.molsnapper.resolve() / "data/crossdocked"
uuids = args.uuids or sorted(set(range(100)) - set(json.loads((data / "filetered_uuid.json").read_text())))
args.out.mkdir(parents=True)
for name in ("test_mol.sdf", "test_pockets.pkl", "test_table.csv"):
    os.symlink(data / name, args.out / name)
(args.out / "filetered_uuid.json").write_text(json.dumps(uuids))
print(f"{args.out}: {len(uuids)} pockets {uuids}")
