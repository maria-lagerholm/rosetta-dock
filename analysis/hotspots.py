import glob
import math
import sys

RUN = sys.argv[1]
TOP = int(sys.argv[2])
CUT = 5.0

score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])


def faces(name):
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
    pa, pb = set(), set()
    for na, qa in a:
        for nb, qb in b:
            if abs(qa[0] - qb[0]) > CUT or abs(qa[1] - qb[1]) > CUT:
                continue
            if math.dist(qa, qb) <= CUT:
                pa.add(na)
                pb.add(nb)
    return pa, pb


order = sorted(score, key=lambda n: score[n])
top = set(order[:TOP])
count_all = {}
count_top = {}
defa_all = {}
defa_top = {}
n_all = 0
for name in order:
    pa, pb = faces(name)
    if not pa:
        continue
    n_all = n_all + 1
    for r in pa:
        count_all[r] = count_all.get(r, 0) + 1
    for r in pb:
        defa_all[r] = defa_all.get(r, 0) + 1
    if name in top:
        for r in pa:
            count_top[r] = count_top.get(r, 0) + 1
        for r in pb:
            defa_top[r] = defa_top.get(r, 0) + 1

print("poses", n_all, "top", len(top))
print("\nPtkA residues enriched in the top %d" % TOP)
rows = []
for r in count_top:
    f_top = count_top[r] / len(top)
    f_all = count_all[r] / n_all
    rows.append((f_top / f_all if f_all else 0, count_top[r], f_top, f_all, r))
rows.sort(reverse=True)
print("ratio\ttop\tf_top\tf_all\tPtkA")
for ratio, c, ft, fa, r in rows[:25]:
    if c >= 5:
        print("%.2f\t%d\t%.3f\t%.3f\t%d" % (ratio, c, ft, fa, r))

print("\nPtkA residues most often in the top %d" % TOP)
common = sorted(count_top.items(), key=lambda kv: -kv[1])[:25]
for r, c in common:
    print("%d\t%d\t%.2f" % (r, c, c / len(top) / (count_all[r] / n_all)))

print("\nDefA residues most often in the top %d" % TOP)
for r, c in sorted(defa_top.items(), key=lambda kv: -kv[1])[:20]:
    print("%d\t%d\t%.2f" % (r, c, c / len(top) / (defa_all[r] / n_all)))
