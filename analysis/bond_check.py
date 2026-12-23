import glob
import math
import sys

def coords(path):
    out = {}
    for line in open(path):
        if line.startswith(("ATOM", "HETATM")) and line[21] == "B":
            out[(int(line[22:26]), line[12:16].strip())] = (
                float(line[30:38]), float(line[38:46]), float(line[46:54]))
    return out

def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))

for path in sys.argv[1:]:
    c = coords(path)
    bad = []
    for n in range(1, 160):
        if (n, "C") in c and (n + 1, "N") in c:
            d = dist(c[(n, "C")], c[(n + 1, "N")])
            if d < 1.20 or d > 1.50:
                bad.append((n, round(d, 3)))
    print(path.split("/")[-1], "bad peptide bonds:", bad)
