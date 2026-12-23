import glob
import sys

import pyrosetta
from pyrosetta.rosetta.core.chemical import ChemicalManager
from pyrosetta.rosetta.core.pose import DockingPartners
from pyrosetta.rosetta.core.scoring import ScoreType
from pyrosetta.rosetta.protocols.docking import DockingPrepackProtocol
from pyrosetta.rosetta.protocols.simple_moves import MutateResidue, SwitchResidueTypeSetMover

USE_INPUT_SC = sys.argv[1] == "yes"
PAIRS = [(59, "NZ", 161, "OD1"), (59, "CE", 162, "O")]

centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
flags = "-ex1 -ex2aro -mute core.io basic -out:level 200"
flags = flags + " -no_optH true -keep_input_protonation_state"
if USE_INPUT_SC:
    flags = flags + " -use_input_sc"
flags = flags + " -extra_res_fa " + " ".join(full)
flags = flags + " -extra_res_cen " + " ".join(centroid)
pyrosetta.init(flags)

TYPES = ChemicalManager.get_instance().residue_type_set("fa_standard")
FALLBACK = {"HIS_P": "HIS_D"}
score = pyrosetta.create_score_function("ref2015")


def report(pose, label):
    out = []
    for a, an, b, bn in PAIRS:
        i = pose.pdb_info().pdb2pose("A", a)
        j = pose.pdb_info().pdb2pose("A", b)
        out.append("%d%s-%d%s %.2f" % (a, an, b, bn, (pose.residue(i).xyz(an) - pose.residue(j).xyz(bn)).norm()))
    score(pose)
    rep = pose.energies().total_energies()[ScoreType.fa_rep]
    i = pose.pdb_info().pdb2pose("A", 59)
    k59 = pose.energies().residue_total_energies(i)[ScoreType.fa_rep]
    print("%-22s %s  fa_rep total %.1f  Lys59 %.1f" % (label, "  ".join(out), rep, k59), flush=True)


pose = pyrosetta.pose_from_pdb("input/complex.pdb")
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
report(pose, "input")

probe = pose.clone()
SwitchResidueTypeSetMover("centroid").apply(probe)
report(pose, "after clone check")

prepack = DockingPrepackProtocol()
prepack.set_partners(DockingPartners.docking_partners_from_string("A_B"))
prepack.apply(pose)
report(pose, "after prepack")
pose.dump_pdb("clone_" + sys.argv[1] + ".pdb")
