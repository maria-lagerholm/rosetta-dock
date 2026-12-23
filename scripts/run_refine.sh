#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 8:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-4

source "$ROOT/rosetta/cluster/settings.sh"
cd "$RUN_FOLDER"
load_rosetta
mkdir -p poses scores

case "$SLURM_ARRAY_TASK_ID" in
    1) START=input/19_41_full.pdb; TAG=19_41_full ;;
    2) START=input/19_41_trim.pdb; TAG=19_41_trim ;;
    3) START=input/31_78_full.pdb; TAG=31_78_full ;;
    4) START=input/31_78_trim.pdb; TAG=31_78_trim ;;
esac

python scripts/refine.py "$START" "$TAG" 50
