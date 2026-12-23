import glob
import sys

import numpy

RUN = sys.argv[1] if len(sys.argv) > 1 else "results"
CUT = 5.0
JOIN = 0.5
ANCHOR = [95, 150, 152]
TAIL = list(range(156, 161))
SITES = {"basic 189/192/199/217/221": [189, 192, 199, 217, 221],
         "loop 87-96": list(range(87, 97)),
         "pocket 19/56-63/88-94": [19] + list(range(56, 64)) + list(range(88, 95))}

score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])


def read(name):
    a_num, a_xyz, b_num, b_xyz = [], [], [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        point = [float(line[30:38]), float(line[38:46]), float(line[46:54])]
        number = int(line[22:26])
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
    face = set(a_num[close.any(axis=1)].tolist())
    anchor = set(b_num[close.any(axis=0)].tolist()) & set(ANCHOR)
    tail_pairs = close[:, numpy.isin(b_num, TAIL)]
    tail = set(a_num[tail_pairs.any(axis=1)].tolist())
    return face, anchor, tail


poses = []
for name in sorted(score, key=lambda n: score[n]):
    face, anchor, tail = fingerprint(name)
    poses.append((name, score[name], face, anchor, tail))

clusters = []
for name, dg, face, anchor, tail in poses:
    placed = False
    for cluster in clusters:
        shared = len(cluster["face"] & face)
        union = len(cluster["face"] | face)
        if union and shared / union >= JOIN:
            cluster["members"].append(name)
            cluster["anchor"].update(anchor)
            cluster["tail"].update(tail)
            placed = True
            break
    if not placed:
        clusters.append({"best": name, "dg": dg, "face": face,
                         "members": [name], "anchor": set(anchor), "tail": set(tail)})

clusters.sort(key=lambda c: -len(c["members"]))
print("poses", len(poses), "clusters", len(clusters))
for cluster in clusters[:10]:
    print("")
    print("size %d   best %s dG %.2f" % (len(cluster["members"]),
                                         cluster["best"].split("/")[-1], cluster["dg"]))
    print("   PtkA face", sorted(cluster["face"])[:25])
    print("   DefA 95/150/152 in contact", sorted(cluster["anchor"]))
    for key, members in SITES.items():
        print("   tail reaches", key, sorted(cluster["tail"] & set(members)))
