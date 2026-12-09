#!/bin/bash
# One array task per model folder under $SAMPLES. Submit from the repository root:
#
#   TEST_SET=/path/to/test_set sbatch --array=0-<number of folders - 1> scripts/evaluate_array.sbatch
#
# Optional: PYTHON, GENBENCH3D_DIR, SAMPLES (default data/samples), OUT (default outputs).
# Resubmitting the same array resumes unfinished pockets.
#SBATCH --job-name=sbdd3d_eval
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=outputs/logs/%x_%A_%a.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

SAMPLES=${SAMPLES:-data/samples}
OUT=${OUT:-outputs}
mapfile -t models < <(ls "$SAMPLES" | LC_ALL=C sort)
model=${models[${SLURM_ARRAY_TASK_ID:?}]}
echo "model $model on $(hostname)"

exec "${PYTHON:-python}" -B -u scripts/evaluate.py \
    --samples "$SAMPLES/$model" --test-set "${TEST_SET:?set TEST_SET}" \
    --out "$OUT/$model" --workers "$SLURM_CPUS_PER_TASK"
