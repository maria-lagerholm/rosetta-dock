#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-40

# The paths are absolute and every step is checked. The refinement job read
# $ROOT unset and all four tasks died in under a minute, and nothing in that
# script noticed.
set -eu

ROOT=/nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka
RANGE=14-219

if [ -z "${SLURM_ARRAY_TASK_ID:-}" ]; then
    echo "no SLURM_ARRAY_TASK_ID, submit this with sbatch" >&2
    exit 1
fi

cd "$ROOT/rosetta/run4"
source "$ROOT/rosetta-env/bin/activate"
python -c "import pyrosetta" || exit 1
mkdir -p poses scores
python scripts/dock.py "$SLURM_ARRAY_TASK_ID" 80 free "$RANGE"
