# sbdd-3d-benchmark

3D quality benchmark for structure-based molecule generation on the 100 CrossDocked2020 test
pockets, accompanying the review
[*Unraveling the potential of diffusion models in small-molecule generation*](https://doi.org/10.1016/j.drudis.2025.104413)
(Drug Discovery Today, 2025; [arXiv:2507.08005](https://arxiv.org/abs/2507.08005)).

Every molecule is scored with [GenBench3D](https://github.com/bbaillif/genbench3d) twice: as
generated, and after relaxation inside the pocket. **Work in progress.**

The numbers here are newly computed with a current GenBench3D, more pockets and more models.
They are not a reproduction of Table 2 of the review and differ from it, for the reasons listed
[below](#why-these-numbers-differ-from-the-review).

## Results

Sorted by relaxed Validity3D. Vina scores and strain are in kcal/mol, lower is better. Pairs read *as generated / after relaxation*;
the second Validity3D column, against another reference, is as generated only.

| Model | Pockets | Molecules | Validity3D (%) | Validity3D, CrossDocked ref. (%) | Vina score | Vina min | Strain | Clash-free (%) | Relaxation succeeded (%) | QED | SA | Diversity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AR | 97 | 9295 | 3.4 / 73.7 | 38.7 | -5.82 / -5.05 | -6.23 / -5.86 | 360.5 / 14.8 | 96.2 / 99.3 | 99.9 | 0.512 | 4.36 | 0.871 |
| MolJO | 100 | 9734 | 9.9 / 71.1 | 77.5 | -7.53 / -6.67 | -8.20 / -7.94 | 107.3 / 11.4 | 97.7 / 98.1 | 98.6 | 0.559 | 2.97 | 0.891 |
| SeFMol | 100 | 9829 | 3.7 / 68.9 | 60.5 | -7.29 / -6.11 | -7.90 / -7.26 | 1473.1 / 20.3 | 96.7 / 98.1 | 99.9 | 0.637 | 4.53 | 0.912 |
| Pocket2Mol | 100 | 9831 | 2.3 / 68.8 | 37.8 | -5.42 / -6.02 | -6.62 / -6.72 | 162.3 / 7.4 | 82.5 / 99.2 | 100.0 | 0.577 | 3.19 | 0.897 |
| PocketVE | 100 | 9455 | 6.9 / 64.2 | 79.5 | -7.59 / -6.85 | -8.03 / -7.74 | 131.8 / 16.1 | 96.9 / 99.5 | 99.9 | 0.630 | 3.48 | 0.899 |
| PMDM | 100 | 9924 | 25.1 / 63.1 | 68.0 | -1.24 / -3.29 | -5.39 / -5.64 | 127.8 / 22.2 | 62.8 / 89.1 | 99.0 | 0.566 | 4.47 | 0.925 |
| TAGMol | 100 | 9203 | 3.6 / 62.7 | 70.0 | -6.86 / -5.73 | -7.78 / -7.20 | 491.6 / 23.9 | 96.1 / 97.6 | 99.8 | 0.558 | 4.89 | 0.916 |
| AliDiff | 100 | 9232 | 2.3 / 59.6 | 50.4 | -6.94 / -5.56 | -7.82 / -7.03 | 1676.8 / 31.2 | 93.5 / 96.5 | 99.9 | 0.496 | 4.89 | 0.913 |
| MolSnapper-100 | 100 | 10000 | 5.8 / 59.6 | 50.7 | -4.33 / -4.32 | -5.52 / -5.38 | 270.9 / 18.1 | 94.5 / 97.3 | 98.9 | 0.419 | 3.79 | 0.875 |
| KGDiff | 100 | 8813 | 5.0 / 58.4 | 55.2 | -7.89 / -6.43 | -8.59 / -7.72 | 4166.1 / 30.1 | 99.2 / 98.0 | 99.8 | 0.507 | 5.15 | 0.919 |
| IPDiff | 100 | 9010 | 3.7 / 58.2 | 61.9 | -6.28 / -5.60 | -7.38 / -6.90 | 1598.9 / 29.2 | 87.7 / 94.8 | 99.7 | 0.511 | 4.66 | 0.916 |
| MolCRAFT | 100 | 9667 | 10.7 / 56.1 | 90.1 | -6.68 / -5.73 | -7.20 / -6.86 | 108.6 / 16.8 | 97.3 / 99.4 | 100.0 | 0.497 | 3.87 | 0.900 |
| TargetDiff | 100 | 9036 | 3.4 / 55.8 | 75.7 | -5.73 / -5.22 | -6.74 / -6.46 | 375.5 / 27.5 | 87.6 / 95.9 | 99.8 | 0.475 | 4.76 | 0.914 |
| BindDM | 100 | 9155 | 2.3 / 55.5 | 58.4 | -6.18 / -5.29 | -7.24 / -6.67 | 1906.7 / 28.9 | 89.4 / 94.9 | 99.9 | 0.501 | 4.76 | 0.918 |
| MolSnapper | 73 | 7300 | 3.6 / 55.3 | 48.6 | -5.23 / -5.05 | -5.87 / -5.70 | 313.3 / 20.6 | 94.8 / 97.0 | 98.6 | 0.377 | 4.12 | 0.876 |
| PocketXMol | 100 | 7561 | 3.1 / 54.9 | 79.5 | -6.20 / -5.91 | -7.07 / -6.92 | 93.1 / 12.2 | 97.3 / 98.5 | 98.7 | 0.518 | 2.91 | 0.877 |
| DiffSBDD | 100 | 10000 | 2.1 / 50.2 | 47.2 | -3.97 / -4.30 | -5.76 / -5.68 | 522.1 / 31.8 | 70.7 / 87.3 | 99.5 | 0.467 | 4.83 | 0.919 |
| PAFlow | 100 | 8113 | 1.9 / 49.5 | 38.2 | -7.48 / -5.85 | -8.32 / -7.29 | 3201.7 / 33.9 | 98.2 / 89.1 | 92.0 | 0.494 | 4.86 | 0.910 |
| AutoFragDiff | 100 | 9545 | 2.9 / 49.0 | 49.4 | -3.32 / -3.95 | -5.62 / -5.66 | 366.1 / 33.4 | 68.8 / 90.1 | 99.5 | 0.454 | 4.49 | 0.917 |
| ResGen | 99 | 9895 | 1.4 / 47.7 | 39.5 | 8.32 / -1.50 | -4.49 / -5.30 | 146.5 / 25.0 | 21.4 / 70.9 | 99.9 | 0.592 | 2.88 | 0.882 |
| DecompDiff | 99 | 7196 | 1.1 / 44.4 | 71.9 | -5.68 / -4.97 | -7.05 / -6.87 | 348.1 / 31.2 | 79.8 / 92.7 | 94.8 | 0.432 | 4.59 | 0.905 |

The generated molecules, their relaxed conformers and their per-molecule Vina scores (all models in the table) are in the
Hugging Face dataset [peiningzhang/sbdd-3d-benchmark](https://huggingface.co/datasets/peiningzhang/sbdd-3d-benchmark).

Full values are in [`results/summary.csv`](results/summary.csv) and
[`results/per_pocket/`](results/per_pocket/). Read the table with these in mind:

- **The CrossDocked-reference column** is Validity3D of the molecules as generated, against bond and
  angle distributions fitted on the 100,000 CrossDocked training ligands that GenBench3D
  distributes. That reference is read without hydrogens while the molecules are scored with
  them, so a bond or angle whose pattern includes a hydrogen neighbour has no reference and
  passes (76 to 90% of bonds in a 20-pocket test). It checks much less than the LigBoundConf
  reference: compare models within one column, never across the two. Only coinciding heavy
  atoms invalidate a molecule in this column. Per-pocket values, also after relaxation, are in
  [`results/per_pocket_crossdocked/`](results/per_pocket_crossdocked/).
- **Vina** follows TargetDiff's evaluation (see [Metrics](#metrics)). *Vina score* is the score of
  the pose as it is, *Vina min* after Vina's own local optimization; docking is not run. Poses with
  clashes can score above zero (as generated: ResGen +8.3, PMDM −1.2), which Vina min mostly
  removes. The score grows with molecule size and is not normalized for it.
- **Sample sets differ in how they were filtered.** PocketXMol's set has 10,000 records, of which
  7,561 are readable, connected molecules. AutoFragDiff's has 9,911 records and 9,545 such
  molecules. The other sets contain only, or almost only, such molecules already, so their failed
  generations do not show up here.
- **Two models use more of the native ligand than the pocket location.** MolSnapper is conditioned
  on its pharmacophore points and keeps only molecules that satisfy at least half of them.
  AutoFragDiff's sampling script takes molecule sizes from the space around the native ligand and
  starts from a pocket atom next to it. Their rows are not like-for-like comparisons.
- **MolSnapper has two rows.** `MolSnapper` is the 73 pockets its authors evaluate;
  `MolSnapper-100` adds the other 27. The native ligands of those 27 are mostly smaller, and the
  molecules generated there score higher (relaxed Validity3D 71.2% against 55.3%), so do not read
  the gap between the two rows as an improvement of the model.
- **MolSnapper was not trained on CrossDocked2020.** It conditions MolDiff, which was trained on
  GEOM-Drug.
- **PAFlow's sample set** has many conformers with atoms almost on top of each other, which is why
  its relaxation fails more often. We have not yet established whether this comes from the model or
  from how the set was produced.
- **Relaxed values leave out one pocket.** The receptor of `TRAR_RHIRD` (1l3l) contains selenium,
  which MMFF94s has no parameters for, so nothing is relaxed there.

## Why these numbers differ from the review

Table 2 of the review gives Validity3D, strain, QED, SA and Vina scores for nine target-aware models,
sampled 1000 molecules each for five test pockets (2Z3H, 2PQW, 5L1V, 2E24 and 4PXZ, which are test
indices 0, 15, 30, 45 and 60 in [`config/crossdocked_test_ligands.txt`](config/crossdocked_test_ligands.txt)).
Its sample files and scripts were not kept, so it cannot be rerun, and the values here differ for
five reasons.

1. **Five pockets against a hundred.** A mean over five pockets is noisy: for the eight models the
   two tables share, the mean of five randomly drawn pockets has a standard deviation of 6 to 9
   points of relaxed Validity3D. The five pockets are also harder than the average one: on them,
   seven of the eight models score lower here than over 100 pockets (the exception is MolSnapper).
   For DecompDiff, TargetDiff, IPDiff, DiffSBDD, KGDiff and AutoFragDiff, our relaxed Validity3D on
   those five pockets is 35.9 to 50.5% (review: 40.2 to 47.0%) and 44.4 to 58.4% over 100 pockets;
   the raw values are 0.0 to 3.0% on the five pockets (review: 0.2 to 2.4%). The order of the models
   is not stable either: DecompDiff is first of these six in the review and last here.
2. **A different GenBench3D configuration.** The review used GenBench3D as it was before its
   April 2025 changes, and we reconstructed its settings as closely as we could: the minimized
   LigBoundConf read without hydrogens, generalized patterns on, at least 50 values per pattern,
   relaxation inside the pocket. Applied to the released DecompOpt samples for the five pockets,
   this reproduces the review's DecompOpt row (Validity3D 0.0 / 35.2%, strain 518.9 / 42.2, against
   0.0 / 36.2% and 518.6 / 42.4). This repository uses the current version, with hydrogens added
   and generalized patterns off (see [Metrics](#metrics)). These choices decide how many bonds
   are checked at all: on one pocket's molecules the same samples scored between 0% and 64% relaxed
   Validity3D depending on them, so Validity3D values from different settings cannot be compared.
   Strain is less affected: the relaxed values here (20 to 34 kcal/mol for these eight models) and
   in the review (19 to 45) are of the same order.
3. **Different samples.** Where authors released molecules, we use those, and the other sets were
   sampled again, so the molecules are not the review's. The largest differences are PMDM, whose
   Validity3D fell after relaxation in the review (6.2 to 2.9%) and rises here (25.1 to 63.1%, and 60.1%
   on the five pockets), and MolSnapper, 37.1% relaxed in the review and 68.6% here on the same five
   pockets. We do not know why; the review's PMDM also has a much higher SA score (7.29 against
   4.47 here), which suggests a different set of molecules.
4. **Vina.** Vina scores agree with the review much better than Validity3D does: TargetDiff
   scores −5.7 / −5.2 here against −5.6 / −4.9 in the review, KGDiff −7.9 / −6.4 against −7.0 / −5.6,
   IPDiff −6.3 / −5.6 against −6.6 / −5.4. The exceptions are AutoFragDiff (−3.3 / −3.9 here, +50.5 /
   +49.1 in the review), MolSnapper (−5.2 / −5.1 for the 73-pocket row, +2.9 / −2.7) and
   PMDM (−1.2 / −3.3 against −2.8 / −5.0). The review does not say whether its Vina values are
   scores or minimized scores; we show both.
5. **Not covered here.** DecompOpt is left out (see [Models](#models)).

Use the numbers in this repository for comparing models with each other under one fixed protocol,
not for checking the review's table.

## Models

| Model | Also in the review's benchmark |
|---|---|
| TargetDiff, DecompDiff, IPDiff, DiffSBDD, KGDiff, PMDM, MolSnapper, AutoFragDiff | yes |
| AR, Pocket2Mol, TAGMol, BindDM, AliDiff, SeFMol, PAFlow, PocketXMol, PocketVE, MolCRAFT, MolJO, ResGen | no |

Each model has up to 100 molecules per pocket. AR covers 97 pockets, DecompDiff 99 and ResGen 99
(`TIAM1_HUMAN_840_931_0_4gvd` is missing from its set). ResGen's set has 95 to 191 molecules per
pocket; we use the first 100.
PocketVE is our own follow-up method.

Three sets are the molecules the authors released for the CrossDocked2020 test set:

| Model | Source | Which set |
|---|---|---|
| DiffSBDD | [Zenodo 8239058](https://zenodo.org/records/8239058) (CC BY 4.0) | `crossdocked_fullatom_cond` |
| KGDiff | [Zenodo 8419944](https://zenodo.org/records/8419944) (CC BY 4.0) | `benchmark.zip`, `our_vina_score_docked.pt` |
| PMDM | [Zenodo 10630921](https://zenodo.org/records/10630921) (CC BY 4.0) | `Results.zip`, generated (not docked) SDF files |

We sampled MolSnapper ourselves with [the authors' code](https://github.com/oxpig/MolSnapper) (commit
`8b055ab`) and the weights in its repository: `scripts/sample.py` with `--num_pharma_atoms 20
--clash_rate 0.1`, batch size 64, seed 2023, 100 molecules per pocket. The authors' script samples 73 of
the 100 test pockets, listed in `data/crossdocked/filetered_uuid.json`:
[their paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12076506/) keeps the complexes whose native
ligand passes all PoseBusters tests and makes more than three hydrogen bonds. For `MolSnapper-100`
we sampled the other 27 with the same settings by listing them in that file; the pocket with the
largest native ligand (57 heavy atoms) ran out of GPU memory and was sampled with batch size 32.

We also sampled AutoFragDiff, with [the authors' code](https://github.com/keiserlab/autofragdiff)
(commit `84f0885`) and [released weights](https://drive.google.com/drive/folders/1DQwIfibHIoFPGJP6aHBGiYRp87bCZFA0):
100 attempts per pocket on 10 Å pockets, seeded by pocket index, with a copy of
`sample_crossdock_mols.py` fixed to run. Five large pockets did not fit in one batch of 100 and
were sampled in smaller batches. The scripts for both models are in [`sampling/`](sampling/).

The other sets are files that their authors or a benchmark released, or our own runs:

| Model | Source |
|---|---|
| TargetDiff | `targetdiff_vina_docked.pt` in the Google Drive folder linked from the [TargetDiff README](https://github.com/guanjq/targetdiff) |
| AliDiff | the sampling-results Google Drive folder linked from the [AliDiff README](https://github.com/MinkaiXu/AliDiff) |
| AR, Pocket2Mol, DecompDiff, IPDiff, BindDM, MolCRAFT, MolJO | `<model>_vina_docked_pose_checked.pt` in the sample folder of the [MolPilot](https://huggingface.co/GenSI/MolPilot) release ([Google Drive](https://drive.google.com/drive/folders/1A3Mthm9ksbfUnMCe5T2noGsiEV1RfChH)); MolJO's file is `moljo_vina_sa_...`. The IPDiff file is not the one in SeFMol's archive. |
| SeFMol, ResGen | `eval_results.tar.gz` of [SeFMol's Zenodo record](https://zenodo.org/records/17790890) (CC BY 4.0). The AR, Pocket2Mol and DecompDiff files in it are byte-identical to the MolPilot ones. |
| PAFlow | `PAFlow_results.pt`, the name of the file the [PAFlow README](https://github.com/CMACH508/PAFlow) points to; not yet compared with that copy |
| PocketXMol | sampled by us with the `sbdd_csd` configuration of the [authors' code](https://github.com/pengxingang/PocketXMol) and weights |
| TAGMol, PocketVE | our own methods |

The Google Drive files state no licence. Their repositories are MIT (TargetDiff, AliDiff), CC BY-NC-SA
(MolCRAFT, MolPilot), CC BY-NC (DecompDiff) or have none (BindDM, PAFlow). We redistribute all of
the samples on Hugging Face, see below; please check with the original authors before using them
for anything beyond benchmarking.

DecompOpt from the review is left out: we found no released samples, and generating them takes thousands of GPU-hours.

## Metrics

| Metric | Definition | Per-pocket value |
|---|---|---|
| Validity3D | all bond lengths and angles are likely under the reference, no internal clash, rings planar where expected | fraction of molecules |
| Strain energy | MMFF94s energy released when the ligand relaxes in vacuum (kcal/mol) | median |
| Clash-free | no steric clash between ligand and pocket heavy atoms | fraction of molecules |
| Centroid distance | distance from the native ligand's centroid (Å) | median |
| Diversity | 1 − Tanimoto similarity over unique molecules | mean |
| Vina score, Vina min | AutoDock Vina energy of the pose, and after local optimization (kcal/mol) | median |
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
- **Vina.** As in TargetDiff's code: hydrogens added to the molecule, the box is the molecule's
  extent plus 5 Å around its own centre, the receptor is the pocket's `.pdbqt` in the test set, the
  ligand is prepared with Meeko through Open Babel, and Vina 1.2 scores and then optimizes it. On
  TargetDiff's own molecules for pocket 0 our scores equal the ones it released (median difference
  0.00, correlation 0.99999 for the score; 0.03 and 0.9995 after optimization). Relaxed poses are
  scored the same way, with the hydrogens from the relaxation. Each model's value is the mean over
  pockets of the per-pocket median; the per-molecule values are in the `vina/` folder of the
  Hugging Face dataset.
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

None of these is redistributed here.

- **LigBoundConf, minimized** (`S2_LigBoundConf_minimized.sdf`, CC BY-NC 4.0):
  [supplement](https://pubs.acs.org/doi/suppl/10.1021/acs.jcim.0c01197/suppl_file/ci0c01197_si_002.zip)
  of [doi:10.1021/acs.jcim.0c01197](https://doi.org/10.1021/acs.jcim.0c01197).
  SHA-256 `15e8e4635525f3d9452292e86995d28f6c24eb50baad661eb4c2665274d00fe2`.
- **CrossDocked2020 test set**: the `test_set` folder distributed with
  [TargetDiff](https://github.com/guanjq/targetdiff), with the receptor and reference ligand of
  each pocket.
- **CrossDocked training ligands** (second reference only): `genbench3D/crossdocked_ligands_train.sdf`
  in `genbench3D_data.zip` of the
  [GenBench3D data release](https://figshare.com/articles/dataset/26139496).
  SHA-256 `811da850dafbbccebd5204bbe76b4cb48bf275fa5681b3d8b02f31f9613a7cc0`.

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

To add Vina, run `vina_score.py` on the evaluated folder in an environment that has RDKit, Open
Babel, Meeko (the version with `obutils`) and `vina` (our `targetdiff` environment; the GenBench3D one
has a newer Meeko). It reads the molecules and relaxed poses `evaluate.py` wrote, and takes about one
CPU-second per molecule.

```bash
python scripts/vina_score.py --samples data/samples/MyModel --evaluated outputs/MyModel \
    --test-set data/test_set --out outputs/vina/MyModel --workers 8
```

To add the CrossDocked-reference Validity3D, fit that reference once and rescore the evaluated
folder. Nothing is relaxed again. Fitting it took 78 minutes on a cluster node and writes
about 1 GB.

```bash
python scripts/build_reference.py --reference crossdocked_train \
    --sdf data/crossdocked_ligands_train.sdf --cache reference_cache_crossdocked
```

```bash
python scripts/rescore_validity.py --samples data/samples/MyModel --evaluated outputs/MyModel \
    --reference crossdocked_train --cache reference_cache_crossdocked \
    --out outputs/crossdocked_train/MyModel
```

On a Slurm cluster, evaluate every folder under `data/samples/` with one array task each:

```bash
mkdir -p outputs/logs
```

```bash
TEST_SET=data/test_set sbatch --array=0-$(( $(ls data/samples | wc -l) - 1 )) scripts/evaluate_array.sbatch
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
