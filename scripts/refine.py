import glob
import sys

import pyrosetta
from pyrosetta.rosetta.core.pose import DockingPartners
from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover
from pyrosetta.rosetta.protocols.docking import DockingProtocol
from pyrosetta.rosetta.protocols.moves import MoverStatus

MS_SUCCESS = MoverStatus.MS_SUCCESS

START = sys.argv[1]
TAG = sys.argv[2]
DECOYS = int(sys.argv[3])

# Local refinement only. The pose comes in already docked, so there is no
# randomization and no low resolution stage, and no restraint of any kind.
flags = "-ex1 -ex2aro -mute core.io basic -out:level 200"
flags = flags + " -no_optH true -keep_input_protonation_state"

centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
for path in full:
    partner = path[:-len(".params")] + "_cen.params"
    if partner not in centroid:
        sys.exit("no centroid type for " + path)
if full:
    flags = flags + " -extra_res_fa " + " ".join(full)
    flags = flags + " -extra_res_cen " + " ".join(centroid)

pyrosetta.init(flags)

PARTNERS = DockingPartners.docking_partners_from_string("A_B")

start = pyrosetta.pose_from_pdb(START)
print("pose", start.total_residue(), "residues", flush=True)

analyzer = InterfaceAnalyzerMover(1)
analyzer.set_pack_separated(True)
score = pyrosetta.create_score_function("ref2015")

rows = []
for i in range(DECOYS):
    pose = start.clone()

    docking = DockingProtocol()
    docking.set_partners(PARTNERS)
    docking.set_docking_local_refine(True)
    docking.apply(pose)

    if not pose.is_fullatom() or docking.get_last_move_status() != MS_SUCCESS:
        print(TAG, i, "rejected", flush=True)
        continue

    analyzer.apply(pose)
    name = "poses/" + TAG + "_" + str(i) + ".pdb"
    pose.dump_pdb(name)
    rows.append([name, score(pose), analyzer.get_interface_dG(),
                 analyzer.get_interface_delta_sasa(), 0.0])
    print(name, "done", flush=True)

with open("scores/" + TAG + ".tsv", "w") as out:
    for row in rows:
        out.write("\t".join([row[0]] + [str(round(x, 3)) for x in row[1:]]) + "\n")
