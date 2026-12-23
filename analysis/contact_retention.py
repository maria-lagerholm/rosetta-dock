import glob
import sys

import numpy

RUN = sys.argv[1]
CUT = 5.0

# The contacts both 19_41 and 31_78 made, on PtkA residues above pLDDT 70,
# from the handoff table. Written as PtkA residue to DefA residue.
CORE = [(31, 8), (35, 8), (41, 41), (38, 42), (31, 94), (34, 94), (35, 94),
        (30, 95), (31, 95), (33, 95), (34, 95), (27, 96)]


def read(path):
    a_num, a_xyz, b_num, b_xyz = [], [], [], []
    for line in open(path):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        number = int(line[22:26])
        point = [float(line[30:38]), float(line[38:46]), float(line[46:54])]
        if line[21] == "A":
            a_num.append(number)
            a_xyz.append(point)
        else:
            b_num.append(number)
            b_xyz.append(point)
    return (numpy.array(a_num), numpy.array(a_xyz),
            numpy.array(b_num), numpy.array(b_xyz))


def kept(path):
    a_num, a_xyz, b_num, b_xyz = read(path)
    gap = a_xyz[:, None, :] - b_xyz[None, :, :]
    close = (gap * gap).sum(axis=2) <= CUT * CUT
    rows, columns = numpy.nonzero(close)
    pairs = set(zip(a_num[rows].tolist(), b_num[columns].tolist()))
    return [p for p in CORE if p in pairs]


score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])

rows = []
for name in score:
    hits = kept(RUN + "/" + name)
    rows.append((len(hits), score[name], name, hits))

rows.sort(key=lambda r: (-r[0], r[1]))
print("poses", len(rows), "core contacts", len(CORE))
total = 0
for count, dg, name, hits in rows:
    total = total + count
print("mean kept %.1f" % (total / len(rows)))
for count, dg, name, hits in rows[:10]:
    print("%-22s dG %7.2f  kept %2d  %s" % (name.split("/")[-1], dg, count, hits))
