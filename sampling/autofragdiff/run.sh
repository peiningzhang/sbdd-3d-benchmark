#!/bin/bash
# Sample AutoFragDiff on CrossDocked2020 test pockets.
#
#   AFD_DIR=<autofragdiff checkout> AFD_DATA=<data folder> AFD_CKPT=<checkpoint folder> \
#       sampling/autofragdiff/run.sh 100 n100 0 1 2 ...      # <samples per pocket> <name> <pocket indices>
#
# AFD_DATA holds split_by_name.pt and crossdocked_pocket10/ (CrossDocked2020 as prepared for
# Pocket2Mol). AFD_CKPT holds anchor-model.ckpt and pocket-gvp.ckpt from the authors' release.
# `reduce` must be on PATH (it adds hydrogens to the receptor). Results go to
# $AFD_RESULTS/<name>/pocket_<index>_mols.sdf (default AFD_RESULTS=sampling/autofragdiff/results).
# Several copies can share one results folder: each pocket is claimed by one of them. After a
# crash, delete the pocket_<index>.claim files that have no _mols.sdf next to them. Set
# AFD_MEM_FRACTION (for example 0.75) to cap the GPU memory share on a shared GPU.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
n=$1; name=$2; shift 2
cd "${AFD_DIR:?set AFD_DIR to the autofragdiff checkout (commit 84f0885)}"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$PWD OMP_NUM_THREADS=4
exec "${PYTHON:-python}" -u "$HERE/sample.py" \
    --data-path "${AFD_DATA:?set AFD_DATA}" --results-path "${AFD_RESULTS:-$HERE/results}" --exp-name "$name" \
    --anchor-model "${AFD_CKPT:?set AFD_CKPT}/anchor-model.ckpt" --diff-model "$AFD_CKPT/pocket-gvp.ckpt" \
    --n-samples "$n" --indices "$@"
