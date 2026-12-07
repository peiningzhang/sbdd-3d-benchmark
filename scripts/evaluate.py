#!/usr/bin/env python3
"""Evaluate one model's ligands with GenBench3D, before and after in-pocket relaxation.

--samples is a folder of <pocket>_generated.sdf (or .sdf.gz) files, where <pocket> is the
test-set ligand path with "/" replaced by "_" and without the extension.

--out receives pockets/<index>.json (one per finished pocket, so an interrupted run resumes),
relaxed/<pocket>.sdf.gz, per_pocket.csv and summary.csv.
"""
import argparse
import csv
import gzip
import json
import os
import shutil
import sys
import tempfile
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path
from statistics import mean

import numpy as np

from common import (CLASH, MINIMIZATION, POCKET_RADIUS, REFERENCE_NAME, REFERENCE_SETTINGS, ROOT,
                    VALIDITY3D, read_pockets, reference_files, use_genbench3d)

COUNTS = ("records", "tested", "unique", "tested_relaxed")
METRICS = ("diversity", "qed", "sa",
           "valid3d", "strain", "clash_free", "centroid_dist",
           "valid3d_relaxed", "strain_relaxed", "clash_free_relaxed", "centroid_dist_relaxed")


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


def has_coincident_atoms(mol):
    positions = [tuple(p) for p in mol.GetConformer().GetPositions()]
    return len(set(positions)) < len(positions)


def nanmedian(values):
    values = [v for v in values if np.isfinite(v)]
    return float(np.median(values)) if values else None


def init_worker(genbench3d, cache):
    global REFERENCE
    use_genbench3d(genbench3d)
    from rdkit import RDLogger
    from genbench3d.data.source.sdf_source import SDFSource
    from genbench3d.geometry import ReferenceGeometry

    RDLogger.DisableLog("rdApp.*")
    # The source path is only read when the cache is missing, which main() rules out.
    REFERENCE = ReferenceGeometry(source=SDFSource("unused.sdf", name=REFERENCE_NAME),
                                  root=str(cache), **REFERENCE_SETTINGS)


def conformer_metrics(mols, pocket, n_total, suffix=""):
    """Validity3D, strain, clashes and centroid distance. Mols must carry explicit hydrogens.

    Validity3D and the clash-free fraction are out of n_total, so a molecule that is missing
    from mols (failed relaxation) counts as a failure. The two medians cover mols only.
    """
    from genbench3d.conf_ensemble import GeneratedCEL
    from genbench3d.metrics.conf3d.energy_calculator import FFEnergyCalculator
    from genbench3d.metrics.conf3d.validity3d import Validity3D
    from genbench3d.metrics.pocket.distance_to_centroid import DistanceToNativeCentroid
    from genbench3d.metrics.pocket.steric_clash import StericClash

    if not n_total:
        return {}
    row = {"valid3d": 0.0, "clash_free": 0.0}
    if mols:
        # GenBench3D raises on atoms that share a position; count those molecules as invalid.
        usable = [m for m in mols if not has_coincident_atoms(m)]
        if usable:
            validity = Validity3D(reference_geometry=REFERENCE, **VALIDITY3D)
            validity.get(GeneratedCEL.from_mol_list(mol_list=usable, n_total_mols=n_total))
            row["valid3d"] = validity.n_valid_confs / n_total
        energy = FFEnergyCalculator("MMFF94s")
        row["strain"] = nanmedian([energy.compute_strain_energy(m, 0) for m in usable])
        ensemble = GeneratedCEL.from_mol_list(mol_list=mols, n_total_mols=len(mols))
        clash = StericClash(pocket, **CLASH)
        clash.get(ensemble)
        row["clash_free"] = clash.value * len(mols) / n_total
        row["centroid_dist"] = nanmedian(DistanceToNativeCentroid(pocket).get(ensemble))
    return {name + suffix: value for name, value in row.items()}


def load_pocket(pocket, test_set, work):
    from rdkit import Chem
    from genbench3d.data.structure.pocket import Pocket
    from genbench3d.data.structure.protein import Protein

    folder = test_set / pocket["folder"]
    # Protonate a private copy; GenBench3D writes next to its input.
    receptor = work / pocket["receptor"]
    shutil.copy(folder / pocket["receptor"], receptor)
    native = Chem.SDMolSupplier(str(folder / pocket["ligand"]), removeHs=False)[0]
    return Pocket(pdb_filepath=Protein(str(receptor)).protein_clean_filepath,
                  native_ligand=Chem.AddHs(native, addCoords=True),
                  distance_from_ligand=POCKET_RADIUS)


def receptor_is_parameterized(pocket_model):
    """False when MMFF94s lacks parameters for the receptor, e.g. selenomethionine."""
    from rdkit import Chem
    from rdkit.Chem import AllChem

    receptor = Chem.Mol(pocket_model.mol)
    Chem.SanitizeMol(receptor)
    return AllChem.MMFFHasAllMoleculeParams(receptor)


def relax_in_pocket(pocket_model, mols, key):
    """MMFF94s minimization with the protein fixed and ligand heavy atoms restrained."""
    from genbench3d.data.complex_minimizer import ComplexMinimizer

    minimizer = ComplexMinimizer(pocket_model, config=MINIMIZATION)
    relaxed = []
    for record, mol in mols:
        try:
            result = minimizer.minimize_ligand(mol)
        except Exception as error:
            print(f"  minimization failed on {key} record {record}: {error}", flush=True)
            continue
        if result is not None:
            result.SetIntProp("source_record", record)
            relaxed.append(result)
    return relaxed


def score_pocket(pocket, sample, test_set, out):
    from rdkit import Chem, RDConfig
    from rdkit.Chem import QED
    from genbench3d.conf_ensemble import GeneratedCEL
    from genbench3d.metrics.graph.diversity2d import Diversity2D
    from genbench3d.utils import preprocess_mols

    sys.path.append(os.path.join(RDConfig.RDContribDir, "SA_Score"))
    import sascorer

    records = read_sdf(sample)
    # preprocess_mols drops unreadable, empty and fragmented molecules
    kept = [(i, m) for i, m in enumerate(records) if preprocess_mols([m])]
    mols = [m for _, m in kept]
    with_h = [(i, Chem.AddHs(m, addCoords=True)) for i, m in kept]

    row = {"index": pocket["index"], "pocket": pocket["key"], "records": len(records),
           "tested": len(mols), "unique": len({Chem.MolToSmiles(m) for m in mols})}
    row["qed"] = nanmedian([QED.qed(m) for m in mols])
    row["sa"] = nanmedian([sascorer.calculateScore(m) for m in mols])
    if row["unique"] > 1:
        row["diversity"] = Diversity2D().get(
            GeneratedCEL.from_mol_list(mol_list=mols, n_total_mols=len(records)))

    previous = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="sbdd-eval-") as work:
        os.chdir(work)  # GenBench3D's minimizer writes debug files into the cwd
        try:
            pocket_model = load_pocket(pocket, test_set, Path(work))
            row.update(conformer_metrics([m for _, m in with_h], pocket_model, len(mols)))
            relaxed = []
            if receptor_is_parameterized(pocket_model):
                relaxed = relax_in_pocket(pocket_model, with_h, pocket["key"])
                row.update(conformer_metrics(relaxed, pocket_model, len(mols), "_relaxed"))
            else:
                print(f"  {pocket['key']}: MMFF94s cannot type the receptor, not relaxed", flush=True)
            row["tested_relaxed"] = len(relaxed)
        finally:
            os.chdir(previous)

    with gzip.open(out / "relaxed" / f"{pocket['key']}.sdf.gz", "wt") as handle:
        writer = Chem.SDWriter(handle)
        for mol in relaxed:
            writer.write(mol)
        writer.close()
    # Written last and atomically: its presence marks the pocket as finished.
    partial = out / "pockets" / f"{pocket['index']:03d}.tmp"
    partial.write_text(json.dumps(row))
    partial.rename(partial.with_suffix(".json"))
    return row


def write_csv(path, rows, columns):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    """Counts are totals. Each metric is the plain mean over pockets of the per-pocket value."""
    summary = {"pockets": len(rows)}
    summary.update({name: sum(r.get(name, 0) for r in rows) for name in COUNTS})
    # Molecules that relaxation was attempted on: pockets with a receptor MMFF94s can type.
    summary["relax_input"] = sum(r["tested"] for r in rows if r.get("valid3d_relaxed") is not None)
    for name in METRICS:
        values = [r[name] for r in rows if r.get(name) is not None]
        summary[name] = round(mean(values), 6) if values else None
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", required=True, type=Path)
    parser.add_argument("--test-set", required=True, type=Path, help="CrossDocked test_set folder")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--cache", type=Path, default=ROOT / "reference_cache")
    parser.add_argument("--genbench3d")
    parser.add_argument("--indices", type=int, nargs="+", help="restrict to these pocket indices")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    if not args.test_set.is_dir():
        parser.error(f"no such folder: {args.test_set}")
    if not all(path.is_file() for path in reference_files(args.cache)):
        parser.error(f"no reference in {args.cache}; run build_reference.py first")

    pockets = read_pockets()
    if args.indices:
        pockets = [p for p in pockets if p["index"] in args.indices]
    out = args.out.resolve()
    (out / "pockets").mkdir(parents=True, exist_ok=True)
    (out / "relaxed").mkdir(exist_ok=True)

    rows, jobs, missing = [], [], []
    for pocket in pockets:
        sample = find_sample(args.samples.resolve(), pocket)
        done = out / "pockets" / f"{pocket['index']:03d}.json"
        if not sample:
            missing.append(pocket["index"])
        elif done.is_file():
            rows.append(json.loads(done.read_text()))
        else:
            jobs.append((pocket, sample, args.test_set.resolve(), out))
    if missing:
        print(f"No samples for {len(missing)} pockets: {missing}", flush=True)
    print(f"{len(rows)} pockets already done, {len(jobs)} to run", flush=True)

    failed = []
    if jobs:
        with ProcessPoolExecutor(min(args.workers, len(jobs)), mp_context=get_context("spawn"),
                                 initializer=init_worker,
                                 initargs=(args.genbench3d, args.cache.resolve())) as pool:
            futures = {pool.submit(score_pocket, *job): job[0] for job in jobs}
            for future in as_completed(futures):
                pocket = futures[future]
                try:
                    rows.append(future.result())
                    print(f"done [{pocket['index']:3d}] {pocket['key']} "
                          f"({len(rows)} finished)", flush=True)
                except Exception:
                    failed.append(pocket["index"])
                    print(f"FAILED [{pocket['index']:3d}] {pocket['key']}", flush=True)
                    traceback.print_exc()

    if rows:
        rows.sort(key=lambda r: r["index"])
        write_csv(out / "per_pocket.csv", rows, ["index", "pocket", *COUNTS, *METRICS])
        summary = summarize(rows)
        write_csv(out / "summary.csv", [summary], list(summary))
        print(summary)
    if failed:
        sys.exit(f"{len(failed)} pockets failed: {sorted(failed)}")


if __name__ == "__main__":
    main()
