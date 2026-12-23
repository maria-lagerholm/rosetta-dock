import glob
import sys

import pyrosetta
from pyrosetta.rosetta.core.chemical import ChemicalManager
from pyrosetta.rosetta.core.pose import DockingPartners
from pyrosetta.rosetta.protocols.docking import DockingPrepackProtocol
from pyrosetta.rosetta.protocols.simple_moves import MutateResidue, SwitchResidueTypeSetMover

PAIRS = [(59, "NZ", 161, "OD1"), (59, "CE", 162, "O"), (59, "NZ", 162, "O")]

centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
flags = "-ex1 -ex2aro -mute core.io basic -out:level 200"
flags = flags + " -no_optH true -keep_input_protonation_state"
flags = flags + " -extra_res_fa " + " ".join(full)
flags = flags + " -extra_res_cen " + " ".join(centroid)
pyrosetta.init(flags)

TYPES = ChemicalManager.get_instance().residue_type_set("fa_standard")
FALLBACK = {"HIS_P": "HIS_D"}


def report(pose, label):
    out = []
    for a, an, b, bn in PAIRS:
        i = pose.pdb_info().pdb2pose("A", a)
        j = pose.pdb_info().pdb2pose("A", b)
        d = (pose.residue(i).xyz(an) - pose.residue(j).xyz(bn)).norm()
        out.append("%d%s-%d%s %.2f" % (a, an, b, bn, d))
    print("%-28s %s" % (label, "  ".join(out)), flush=True)


pose = pyrosetta.pose_from_pdb("input/complex.pdb")
report(pose, "loaded")

for line in open("input/protonation.tsv"):
    line = line.split()
    if not line:
        continue
    number, chain, wanted = int(line[0]), line[1], line[2]
    if not TYPES.has_name(wanted) and wanted in FALLBACK:
        wanted = FALLBACK[wanted]
    index = pose.pdb_info().pdb2pose(chain, number)
    if pose.residue(index).name() == wanted:
        continue
    m = MutateResidue()
    m.set_target(index)
    m.set_res_name(wanted)
    m.set_preserve_atom_coords(True)
    m.apply(pose)
report(pose, "after protonation")

SwitchResidueTypeSetMover("centroid").apply(pose)
SwitchResidueTypeSetMover("fa_standard").apply(pose)
report(pose, "after centroid round trip")

prepack = DockingPrepackProtocol()
prepack.set_partners(DockingPartners.docking_partners_from_string("A_B"))
prepack.apply(pose)
report(pose, "after prepack")
pose.dump_pdb("clash_trace.pdb")
