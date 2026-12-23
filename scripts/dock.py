import glob
import os
import sys

import pyrosetta
from pyrosetta.rosetta.basic.options import set_string_vector_option
from pyrosetta.rosetta.core.chemical import ChemicalManager, num_canonical_aas
from pyrosetta.rosetta.core.pose import DockingPartners
from pyrosetta.rosetta.core.scoring import ScoreType
from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover
from pyrosetta.rosetta.protocols.docking import DockingProtocol, DockingPrepackProtocol
from pyrosetta.rosetta.protocols.moves import MoverStatus
from pyrosetta.rosetta.protocols.simple_moves import MutateResidue, SwitchResidueTypeSetMover

MS_SUCCESS = MoverStatus.MS_SUCCESS
NUM_CANONICAL = int(num_canonical_aas)

TAG = sys.argv[1]
DECOYS = int(sys.argv[2])
REACH = 11.0

# Run 2 restrained DefA 95/150/152 to the exposed surface of PtkA. That surface
# is most of the protein, so the restraint was weak, and the three residues are
# known from mutagenesis to matter for binding, not to touch PtkA. Run 3 is the
# same job with no restraint in sampling or scoring, to see whether the same
# interfaces appear on their own.
#
# The mode is named, never defaulted. A missing argument used to mean restrained,
# so an unset MODE in the job script would have launched run 3 with the run 2
# restraints and the two runs would not have been comparable.
if len(sys.argv) < 5 or sys.argv[3] not in ("restrained", "free"):
    sys.exit("usage: dock.py <task> <decoys> <restrained|free> <first-last>. "
             "Name the mode and the PtkA range you mean to dock, there is no "
             "default for either. restrained is run 2, free is run 3.")
RESTRAINED = sys.argv[3] == "restrained"
EXPECT = sys.argv[4]

# -pH_mode is what makes HIS_P exist at all, but it also lets Rosetta repack
# protonation during the run, which turned HIS_P 132 into HIS_D in testing.
# Left off, the table falls back to the neutral form named in FALLBACK and the
# charge of HSP 132 is not represented. Turn it on only with the packer pinned.
PH_MODE = False
FALLBACK = {"HIS_P": "HIS_D"}
CST = "input/site_" + TAG + ".cst"

flags = "-ex1 -ex2aro -mute core.io basic -out:level 200"
flags = flags + " -no_optH true -keep_input_protonation_state"
if PH_MODE:
    flags = flags + " -pH_mode"
flags = flags + " -docking:randomize1 -docking:randomize2"

# A residue type has to exist in both sets. Without the centroid file the
# low resolution stage falls back to a generic pdb_OCS with no polymer
# connections, which breaks the peptide bonds either side of residue 90.
# Every full atom type must have a centroid partner, or the run silently
# rebuilds the defect this check exists to stop.
centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
for path in full:
    partner = path[:-len(".params")] + "_cen.params"
    if partner not in centroid:
        sys.exit("no centroid type for " + path + ". Rosetta would substitute a "
                 "generic type without polymer connections during the low "
                 "resolution stage and break the backbone. Build " + partner +
                 " with Step 6d and put it in input/.")
if full:
    flags = flags + " -extra_res_fa " + " ".join(full)
    flags = flags + " -extra_res_cen " + " ".join(centroid)

pyrosetta.init(flags)
print("extra residue types:", full, centroid, flush=True)


# InterchainPotential sizes its env and pair tables to the twenty canonical
# amino acids and indexes them by aa() without a bounds check, guarded only by
# is_protein(). A protein residue whose aa() is outside that range reads past
# the end of both arrays on every decoy. aa_unk is index 100.
def check_amino_acids(pose):
    for i in range(1, pose.total_residue() + 1):
        residue = pose.residue(i)
        if residue.is_protein() and int(residue.aa()) > NUM_CANONICAL:
            sys.exit("residue " + residue.name() + " at " + str(i) + " is protein with aa() " +
                     str(int(residue.aa())) + ", outside the " + str(NUM_CANONICAL) +
                     " the docking tables hold. Name a canonical AA in its centroid params.")

TYPES = ChemicalManager.get_instance().residue_type_set("fa_standard")
PARTNERS = DockingPartners.docking_partners_from_string("A_B")


def set_protonation(pose, path):
    """Put back the residue forms the molecular dynamics settled.

    Returns the pose indices that were set, so the packer can be told to leave
    them alone. Without that the docking packer picks its own tautomer and the
    table is overwritten.
    """
    fixed = []
    for line in open(path):
        line = line.split()
        if not line:
            continue
        number, chain, wanted = int(line[0]), line[1], line[2]
        if not TYPES.has_name(wanted) and wanted in FALLBACK:
            print("Rosetta has no", wanted, "here, using", FALLBACK[wanted],
                  "for residue", number, flush=True)
            wanted = FALLBACK[wanted]
        if not TYPES.has_name(wanted):
            sys.exit("Rosetta has no type " + wanted + " for residue " + str(number) +
                     ". Build it with Step 6b and put the params file in input/.")
        index = pose.pdb_info().pdb2pose(chain, number)
        if index == 0:
            sys.exit("residue " + str(number) + chain + " is not in the pose")
        fixed.append(index)
        if pose.residue(index).name() == wanted:
            continue
        mutate = MutateResidue()
        mutate.set_target(index)
        mutate.set_res_name(wanted)
        mutate.set_preserve_atom_coords(True)
        mutate.apply(pose)
        print("set", number, chain, "to", pose.residue(index).name(), flush=True)
    return fixed


def numbers(path):
    return [int(x) for x in open(path).read().split()]


def write_constraints(pose, path):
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
    with open(path, "w") as out:
        out.write("\n".join(lines) + "\n")


# input/complex.pdb is built by trim.py and is not read back anywhere else, so
# a run against the wrong construct would look exactly like a run against the
# right one. The range is named on the command line and checked here.
def check_construct(pose, expect):
    first, last = [int(x) for x in expect.split("-")]
    seen = []
    for i in range(1, pose.total_residue() + 1):
        if pose.pdb_info().chain(i) == "A":
            seen.append(pose.pdb_info().number(i))
    if not seen:
        sys.exit("no chain A in input/complex.pdb")
    if seen != list(range(first, last + 1)):
        sys.exit("chain A is " + str(min(seen)) + " to " + str(max(seen)) + " with " +
                 str(len(seen)) + " residues, and " + expect + " was named. Rebuild "
                 "input/complex.pdb with trim.py or correct the argument.")
    if not any(pose.pdb_info().chain(i) == "B" for i in range(1, pose.total_residue() + 1)):
        sys.exit("no chain B in input/complex.pdb")
    print("chain A", expect, len(seen), "residues, chain B",
          start.total_residue() - len(seen), "residues", flush=True)


start = pyrosetta.pose_from_pdb("input/complex.pdb")
print("pose", start.total_residue(), "residues", flush=True)
check_construct(start, EXPECT)

if os.path.exists("input/protonation.tsv"):
    set_protonation(start, "input/protonation.tsv")

if RESTRAINED:
    write_constraints(start, CST)
    files = pyrosetta.rosetta.utility.vector1_std_string()
    files.append(CST)
    set_string_vector_option("constraints:cst_file", files)
    set_string_vector_option("constraints:cst_fa_file", files)
else:
    print("unrestrained run, no constraint file written", flush=True)

# The check needs a centroid pose, but the round trip used to be applied to
# start itself. Centroid has no side chains, so coming back rebuilt every side
# chain at a default rotamer and the prepack packer then settled Lysine 59 at
# 1.92 A from Aspartate 161 OD1, against 3.34 A in the input. Measured in
# rosetta/clash on the cluster: input 3.34, after the round trip 9.00, after
# prepack 1.92. Checking a clone leaves start at 3.51 A after prepack.
probe = start.clone()
SwitchResidueTypeSetMover("centroid").apply(probe)
check_amino_acids(probe)

prepack = DockingPrepackProtocol()
prepack.set_partners(PARTNERS)
prepack.apply(start)

analyzer = InterfaceAnalyzerMover(1)
analyzer.set_pack_separated(True)

score = pyrosetta.create_score_function("ref2015")
if RESTRAINED:
    score.set_weight(ScoreType.atom_pair_constraint, 1.0)

rows = []
rejected = 0

for i in range(DECOYS):
    pose = start.clone()

    docking = DockingProtocol()
    docking.set_partners(PARTNERS)
    docking.set_inner_cycles(50)
    docking.set_use_constraints(RESTRAINED)
    docking.set_cst_weight(1.0 if RESTRAINED else 0.0)
    docking.apply(pose)

    # A decoy that fails the low resolution filter comes back in centroid mode.
    # Rosetta discards such a pose, so it is counted and skipped, not scored.
    # DockingProtocol can also fail after full atom refinement, which
    # is_fullatom alone does not catch, so the move status is read too.
    status = docking.get_last_move_status()
    if not pose.is_fullatom() or status != MS_SUCCESS:
        rejected = rejected + 1
        print(TAG, i, "rejected,", "centroid" if not pose.is_fullatom() else status, flush=True)
        continue

    for line in open("input/protonation.tsv"):
        line = line.split()
        index = pose.pdb_info().pdb2pose(line[1], int(line[0]))
        if index and pose.residue(index).name() != line[2]:
            print("  note:", line[0], "is", pose.residue(index).name(),
                  "not", line[2], flush=True)

    analyzer.apply(pose)
    name = "poses/" + TAG + "_" + str(i) + ".pdb"
    pose.dump_pdb(name)

    total = score(pose)
    cst = pose.energies().total_energies()[ScoreType.atom_pair_constraint]
    rows.append([name, total, analyzer.get_interface_dG(), analyzer.get_interface_delta_sasa(), cst])
    print(name, "done, constraint energy", round(cst, 2), flush=True)

print(TAG, "kept", len(rows), "of", DECOYS, "decoys,", rejected, "rejected", flush=True)

with open("scores/" + TAG + ".tsv", "w") as out:
    for row in rows:
        out.write("\t".join([row[0]] + [str(round(x, 3)) for x in row[1:]]) + "\n")
