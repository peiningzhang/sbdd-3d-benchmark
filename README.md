# sbdd-3d-benchmark

3D quality benchmark for structure-based molecule generation on the 100 CrossDocked2020 test
pockets, accompanying the review
[*Unraveling the potential of diffusion models in small-molecule generation*](https://doi.org/10.1016/j.drudis.2025.104413)
(Drug Discovery Today, 2025; [arXiv:2507.08005](https://arxiv.org/abs/2507.08005)).

Every molecule is scored with [GenBench3D](https://github.com/bbaillif/genbench3d) twice: as
generated, and after relaxation inside the pocket. **Work in progress.**

The numbers here are newly computed with a current GenBench3D, more pockets and more models.
They are not a reproduction of the tables in the review and should not be compared with them.

## Results

Sorted by relaxed Validity3D. Strain is in kcal/mol. Pairs read *as generated / after relaxation*.

| Model | Pockets | Molecules | Validity3D (%) | Strain | Clash-free (%) | Relaxation succeeded (%) | QED | SA | Diversity |
|---|---|---|---|---|---|---|---|---|---|
| AR | 97 | 9295 | 3.4 / 73.7 | 360.5 / 14.8 | 96.2 / 99.3 | 99.9 | 0.512 | 4.36 | 0.871 |
| SeFMol | 100 | 9829 | 3.7 / 68.9 | 1473.1 / 20.3 | 96.7 / 98.1 | 99.9 | 0.637 | 4.53 | 0.912 |
| Pocket2Mol | 100 | 9831 | 2.3 / 68.8 | 162.3 / 7.4 | 82.5 / 99.2 | 100.0 | 0.577 | 3.19 | 0.897 |
| PocketVE | 100 | 9455 | 6.9 / 64.2 | 131.8 / 16.1 | 96.9 / 99.5 | 99.9 | 0.630 | 3.48 | 0.899 |
| TAGMol | 100 | 9203 | 3.6 / 62.7 | 491.6 / 23.9 | 96.1 / 97.6 | 99.8 | 0.558 | 4.89 | 0.916 |
| AliDiff | 100 | 9232 | 2.3 / 59.6 | 1676.8 / 31.2 | 93.5 / 96.5 | 99.9 | 0.496 | 4.89 | 0.913 |
| IPDiff | 100 | 9010 | 3.7 / 58.2 | 1598.9 / 29.2 | 87.7 / 94.8 | 99.7 | 0.511 | 4.66 | 0.916 |
| TargetDiff | 100 | 9036 | 3.4 / 55.8 | 375.5 / 27.5 | 87.6 / 95.9 | 99.8 | 0.475 | 4.76 | 0.914 |
| BindDM | 100 | 9155 | 2.3 / 55.5 | 1906.7 / 28.9 | 89.4 / 94.9 | 99.9 | 0.501 | 4.76 | 0.918 |
| PocketXMol | 100 | 7561 | 3.1 / 54.9 | 93.1 / 12.2 | 97.3 / 98.5 | 98.7 | 0.518 | 2.91 | 0.877 |
| PAFlow | 100 | 8113 | 1.9 / 49.5 | 3201.7 / 33.9 | 98.2 / 89.1 | 92.0 | 0.494 | 4.86 | 0.910 |
| DecompDiff | 99 | 7196 | 1.1 / 44.4 | 348.1 / 31.2 | 79.8 / 92.7 | 94.8 | 0.432 | 4.59 | 0.905 |

Full values are in [`results/summary.csv`](results/summary.csv) and
[`results/per_pocket/`](results/per_pocket/). Read the table with these in mind:

- **Sample sets differ in how they were filtered.** PocketXMol's set has 10,000 records, of which
  7,561 are readable, connected molecules. The other sets contain only such molecules already.
- **PAFlow's sample set** has many conformers with atoms almost on top of each other, which is why
  its relaxation fails more often. We have not yet established whether this comes from the model or
  from how the set was produced.
- **Relaxed values cover 99 pockets.** The receptor of `TRAR_RHIRD` (1l3l) contains selenium,
  which MMFF94s has no parameters for, so nothing is relaxed there.

## Models

| Model | Also in the review's benchmark |
|---|---|
| TargetDiff, DecompDiff, IPDiff | yes |
| AR, Pocket2Mol, TAGMol, BindDM, AliDiff, SeFMol, PAFlow, PocketXMol, PocketVE | no |

Each model has up to 100 molecules per pocket. AR covers 97 pockets and DecompDiff 99.
PocketVE is our own follow-up method. Where each sample set came from, and the samples
themselves, are still to be documented and released.

Not yet included: DiffSBDD, KGDiff, PMDM, MolSnapper, AutoFragDiff and DecompOpt from the review,
and Vina scores.

## Metrics

| Metric | Definition | Per-pocket value |
|---|---|---|
| Validity3D | all bond lengths and angles are likely under the reference, no internal clash, rings planar where expected | fraction of molecules |
| Strain energy | MMFF94s energy released when the ligand relaxes in vacuum (kcal/mol) | median |
| Clash-free | no steric clash between ligand and pocket heavy atoms | fraction of molecules |
| Centroid distance | distance from the native ligand's centroid (Å) | median |
| Diversity | 1 − Tanimoto similarity over unique molecules | mean |
| QED, SA | drug-likeness; synthetic accessibility from 1 (easy) to 10 | median |

Each table entry is the mean of the per-pocket values over pockets.

- **Molecules tested.** Unreadable, empty and fragmented molecules are dropped first. A molecule
  with two atoms at exactly the same position (hydrogens included) counts as invalid.
- **Relaxation.** MMFF94s minimization with the protein fixed and ligand heavy atoms restrained
  to within 1 Å (GenBench3D's `ComplexMinimizer`, 1000 steps, pocket radius 5 Å). The minimizer
  can fail, when MMFF94s cannot type the ligand (all of DecompDiff's failures) or when the
  optimizer breaks on overlapping atoms (most of PAFlow's). Relaxed Validity3D and clash-free
  fractions keep the same denominator as before relaxation, so a failure counts against the model.
  Relaxed strain and centroid distance cover the molecules that were relaxed.
- **Reference.** Minimized LigBoundConf with hydrogens, GenBench3D's defaults: patterns need at
  least 50 reference values, q-value threshold 0.001, torsions and hydrogen geometry excluded.
- **A limit of Validity3D here.** LigBoundConf is small, so roughly half of the bonds in generated
  molecules match no reference pattern, and GenBench3D accepts those whatever their length (we
  saw a 0.006 Å carbon–carbon bond pass). Validity3D values computed with other references or
  settings are not comparable with these.

## Setup

```bash
git clone https://github.com/bbaillif/genbench3d.git third_party/genbench3d
git -C third_party/genbench3d checkout 0926bc6614509aa10ccf6f69da0405d4be6af6b3
conda env create -f third_party/genbench3d/environment.yml
conda activate genbench3d
pip install -e third_party/genbench3d
```

The numbers here were computed with Python 3.9, RDKit 2023.09.2, scikit-learn 0.24.2 and
NumPy 1.26.0. To use a GenBench3D checkout elsewhere, set `GENBENCH3D_DIR`.

## Data

Neither is redistributed here.

- **LigBoundConf, minimized** (`S2_LigBoundConf_minimized.sdf`, CC BY-NC 4.0):
  [supplement](https://pubs.acs.org/doi/suppl/10.1021/acs.jcim.0c01197/suppl_file/ci0c01197_si_002.zip)
  of [doi:10.1021/acs.jcim.0c01197](https://doi.org/10.1021/acs.jcim.0c01197).
  SHA-256 `15e8e4635525f3d9452292e86995d28f6c24eb50baad661eb4c2665274d00fe2`.
- **CrossDocked2020 test set**: the `test_set` folder distributed with
  [TargetDiff](https://github.com/guanjq/targetdiff), with the receptor and reference ligand of
  each pocket.

## Usage

Put one `<pocket>_generated.sdf` (or `.sdf.gz`) per pocket in a folder. `<pocket>` is the line of
`config/crossdocked_test_ligands.txt` with `/` replaced by `_` and without `.sdf`.

```bash
python scripts/build_reference.py --sdf data/S2_LigBoundConf_minimized.sdf
```

```bash
python scripts/evaluate.py --samples data/samples/MyModel --test-set data/test_set \
    --out outputs/MyModel --workers 8
```

The output folder holds `per_pocket.csv`, `summary.csv` and the relaxed conformers. A rerun with
the same `--out` skips finished pockets, so use a new folder when the samples change.

On a Slurm cluster, evaluate every folder under `data/samples/` with one array task each:

```bash
mkdir -p outputs/logs
```

```bash
TEST_SET=data/test_set sbatch --array=0-11 scripts/evaluate_array.sbatch
```

Then collect the results and print the table:

```bash
python scripts/summarize.py
```

## Citation

```bibtex
@article{zhang2025unraveling,
  title={Unraveling the potential of diffusion models in small-molecule generation},
  author={Zhang, Peining and Baker, Daniel and Song, Minghu and Bi, Jinbo},
  journal={Drug Discovery Today},
  volume={30},
  number={7},
  pages={104413},
  year={2025},
  publisher={Elsevier}
}
```

Validity3D, strain energy and relaxation come from GenBench3D (Baillif et al.,
[arXiv:2407.04424](https://arxiv.org/abs/2407.04424)); please cite it as well.

## License

Code is released under the [MIT License](LICENSE). Datasets keep their own licences.
