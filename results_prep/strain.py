import glob

import pyrosetta
from pyrosetta.rosetta.core.scoring import ScoreType

centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
flags = "-mute core.io basic -out:level 200 -no_optH true -keep_input_protonation_state"
flags = flags + " -extra_res_fa " + " ".join(full) + " -extra_res_cen " + " ".join(centroid)
pyrosetta.init(flags)

score = pyrosetta.create_score_function("ref2015")
pose = pyrosetta.pose_from_pdb("input/complex.pdb")
score(pose)
rows = []
for i in range(1, pose.total_residue() + 1):
    rows.append((pose.energies().residue_total_energies(i)[ScoreType.fa_rep],
                 pose.pdb_info().chain(i), pose.pdb_info().number(i), pose.residue(i).name()))
rows.sort(reverse=True)
print("total fa_rep %.0f" % pose.energies().total_energies()[ScoreType.fa_rep])
print("residues above 100 REU:", sum(1 for r in rows if r[0] > 100))
for r in rows[:25]:
    print("%9.1f %s%d %s" % r)
