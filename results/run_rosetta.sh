#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH -J rosetta_run2
#SBATCH --array=1-40
source /nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka/rosetta/cluster/settings.sh
cd /nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka/rosetta/run2
load_rosetta
python scripts/dock.py $SLURM_ARRAY_TASK_ID 80
