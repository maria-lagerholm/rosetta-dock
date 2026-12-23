import glob
import math
import sys

RUN = sys.argv[1]
TOP = int(sys.argv[2])
CUT = 5.0
GROUPS = {"N95": [95], "Y150 E152": [150, 152], "tail 156-160": [156, 157, 158, 159, 160]}

score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])

order = sorted(score, key=lambda n: score[n])[:TOP]
hits = {k: {} for k in GROUPS}
engaged = {k: 0 for k in GROUPS}

for name in order:
    a, b = [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        p = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        n = int(line[22:26])
        if line[21] == "A":
            a.append((n, p))
        else:
            b.append((n, p))
    for key, want in GROUPS.items():
        sel = [(n, p) for n, p in b if n in want]
        found = set()
        for nb, pb in sel:
            for na, pa in a:
                if abs(pa[0] - pb[0]) > CUT or abs(pa[1] - pb[1]) > CUT:
                    continue
                if math.dist(pa, pb) <= CUT:
                    found.add(na)
        if found:
            engaged[key] = engaged[key] + 1
        for r in found:
            hits[key][r] = hits[key].get(r, 0) + 1

print("top", TOP, "poses by interface dG")
for key in GROUPS:
    print("\n%s touches PtkA in %d of %d poses" % (key, engaged[key], TOP))
    for r, c in sorted(hits[key].items(), key=lambda kv: -kv[1])[:12]:
        print("   PtkA %3d  %d poses" % (r, c))
