import sys

import pyrosetta
from pyrosetta.rosetta.core.kinematics import MoveMap
from pyrosetta.rosetta.core.pack.task import TaskFactory
from pyrosetta.rosetta.protocols.minimization_packing import MinMover, PackRotamersMover

SOURCE = sys.argv[1]
TARGET = sys.argv[2]
REACH = 8.0

pyrosetta.init("-mute core.io basic -out:level 200 -no_optH true "
               "-keep_input_protonation_state "
               "-extra_res_fa ADP.params -extra_res_cen ADP_cen.params")

pose = pyrosetta.pose_from_pdb(SOURCE)

magnesium = 0
for i in range(1, pose.total_residue() + 1):
    if pose.residue(i).name3().strip() == "MG":
        magnesium = i
if not magnesium:
    sys.exit("no magnesium in " + SOURCE)
metal = pose.residue(magnesium).xyz(1)


def gap(pose):
    index = pose.pdb_info().pdb2pose("A", 59)
    return (pose.residue(index).xyz("NZ") - pose.residue(magnesium).xyz(1)).length()


print("before, MG to LYS59 NZ %.2f" % gap(pose))

# Only side chains near the metal move. The backbone and the cofactors are
# held, so the fix cannot quietly rebuild the model around the clash.
near = []
for i in range(1, pose.total_residue() + 1):
    if i == magnesium:
        continue
    close = False
    for j in range(1, pose.residue(i).natoms() + 1):
        if (pose.residue(i).xyz(j) - metal).length() <= REACH:
            close = True
            break
    if close:
        near.append(i)
print("side chains repacked", len(near))

factory = TaskFactory()
task = factory.create_task_and_apply_taskoperations(pose)
task.restrict_to_repacking()
for i in range(1, pose.total_residue() + 1):
    if i not in near:
        task.nonconst_residue_task(i).prevent_repacking()

score = pyrosetta.create_score_function("ref2015")
PackRotamersMover(score, task).apply(pose)

moves = MoveMap()
moves.set_bb(False)
moves.set_chi(False)
moves.set_jump(False)
for i in near:
    moves.set_chi(i, True)
MinMover(moves, score, "lbfgs_armijo_nonmonotone", 0.01, True).apply(pose)
print("after repacking, MG to LYS59 NZ %.2f" % gap(pose))

# Repacking alone leaves a lysine hydrogen on the metal, because the lysine
# cannot get out of the way while the magnesium stays where the template put
# it. The metal is let go next, with the ADP and the backbone still held.
jump = pose.fold_tree().get_jump_that_builds_residue(magnesium)
moves.set_jump(jump, True)
MinMover(moves, score, "lbfgs_armijo_nonmonotone", 0.01, True).apply(pose)

print("after,  MG to LYS59 NZ %.2f" % gap(pose))
pose.dump_pdb(TARGET)
