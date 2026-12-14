#!/bin/bash
# One array task per model folder under $SAMPLES, after evaluate_array.sbatch has finished:
#
#   TEST_SET=/path/to/test_set PYTHON=/path/to/env/bin/python \
#       sbatch --array=0-<number of folders - 1> scripts/vina_array.sbatch
#
# PYTHON needs RDKit, Open Babel, Meeko (the version with obutils) and vina; the GenBench3D
# environment does not have the right Meeko. Optional: SAMPLES (default data/samples),
# EVALUATED (default outputs), OUT (default outputs/vina). Resubmitting resumes.
#SBATCH --job-name=sbdd3d_vina
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --output=outputs/logs/%x_%A_%a.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

SAMPLES=${SAMPLES:-data/samples}
EVALUATED=${EVALUATED:-outputs}
OUT=${OUT:-outputs/vina}
mapfile -t models < <(ls "$SAMPLES" | LC_ALL=C sort)
model=${models[${SLURM_ARRAY_TASK_ID:?}]}
echo "model $model on $(hostname)"

exec "${PYTHON:-python}" -B -u scripts/vina_score.py \
    --samples "$SAMPLES/$model" --evaluated "$EVALUATED/$model" --test-set "${TEST_SET:?set TEST_SET}" \
    --out "$OUT/$model" --workers "$SLURM_CPUS_PER_TASK"
