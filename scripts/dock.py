import glob
import os
import sys

import pyrosetta
from pyrosetta.rosetta.core.chemical import ChemicalManager
from pyrosetta.rosetta.basic.options import set_file_option
from pyrosetta.rosetta.core.pose import DockingPartners
from pyrosetta.rosetta.core.scoring import ScoreType
from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover
from pyrosetta.rosetta.protocols.docking import DockingProtocol, DockingPrepackProtocol
from pyrosetta.rosetta.protocols.simple_moves import MutateResidue

TAG = sys.argv[1]
DECOYS = int(sys.argv[2])
REACH = 11.0

flags = "-ex1 -ex2aro -mute core.io basic -out:level 200"
flags = flags + " -no_optH true -keep_input_protonation_state -pH_mode"
flags = flags + " -docking:randomize1 -docking:randomize2"

params = sorted(glob.glob("input/*.params"))
if params:
    flags = flags + " -extra_res_fa " + " ".join(params)

pyrosetta.init(flags)
print("extra residue types:", params, flush=True)

TYPES = ChemicalManager.get_instance().residue_type_set("fa_standard")
PARTNERS = DockingPartners.docking_partners_from_string("A_B")


def set_protonation(pose, path):
    """Put back the residue forms the molecular dynamics settled."""
    for line in open(path):
        line = line.split()
        if not line:
            continue
        number, chain, wanted = int(line[0]), line[1], line[2]
        if not TYPES.has_name(wanted):
            sys.exit("Rosetta has no type " + wanted + " for residue " + str(number) +
                     ". Build it with Step 6b and put the params file in input/.")
        index = pose.pdb_info().pdb2pose(chain, number)
        if index == 0:
            sys.exit("residue " + str(number) + chain + " is not in the pose")
        if pose.residue(index).name() == wanted:
            continue
        mutate = MutateResidue()
        mutate.set_target(index)
        mutate.set_res_name(wanted)
        mutate.set_preserve_atom_coords(True)
        mutate.apply(pose)
        print("set", number, chain, "to", pose.residue(index).name(), flush=True)


def numbers(path):
    return [int(x) for x in open(path).read().split()]


def write_constraints(pose, path):
    """One ambiguous block per DefA residue, over the trusted PtkA surface.

    The file numbers residues by their place in the pose, so pdb2pose does the
    translation here and a number that is not in the structure stops the run.
    """
    active = numbers("input/defa_active.txt")
    passive = numbers("input/ptka_passive.txt")
    lines = []
    for residue in active:
        here = pose.pdb_info().pdb2pose("B", residue)
        if here == 0:
            sys.exit("DefA residue " + str(residue) + " is not in the pose")
        block = ["AmbiguousConstraint"]
        for other in passive:
            there = pose.pdb_info().pdb2pose("A", other)
            if there == 0:
                continue
            block.append("AtomPair CA " + str(here) + " CA " + str(there) +
                         " FLAT_HARMONIC 0.0 1.0 " + str(REACH))
        block.append("END_AmbiguousConstraint")
        print("DefA", residue, "constrained to", len(block) - 2, "PtkA residues", flush=True)
        lines.extend(block)
    open(path, "w").write("\n".join(lines) + "\n")


start = pyrosetta.pose_from_pdb("input/complex.pdb")
print("pose", start.total_residue(), "residues", flush=True)

if os.path.exists("input/protonation.tsv"):
    set_protonation(start, "input/protonation.tsv")

CST = "input/site.cst"
write_constraints(start, CST)
set_file_option("constraints:cst_file", CST)
set_file_option("constraints:cst_fa_file", CST)

prepack = DockingPrepackProtocol()
prepack.set_partners(PARTNERS)
prepack.apply(start)

analyzer = InterfaceAnalyzerMover(1)
analyzer.set_pack_separated(True)

score = pyrosetta.create_score_function("ref2015")
score.set_weight(ScoreType.atom_pair_constraint, 1.0)

rows = []

for i in range(DECOYS):
    pose = start.clone()

    docking = DockingProtocol()
    docking.set_partners(PARTNERS)
    docking.set_inner_cycles(50)
    docking.set_use_constraints(True)
    docking.set_cst_weight(1.0)
    docking.apply(pose)

    analyzer.apply(pose)
    name = "poses/" + TAG + "_" + str(i) + ".pdb"
    pose.dump_pdb(name)

    total = score(pose)
    cst = pose.energies().total_energies()[ScoreType.atom_pair_constraint]
    rows.append([name, total, analyzer.get_interface_dG(), analyzer.get_interface_delta_sasa(), cst])
    print(name, "done, constraint energy", round(cst, 2), flush=True)

with open("scores/" + TAG + ".tsv", "w") as out:
    for row in rows:
        out.write(row[0] + "\t" + "\t".join(str(round(x, 3)) for x in row[1:]) + "\n")
