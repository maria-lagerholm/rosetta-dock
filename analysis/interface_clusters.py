import glob
import sys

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


def atoms(name):
    a, b = [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        point = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        number = int(line[22:26])
        if line[21] == "A":
            a.append((number, point))
        else:
            b.append((number, point))
    return a, b


def near(pa, pb):
    d = 0.0
    for i in range(3):
        d = d + (pa[i] - pb[i]) ** 2
    return d <= CUT * CUT


def fingerprint(name):
    a, b = atoms(name)
    face = set()
    anchor = set()
    tail = set()
    for na, pa in a:
        for nb, pb in b:
            if not near(pa, pb):
                continue
            face.add(na)
            if nb in ANCHOR:
                anchor.add(nb)
            if nb in TAIL:
                tail.add(na)
    return face, anchor, tail


poses = []
for name in sorted(score, key=lambda n: score[n]):
    face, anchor, tail = fingerprint(name)
    poses.append((name, score[name], face, anchor, tail))

clusters = []
for name, dg, face, anchor, tail in poses:
    placed = False
    for cluster in clusters:
        head = cluster["face"]
        shared = len(head & face)
        union = len(head | face)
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
    hits = {}
    for key, members in SITES.items():
        hits[key] = sorted(cluster["tail"] & set(members))
    print("")
    print("size %d   best %s dG %.2f" % (len(cluster["members"]),
                                         cluster["best"].split("/")[-1], cluster["dg"]))
    print("   PtkA face", sorted(cluster["face"])[:20])
    print("   DefA 95/150/152 in contact", sorted(cluster["anchor"]))
    for key in SITES:
        print("   tail reaches", key, hits[key])
