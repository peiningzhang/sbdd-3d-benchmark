"""Shared settings for the reference builder, the evaluator and the summary."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST_LIGANDS = ROOT / "config/crossdocked_test_ligands.txt"

GENBENCH3D_COMMIT = "0926bc6614509aa10ccf6f69da0405d4be6af6b3"
LIGBOUNDCONF_SHA256 = "15e8e4635525f3d9452292e86995d28f6c24eb50baad661eb4c2665274d00fe2"

# GenBench3D defaults at the commit above.
REFERENCE_NAME = "ligboundconf"
REFERENCE_SETTINGS = dict(minimum_pattern_values=50, use_generalized_patterns=False)
VALIDITY3D = dict(q_value_threshold=0.001, steric_clash_safety_ratio=0.75,
                  maximum_ring_plane_distance=0.1, include_torsions=False,
                  consider_hydrogens=False)
CLASH = dict(clash_safety_ratio=0.75, consider_hs=False)
POCKET_RADIUS = 5.0  # Angstrom around the native ligand
MINIMIZATION = dict(n_steps=1000, distance_constraint=1.0)


def use_genbench3d(path=None):
    """Put a GenBench3D checkout at the front of sys.path."""
    path = Path(path or os.environ.get("GENBENCH3D_DIR") or ROOT / "third_party/genbench3d").resolve()
    if not (path / "genbench3d/geometry/reference_geometry.py").is_file():
        sys.exit(f"No GenBench3D checkout at {path}. Pass --genbench3d or set GENBENCH3D_DIR.")
    sys.path.insert(0, str(path))
    os.environ.setdefault("TQDM_DISABLE", "1")
    return path


def read_pockets():
    """The 100 CrossDocked2020 test pockets, in the usual (TargetDiff split) order."""
    pockets = []
    for index, line in enumerate(TEST_LIGANDS.read_text().split()):
        folder, ligand = line.split("/")
        pockets.append({
            "index": index,
            "key": f"{folder}_{ligand[:-len('.sdf')]}",
            "folder": folder,
            "ligand": ligand,
            "receptor": ligand[:10] + ".pdb",  # e.g. 2z3h_A_rec.pdb
        })
    return pockets


def reference_files(cache_dir):
    return [Path(cache_dir) / f"{REFERENCE_NAME}_geometry_{kind}.p"
            for kind in ("values", "kernel_densities")]
