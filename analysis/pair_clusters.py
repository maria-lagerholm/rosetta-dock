import glob
import sys

import numpy

RUN = sys.argv[1]
TRUSTED_ONLY = len(sys.argv) > 2 and sys.argv[2] == "trusted"
REFERENCE = sys.argv[3] if len(sys.argv) > 3 else RUN + "/input/complex.pdb"

CUT = 5.0
JOIN = 0.3
PLDDT = 70.0
ANCHOR = [95, 150, 152]
TAIL = list(range(156, 161))
SITES = {"basic 189/192/199/217/221": [189, 192, 199, 217, 221],
         "loop 87-96": list(range(87, 97)),
         "pocket 19/56-63/88-94": [19] + list(range(56, 64)) + list(range(88, 95))}

trusted = set()
for line in open(REFERENCE):
    if line.startswith("ATOM") and line[21] == "A" and line[12:16] == " CA ":
        if float(line[60:66]) >= PLDDT:
            trusted.add(int(line[22:26]))

score = {}
sasa = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])
        sasa[parts[0]] = float(parts[3])

dropped = [n for n in score if sasa[n] == 0.0]
for name in dropped:
    del score[name]


def read(name):
    a_num, a_xyz, b_num, b_xyz = [], [], [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        number = int(line[22:26])
        if line[21] == "A" and TRUSTED_ONLY and number not in trusted:
            continue
        point = [float(line[30:38]), float(line[38:46]), float(line[46:54])]
        if line[21] == "A":
            a_num.append(number)
            a_xyz.append(point)
        else:
            b_num.append(number)
            b_xyz.append(point)
    return (numpy.array(a_num), numpy.array(a_xyz),
            numpy.array(b_num), numpy.array(b_xyz))


def fingerprint(name):
    a_num, a_xyz, b_num, b_xyz = read(name)
    gap = a_xyz[:, None, :] - b_xyz[None, :, :]
    close = (gap * gap).sum(axis=2) <= CUT * CUT
    rows, columns = numpy.nonzero(close)
    pairs = set(zip(a_num[rows].tolist(), b_num[columns].tolist()))
    return pairs


poses = []
for name in sorted(score, key=lambda n: score[n]):
    pairs = fingerprint(name)
    if not pairs:
        continue
    poses.append((name, score[name], pairs))

clusters = []
for name, dg, pairs in poses:
    placed = False
    for cluster in clusters:
        shared = len(cluster["pairs"] & pairs)
        union = len(cluster["pairs"] | pairs)
        if union and shared / union >= JOIN:
            cluster["members"].append(name)
            placed = True
            break
    if not placed:
        clusters.append({"best": name, "dg": dg, "pairs": pairs, "members": [name]})

clusters.sort(key=lambda c: -len(c["members"]))
print("run", RUN, "trusted only" if TRUSTED_ONLY else "all residues")
print("dropped for zero interface", len(dropped))
print("poses", len(poses), "clusters", len(clusters))
for cluster in clusters[:10]:
    face = sorted(set(p[0] for p in cluster["pairs"]))
    anchor = sorted(set(p[1] for p in cluster["pairs"]) & set(ANCHOR))
    tail = set(p[0] for p in cluster["pairs"] if p[1] in TAIL)
    print("")
    print("size %d   best %s dG %.2f" % (len(cluster["members"]),
                                         cluster["best"].split("/")[-1], cluster["dg"]))
    print("   PtkA face", face[:25])
    print("   DefA 95/150/152 in the head pose", anchor)
    for key, members in SITES.items():
        print("   head tail reaches", key, sorted(tail & set(members)))
