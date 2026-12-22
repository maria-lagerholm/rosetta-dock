import glob

RUN = "results"
CUT = 5.0

rows = []
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        rows.append((float(parts[2]), parts[0]))
rows.sort()

def atoms(path):
    a, b = [], []
    for line in open(path):
        if not line.startswith(("ATOM", "HETATM")):
            continue
        if line[76:78].strip() == "H":
            continue
        point = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        chain = line[21]
        number = int(line[22:26])
        if chain == "A":
            a.append((number, point))
        else:
            b.append((number, point))
    return a, b

print("rank pose          dG   DefA tail residues in contact   PtkA residues they touch")
for score, name in rows[:5]:
    a, b = atoms(RUN + "/" + name)
    tail = {}
    for nb, pb in b:
        if nb < 140:
            continue
        for na, pa in a:
            d = sum((pa[i] - pb[i]) ** 2 for i in range(3)) ** 0.5
            if d <= CUT:
                tail.setdefault(nb, set()).add(na)
    hit = sorted(tail)
    targets = sorted(set().union(*tail.values())) if tail else []
    print("%-14s %7.2f  %-28s %s" % (name.split("/")[1], score,
          ",".join(str(x) for x in hit) or "none", ",".join(str(x) for x in targets) or "none"))
