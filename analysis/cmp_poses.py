import math
import sys


def ca(p):
    d = {}
    for line in open(p):
        if line.startswith("ATOM") and line[12:16].strip() == "CA" and line[21] == "B":
            d[int(line[22:26])] = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
    return d


names = sys.argv[1:]
poses = [(n, ca(n)) for n in names]
print("%-12s" % "", " ".join("%-10s" % n.split("/")[-1][:-4] for n, c in poses))
for n1, c1 in poses:
    row = []
    for n2, c2 in poses:
        keys = sorted(set(c1) & set(c2))
        row.append("%-10.2f" % ((sum(math.dist(c1[k], c2[k]) ** 2 for k in keys) / len(keys)) ** 0.5))
    print("%-12s" % n1.split("/")[-1][:-4], " ".join(row))
