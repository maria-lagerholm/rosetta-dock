#!/bin/bash
#SBATCH -p cpu
#SBATCH -t 12:00:00
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --array=1-80

# Four arms of twenty tasks. The DefA tail 156 to 160 is held to one PtkA
# surface in each. The residue lists are written here and checked against the
# files on disk before any docking, because both arms run the same command in
# different directories and a swapped or stale file would silently invalidate
# the comparison.
set -eu

ROOT=/nobackup/proj/disk/bykinase-peptides/personal/marlag/defa-ptka
RANGE=14-219
ACTIVE="156 157 158 159 160"

if [ -z "${SLURM_ARRAY_TASK_ID:-}" ]; then
    echo "no SLURM_ARRAY_TASK_ID, submit this with sbatch" >&2
    exit 1
fi

ARM=$(( (SLURM_ARRAY_TASK_ID - 1) / 20 ))
TASK=$(( (SLURM_ARRAY_TASK_ID - 1) % 20 + 1 ))

case "$ARM" in
    0) SITE=patch;   EXPECT="187 188 189 190 191 192 214 215 216 217 218 219" ;;
    1) SITE=c1;      EXPECT="106 107 108 109 110 111 130 131 132 133 134 135" ;;
    2) SITE=c2;      EXPECT="39 40 41 42 43 44 203 204 205 206 207 208" ;;
    3) SITE=c3;      EXPECT="94 95 96 97 98 99 110 111 112 113 114 115" ;;
    *) echo "task $SLURM_ARRAY_TASK_ID is outside the four arms" >&2; exit 1 ;;
esac

cd "$ROOT/rosetta/run5_$SITE"

HAVE=$(tr '\n' ' ' < input/ptka_passive.txt | sed 's/  */ /g; s/ $//')
if [ "$HAVE" != "$EXPECT" ]; then
    echo "$SITE holds PtkA [$HAVE] and the arm is defined as [$EXPECT]" >&2
    exit 1
fi
HAVE=$(tr '\n' ' ' < input/defa_active.txt | sed 's/  */ /g; s/ $//')
if [ "$HAVE" != "$ACTIVE" ]; then
    echo "$SITE holds DefA [$HAVE] and every arm holds [$ACTIVE]" >&2
    exit 1
fi

source "$ROOT/rosetta-env/bin/activate"
python -c "import pyrosetta" || exit 1
mkdir -p poses scores
python scripts/dock.py "$TASK" 80 restrained "$RANGE"
