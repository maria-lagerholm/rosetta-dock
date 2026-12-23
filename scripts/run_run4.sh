#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-40

# The paths are absolute. The refinement job read them from an unset $ROOT and
# all four tasks died in under a minute.
ROOT=/nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka
cd "$ROOT/rosetta/run4" || exit 1
source "$ROOT/rosetta-env/bin/activate"
mkdir -p poses scores
python scripts/dock.py "$SLURM_ARRAY_TASK_ID" 80 free
