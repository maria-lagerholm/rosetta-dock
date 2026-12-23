import math
import sys

CORE = [(31, 8), (35, 8), (41, 41), (38, 42), (31, 94), (34, 94), (35, 94),
        (30, 95), (31, 95), (33, 95), (34, 95), (27, 96)]
ROOT = sys.argv[1]


def load(p):
    a, b = {}, {}
    for line in open(p):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        n = int(line[22:26])
        pt = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        if line[21] == "A":
            a.setdefault(n, []).append(pt)
        else:
            b.setdefault(n, []).append(pt)
    return a, b


print("pose\tcondition\tdG\tdSASA\tdefa_rmsd\tcore_kept\tn95_t34")
for name in ["19_41_full", "19_41_trim", "31_78_full", "31_78_trim"]:
    for line in open(ROOT + "/scores/" + name + ".tsv"):
        parts = line.split()
        a, b = load(ROOT + "/" + parts[0])
        kept = 0
        for x, y in CORE:
            if any(math.dist(u, v) < 5.0 for u in a.get(x, []) for v in b.get(y, [])):
                kept = kept + 1
        near = min(math.dist(u, v) for u in a.get(34, []) for v in b.get(95, []))
        print("%s\t%s\t%s\t%s\t%s\t%d\t%.2f" % (parts[0].split("/")[-1], name, parts[2], parts[3], parts[4], kept, near))
