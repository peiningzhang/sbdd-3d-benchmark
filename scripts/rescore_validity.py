#!/usr/bin/env python3
"""Recompute Validity3D of an evaluated model against another reference.

Reads the same samples as evaluate.py and the relaxed conformers it wrote, so nothing is
relaxed again; the other metrics do not depend on the reference. Denominators are the same as in
evaluate.py: molecules tested before relaxation.

--evaluated is evaluate.py's --out folder for this model. --out receives per_pocket.csv and
summary.csv.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from statistics import mean

from common import (REFERENCE_SETTINGS, REFERENCES, VALIDITY3D, read_pockets, reference_files,
                    use_genbench3d)
from evaluate import find_sample, has_coincident_atoms, read_sdf, write_csv


def init_worker(genbench3d, cache, name):
    global REFERENCE
    use_genbench3d(genbench3d)
    from rdkit import RDLogger
    from genbench3d.data.source.sdf_source import SDFSource
    from genbench3d.geometry import ReferenceGeometry

    RDLogger.DisableLog("rdApp.*")
    # The source path is only read when the cache is missing, which main() rules out.
    REFERENCE = ReferenceGeometry(source=SDFSource("unused.sdf", name=name),
                                  root=str(cache), **REFERENCE_SETTINGS)


def validity(mols, n_total):
    from rdkit import Chem
    from genbench3d.conf_ensemble import GeneratedCEL
    from genbench3d.metrics.conf3d.validity3d import Validity3D

    # Only coinciding heavy atoms invalidate a molecule here. AddHs can put two hydrogens on
    # one point, which GenBench3D accepts when torsions and hydrogens are left out.
    usable = [m for m in mols if not has_coincident_atoms(Chem.RemoveHs(m, sanitize=False))]
    if not usable:
        return 0.0
    metric = Validity3D(reference_geometry=REFERENCE, **VALIDITY3D)
    metric.get(GeneratedCEL.from_mol_list(mol_list=usable, n_total_mols=n_total))
    return metric.n_valid_confs / n_total


def score_pocket(pocket, sample, relaxed, evaluated):
    from rdkit import Chem
    from genbench3d.utils import preprocess_mols

    mols = [Chem.AddHs(m, addCoords=True) for m in read_sdf(sample) if preprocess_mols([m])]
    if len(mols) != evaluated["tested"]:
        raise ValueError(f"{pocket['key']}: {len(mols)} molecules, evaluated {evaluated['tested']}")
    row = {"index": pocket["index"], "pocket": pocket["key"], "tested": len(mols)}
    if mols:
        row["valid3d"] = validity(mols, len(mols))
        # Absent when the receptor could not be relaxed against.
        if evaluated.get("valid3d_relaxed") is not None:
            row["valid3d_relaxed"] = validity(read_sdf(relaxed), len(mols))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", required=True, type=Path)
    parser.add_argument("--evaluated", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--reference", required=True, choices=REFERENCES)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--genbench3d")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    if not all(path.is_file() for path in reference_files(args.cache, args.reference)):
        parser.error(f"no {args.reference} reference in {args.cache}; run build_reference.py first")

    jobs = []
    for pocket in read_pockets():
        done = args.evaluated / "pockets" / f"{pocket['index']:03d}.json"
        if done.is_file():
            jobs.append((pocket, find_sample(args.samples, pocket),
                         args.evaluated / "relaxed" / f"{pocket['key']}.sdf.gz",
                         json.loads(done.read_text())))
    if not jobs:
        parser.error(f"no evaluated pockets in {args.evaluated}")

    with ProcessPoolExecutor(min(args.workers, len(jobs)), mp_context=get_context("spawn"),
                             initializer=init_worker,
                             initargs=(args.genbench3d, args.cache.resolve(), args.reference)) as pool:
        rows = list(pool.map(score_pocket, *zip(*jobs)))

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "per_pocket.csv", rows,
              ["index", "pocket", "tested", "valid3d", "valid3d_relaxed"])
    summary = {"pockets": len(rows), "tested": sum(r["tested"] for r in rows)}
    for name in ("valid3d", "valid3d_relaxed"):
        values = [r[name] for r in rows if r.get(name) is not None]
        summary[name] = round(mean(values), 6) if values else None
    write_csv(args.out / "summary.csv", [summary], list(summary))
    print(summary)


if __name__ == "__main__":
    main()
