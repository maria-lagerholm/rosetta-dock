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
        score[parts[0]] = (float(parts[2]), float(parts[3]))


def face(name):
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
    pairs = set()
    for na, pa in a:
        for nb, pb in b:
            if abs(pa[0] - pb[0]) > CUT or abs(pa[1] - pb[1]) > CUT:
                continue
            if math.dist(pa, pb) <= CUT:
                pairs.add((na, nb))
    return pairs


order = sorted(score, key=lambda n: score[n][0])[:TOP]
faces = {}
for name in order:
    faces[name] = face(name)

print("rank\tpose\tdG\tdSASA\tPtkA face\tDefA 95/150/152")
for i, name in enumerate(order):
    pa = sorted(set(x for x, y in faces[name]))
    anchor = sorted(set(y for x, y in faces[name]) & {95, 150, 152})
    print("%d\t%s\t%.2f\t%.0f\t%s\t%s" % (i + 1, name.split("/")[-1], score[name][0],
                                          score[name][1], pa, anchor))

print()
print("pairwise Jaccard of the top", TOP)
for i, one in enumerate(order):
    row = []
    for two in order:
        u = len(faces[one] | faces[two])
        row.append("%.2f" % (len(faces[one] & faces[two]) / u if u else 0.0))
    print(one.split("/")[-1], " ".join(row))
