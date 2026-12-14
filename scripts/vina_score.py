#!/usr/bin/env python3
"""AutoDock Vina score and local minimization of one model's ligands, as generated and relaxed.

Follows TargetDiff's evaluation: the ligand carries explicit hydrogens, the search box is the
ligand's bounding box plus 5 A around its own centre, the receptor is the pocket's .pdbqt in the
test set, and the ligand is prepared with Meeko through Open Babel. Per molecule and pose:

  vina_score  Vina's score of the pose as it is ("score only")
  vina_min    the score after Vina's local optimization of the pose ("minimize")

--samples and --evaluated are the same folders given to evaluate.py (--out there); the molecules
scored are the ones it tested, and the relaxed poses are its relaxed/*.sdf.gz. This script needs
only RDKit, Open Babel, Meeko (the version with `obutils`) and the vina package.

--out receives molecules/<pocket>.csv (one row per molecule), pockets/<index>.json (so an
interrupted run resumes), per_pocket.csv and summary.csv. Each pocket value is the median over
its molecules, and each summary value is the mean of the pocket medians.
"""
import argparse
import contextlib
import csv
import gzip
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent.parent
TEST_LIGANDS = ROOT / "config/crossdocked_test_ligands.txt"
BUFFER = 5.0  # Angstrom added to the ligand's extent along each axis
FIELDS = ("vina_score", "vina_min", "vina_score_relaxed", "vina_min_relaxed")


def read_pockets():
    pockets = []
    for index, line in enumerate(TEST_LIGANDS.read_text().split()):
        folder, ligand = line.split("/")
        pockets.append({"index": index, "key": f"{folder}_{ligand[:-len('.sdf')]}",
                        "folder": folder, "receptor": ligand[:10] + ".pdbqt"})
    return pockets


def find_sample(samples, pocket):
    for suffix in (".sdf", ".sdf.gz"):
        path = samples / f"{pocket['key']}_generated{suffix}"
        if path.is_file():
            return path
    return None


def read_sdf(path):
    from rdkit import Chem

    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as handle:
        return list(Chem.ForwardSDMolSupplier(handle, removeHs=False))


def keep(mol):
    """GenBench3D's filter: parsed, not empty, a single fragment."""
    from rdkit import Chem

    if mol is None or mol.GetNumAtoms() == 0:
        return False
    try:
        return "." not in Chem.MolToSmiles(mol)
    except Exception:
        return False


@contextlib.contextmanager
def quiet():
    with open(os.devnull, "w") as devnull, contextlib.redirect_stdout(devnull):
        yield


def prepare_pdbqt(mol):
    from meeko import MoleculePreparation
    from openbabel import pybel
    from rdkit import Chem

    ob_mol = pybel.readstring("sdf", Chem.MolToMolBlock(mol))
    preparator = MoleculePreparation()
    with quiet():
        preparator.prepare(ob_mol.OBMol)
        return preparator.write_pdbqt_string()


def score_pose(receptor, mol):
    """(score, minimized score) for a molecule with hydrogens, or (nan, nan) if Vina fails.

    Each molecule gets a new Vina object: one that is reused keeps the affinity maps of its
    first ligand and aborts the whole process on an atom type that ligand did not have.
    """
    from vina import Vina

    try:
        vina = Vina(sf_name="vina", cpu=1, verbosity=0)
        vina.set_receptor(receptor)
        positions = mol.GetConformer().GetPositions()
        center = ((positions.max(0) + positions.min(0)) / 2).tolist()
        size = (positions.max(0) - positions.min(0) + BUFFER).tolist()
        vina.set_ligand_from_string(prepare_pdbqt(mol))
        vina.compute_vina_maps(center=center, box_size=size)
        return float(vina.score()[0]), float(vina.optimize()[0])
    except Exception as error:
        print(f"  vina failed: {type(error).__name__}: {error}", flush=True)
        return math.nan, math.nan


def score_pocket(pocket, sample, test_set, evaluated, out):
    from rdkit import Chem, RDLogger

    RDLogger.DisableLog("rdApp.*")
    expected = json.loads((evaluated / "pockets" / f"{pocket['index']:03d}.json").read_text())
    kept = [(i, m) for i, m in enumerate(read_sdf(sample)) if keep(m)]
    if len(kept) != expected["tested"]:
        raise ValueError(f"{pocket['key']}: {len(kept)} molecules, evaluated {expected['tested']}")
    relaxed = {}
    relaxed_path = evaluated / "relaxed" / f"{pocket['key']}.sdf.gz"
    if relaxed_path.is_file():
        relaxed = {m.GetIntProp("source_record"): m for m in read_sdf(relaxed_path) if m}

    receptor = str(test_set / pocket["folder"] / pocket["receptor"])
    rows = []
    for record, mol in kept:
        row = {"record": record}
        row["vina_score"], row["vina_min"] = score_pose(receptor, Chem.AddHs(mol, addCoords=True))
        if record in relaxed:
            row["vina_score_relaxed"], row["vina_min_relaxed"] = score_pose(receptor, relaxed[record])
        rows.append(row)

    (out / "molecules").mkdir(exist_ok=True)
    write_csv(out / "molecules" / f"{pocket['key']}.csv", rows, ["record", *FIELDS])
    result = {"index": pocket["index"], "pocket": pocket["key"], "tested": len(kept)}
    for name in FIELDS:
        values = [r[name] for r in rows if r.get(name) is not None and math.isfinite(r[name])]
        result[name] = median(values) if values else None
        result["n_" + name] = len(values)
    # Written last and atomically: its presence marks the pocket as finished.
    partial = out / "pockets" / f"{pocket['index']:03d}.tmp"
    partial.write_text(json.dumps(result))
    partial.rename(partial.with_suffix(".json"))
    return result


def write_csv(path, rows, columns):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, restval="")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", required=True, type=Path)
    parser.add_argument("--evaluated", required=True, type=Path)
    parser.add_argument("--test-set", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--indices", type=int, nargs="+", help="restrict to these pocket indices")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    out, evaluated = args.out.resolve(), args.evaluated.resolve()
    (out / "pockets").mkdir(parents=True, exist_ok=True)
    rows, jobs = [], []
    for pocket in read_pockets():
        if args.indices and pocket["index"] not in args.indices:
            continue
        if not (evaluated / "pockets" / f"{pocket['index']:03d}.json").is_file():
            continue  # not evaluated, e.g. a pocket without samples
        done = out / "pockets" / f"{pocket['index']:03d}.json"
        if done.is_file():
            rows.append(json.loads(done.read_text()))
        else:
            jobs.append((pocket, find_sample(args.samples.resolve(), pocket),
                         args.test_set.resolve(), evaluated, out))
    print(f"{len(rows)} pockets already done, {len(jobs)} to run", flush=True)

    failed = []
    if jobs:
        with ProcessPoolExecutor(min(args.workers, len(jobs)), mp_context=get_context("spawn")) as pool:
            futures = {pool.submit(score_pocket, *job): job[0] for job in jobs}
            for future in as_completed(futures):
                pocket = futures[future]
                try:
                    rows.append(future.result())
                    print(f"done [{pocket['index']:3d}] {pocket['key']} ({len(rows)} finished)",
                          flush=True)
                except Exception as error:
                    failed.append(pocket["index"])
                    print(f"FAILED [{pocket['index']:3d}] {pocket['key']}: {error}", flush=True)

    if rows:
        rows.sort(key=lambda r: r["index"])
        columns = ["index", "pocket", "tested", *FIELDS, *("n_" + n for n in FIELDS)]
        write_csv(out / "per_pocket.csv", rows, columns)
        summary = {"pockets": len(rows), "tested": sum(r["tested"] for r in rows)}
        for name in FIELDS:
            values = [r[name] for r in rows if r.get(name) is not None]
            summary[name] = round(mean(values), 4) if values else None
            summary["n_" + name] = sum(r["n_" + name] for r in rows)
        write_csv(out / "summary.csv", [summary], list(summary))
        print(summary)
    if failed:
        sys.exit(f"{len(failed)} pockets failed: {sorted(failed)}")


if __name__ == "__main__":
    main()
