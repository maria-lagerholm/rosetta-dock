import glob
import sys

import pyrosetta
from pyrosetta.rosetta.protocols.docking import DockingProtocol, DockingPrepackProtocol
from pyrosetta.rosetta.protocols.constraint_movers import ConstraintSetMover
from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover

TAG = sys.argv[1]
DECOYS = int(sys.argv[2])

flags = "-ex1 -ex2aro -mute core.io basic -constraints:cst_file input/site.cst"
flags = flags + " -constraints:cst_fa_file input/site.cst -out:level 200"

params = sorted(glob.glob("input/*.params"))
if params:
    flags = flags + " -extra_res_fa " + " ".join(params)
    print("extra residue types:", params, flush=True)

pyrosetta.init(flags)

start = pyrosetta.pose_from_pdb("input/complex.pdb")

prepack = DockingPrepackProtocol()
prepack.set_partners("A_B")
prepack.apply(start)

constraints = ConstraintSetMover()
constraints.constraint_file("input/site.cst")

analyzer = InterfaceAnalyzerMover(1)
analyzer.set_pack_separated(True)

score = pyrosetta.create_score_function("ref2015")
score.set_weight(pyrosetta.rosetta.core.scoring.ScoreType.atom_pair_constraint, 1.0)
rows = []

for i in range(DECOYS):
    pose = start.clone()
    constraints.apply(pose)
    docking = DockingProtocol()
    docking.set_partners("A_B")
    docking.set_lowres_inner_cycles(50)
    docking.set_randomize1(True)
    docking.set_randomize2(True)
    docking.apply(pose)

    analyzer.apply(pose)
    name = "poses/" + TAG + "_" + str(i) + ".pdb"
    pose.dump_pdb(name)
    total = score(pose)
    cst = pose.energies().total_energies()[pyrosetta.rosetta.core.scoring.ScoreType.atom_pair_constraint]
    rows.append([name, total, analyzer.get_interface_dG(), analyzer.get_interface_delta_sasa(), cst])
    print(name, "done, constraint energy", round(cst, 2), flush=True)

with open("scores/" + TAG + ".tsv", "w") as out:
    for row in rows:
        out.write(row[0] + "\t" + "\t".join(str(round(x, 3)) for x in row[1:]) + "\n")
