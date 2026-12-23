import glob
import sys

import pyrosetta
from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover

centroid = sorted(glob.glob("input/*_cen.params"))
full = [p for p in sorted(glob.glob("input/*.params")) if p not in centroid]
flags = "-mute core.io basic -out:level 200 -no_optH true -keep_input_protonation_state"
flags = flags + " -extra_res_fa " + " ".join(full) + " -extra_res_cen " + " ".join(centroid)
pyrosetta.init(flags)

analyzer = InterfaceAnalyzerMover(1)
analyzer.set_pack_separated(True)

print("construct\tpose\tdG\tdSASA")
for name in sys.argv[1:]:
    for label in ["full", "tail", "ends"]:
        pose = pyrosetta.pose_from_pdb("input/" + name + "_" + label + ".pdb")
        analyzer.apply(pose)
        print("%s\t%s\t%.2f\t%.1f" % (label, name, analyzer.get_interface_dG(),
                                      analyzer.get_interface_delta_sasa()), flush=True)
