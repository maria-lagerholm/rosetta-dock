#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-40

if [ "$MODE" != "restrained" ] && [ "$MODE" != "free" ]; then
    echo "set MODE to restrained or free before submitting, there is no default" >&2
    exit 1
fi

source /nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka/rosetta/cluster/settings.sh
cd $RUN_FOLDER
load_rosetta
mkdir -p poses scores
python scripts/dock.py "$SLURM_ARRAY_TASK_ID" 80 "$MODE"
