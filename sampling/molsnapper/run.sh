#!/bin/bash
# Sample MolSnapper (MolDiff conditioned on pharmacophores) with the settings used here.
#
#   MOLSNAPPER_DIR=<molsnapper checkout> sampling/molsnapper/run.sh <pocket folder> <output folder> [batch size]
#
# The pocket folder comes from make_pocket_dir.py (or is data/crossdocked in the checkout, which
# samples the authors' 73 pockets). The checkout's scripts/sample.py rewrites test_full.pt in the
# pocket folder, so give every run its own folder. Output: <output folder>/<run>_SDF/<uuid>/<i>_shifted.sdf.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
pockets=$(realpath "$1"); out=$(realpath -m "$2"); batch=${3:-64}
cd "${MOLSNAPPER_DIR:?set MOLSNAPPER_DIR to the MolSnapper checkout (commit 8b055ab)}"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$PWD OMP_NUM_THREADS=4
exec "${PYTHON:-python}" -u scripts/sample.py --pocket_dir "$pockets" --config "$HERE/config_n100.yml" \
    --outdir "$out" --batch_size "$batch" --num_pharma_atoms 20 --clash_rate 0.1
