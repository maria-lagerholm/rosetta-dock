#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-40

# Tasks 1 to 20 restrain the DefA tail to the basic patch. Tasks 21 to 40
# restrain it to PtkA 34 to 45, the most exposed surface of the same size that
# is not the patch, so the two differ only in where the tail is held.
set -eu

ROOT=/nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka
RANGE=14-219

if [ -z "${SLURM_ARRAY_TASK_ID:-}" ]; then
    echo "no SLURM_ARRAY_TASK_ID, submit this with sbatch" >&2
    exit 1
fi

if [ "$SLURM_ARRAY_TASK_ID" -le 20 ]; then
    SITE=patch
    TASK="$SLURM_ARRAY_TASK_ID"
else
    SITE=control
    TASK=$((SLURM_ARRAY_TASK_ID - 20))
fi

cd "$ROOT/rosetta/run5_$SITE"
source "$ROOT/rosetta-env/bin/activate"
python -c "import pyrosetta" || exit 1
mkdir -p poses scores
python scripts/dock.py "$TASK" 80 restrained "$RANGE"
