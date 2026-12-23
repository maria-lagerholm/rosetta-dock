import glob
import math
import sys

RUN = sys.argv[1]
TOP = int(sys.argv[2])
CUT = 5.0
TAIL = [156, 157, 158, 159, 160]
PATCH = [187, 188, 189, 190, 191, 192, 214, 215, 216, 217, 218, 219]

score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])

order = sorted(score, key=lambda n: score[n])
top = set(order[:TOP])
all_hits = {}
top_hits = {}
all_patch = 0
top_patch = 0
n = 0

for name in order:
    a, b = [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        p = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        num = int(line[22:26])
        if line[21] == "A":
            a.append((num, p))
        elif num in TAIL:
            b.append((num, p))
    found = set()
    for nb, pb in b:
        for na, pa in a:
            if abs(pa[0] - pb[0]) > CUT or abs(pa[1] - pb[1]) > CUT:
                continue
            if math.dist(pa, pb) <= CUT:
                found.add(na)
    n = n + 1
    for r in found:
        all_hits[r] = all_hits.get(r, 0) + 1
        if name in top:
            top_hits[r] = top_hits.get(r, 0) + 1
    if found & set(PATCH):
        all_patch = all_patch + 1
        if name in top:
            top_patch = top_patch + 1

print("poses", n, "top", TOP)
print("tail 156-160 reaches the basic patch in %d of all (%.1f%%) and %d of the top %d (%.1f%%)"
      % (all_patch, 100.0 * all_patch / n, top_patch, TOP, 100.0 * top_patch / TOP))
print("\nPtkA\ttop\tf_top\tf_all\tratio")
rows = []
for r, c in top_hits.items():
    ft = c / TOP
    fa = all_hits[r] / n
    rows.append((c, r, ft, fa, ft / fa))
rows.sort(reverse=True)
for c, r, ft, fa, ratio in rows[:18]:
    print("%d\t%d\t%.3f\t%.3f\t%.2f" % (r, c, ft, fa, ratio))
