# Sampling scripts

How the molecules of the two models we sampled ourselves were generated. The other sample sets are
the authors' own releases or came from elsewhere (see the main README). Paths are given through
environment variables, so nothing here depends on our cluster.

## MolSnapper

[Authors' code](https://github.com/oxpig/MolSnapper), commit `8b055ab`, with the weights in its
repository (`ckpt/MolDiff.pt`, `ckpt/bondpred.pt`). Run it in an environment that meets the
requirements in its README, on one GPU.

The authors' `scripts/sample.py` only samples the 73 pockets listed in `data/crossdocked/filetered_uuid.json`
(their paper keeps complexes whose native ligand passes PoseBusters and makes more than three
hydrogen bonds). `make_pocket_dir.py` builds a pocket folder with the other 27, or with any list of
uuids. A uuid is the line number (from 0) in `config/crossdocked_test_ligands.txt`.

```bash
python sampling/molsnapper/make_pocket_dir.py --molsnapper $MOLSNAPPER_DIR --out runs/rest   # the other 27
MOLSNAPPER_DIR=... sampling/molsnapper/run.sh $MOLSNAPPER_DIR/data/crossdocked runs/out73     # the authors' 73
MOLSNAPPER_DIR=... sampling/molsnapper/run.sh runs/rest runs/out27
```

`run.sh` uses `--num_pharma_atoms 20 --clash_rate 0.1`, batch size 64 (a third argument changes it)
and the settings in `config_n100.yml` (seed 2023, 100 molecules per pocket). Each run needs its own
pocket folder, because `sample.py` rewrites `test_full.pt` there. The pocket with the 57-atom native
ligand (uuid 48) ran out of memory at batch size 64 on a 40 GB GPU; we sampled it with 32.

Convert the output for the evaluation (give every run folder; `--table` is the `test_table.csv` of
any pocket folder):

```bash
python sampling/convert_molsnapper.py --table $MOLSNAPPER_DIR/data/crossdocked/test_table.csv \
    --out data/samples/MolSnapper-100 runs/out73 runs/out27
```

For the 73-pocket row, pass only `runs/out73`.

## AutoFragDiff

[Authors' code](https://github.com/keiserlab/autofragdiff), commit `84f0885`, with the
[released weights](https://drive.google.com/drive/folders/1DQwIfibHIoFPGJP6aHBGiYRp87bCZFA0)
(`anchor-model.ckpt`, `pocket-gvp.ckpt`). The data folder is CrossDocked2020 as prepared for
Pocket2Mol: `split_by_name.pt` and `crossdocked_pocket10/`. [`reduce`](https://github.com/rlabduke/reduce)
must be on `PATH`.

`sampling/autofragdiff/sample.py` is the authors' `sample_crossdock_mols.py` with these changes:

- it failed as released, so two unused imports that fail (`run_fpocket`, `extract_values`) are
  removed and the name clash around `prot_mol_lj_rm` is fixed; it also stops if `reduce` adds no
  hydrogens to the receptor;
- `--indices` picks the pockets, and each pocket is seeded with its index;
- `.claim` files let several processes share one results folder;
- a pocket is sampled in chunks (about 44,000 atoms per batch) because `torch.nonzero` fails on
  larger dense adjacency matrices, and the batch is halved when the GPU runs out of memory;
- `AFD_MEM_FRACTION` caps the share of GPU memory the process may take.

```bash
AFD_DIR=... AFD_DATA=... AFD_CKPT=... sampling/autofragdiff/run.sh 100 n100 $(seq 0 99)
python sampling/convert_autofragdiff.py --out data/samples/AutoFragDiff sampling/autofragdiff/results/n100
```

Five large pockets (indices 22, 60, 70, 72, 81) were sampled
in smaller batches by the chunking above. Note that the script takes molecule sizes from the space
around the native ligand and starts from a pocket atom next to it.
