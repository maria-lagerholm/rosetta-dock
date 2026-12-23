import glob

RUN = "results"
CUT = 5.0
SITES = {"basic 189/192/199/217/221": [189, 192, 199, 217, 221],
         "loop 87-96": list(range(87, 97)),
         "pocket 19/56-63/88-94": [19] + list(range(56, 64)) + list(range(88, 95))}
TAIL = list(range(156, 161))

score = {}
for path in glob.glob(RUN + "/scores/*.tsv"):
    for line in open(path):
        parts = line.split()
        score[parts[0]] = float(parts[2])

results = {key: [] for key in SITES}
for name in score:
    a, b = [], []
    for line in open(RUN + "/" + name):
        if not line.startswith(("ATOM", "HETATM")) or line[76:78].strip() == "H":
            continue
        point = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        number = int(line[22:26])
        if line[21] == "A":
            a.append((number, point))
        elif number in TAIL:
            b.append((number, point))
    for key, members in SITES.items():
        hits = set()
        for na, pa in a:
            if na not in members:
                continue
            for nb, pb in b:
                if sum((pa[i] - pb[i]) ** 2 for i in range(3)) ** 0.5 <= CUT:
                    hits.add(na)
                    break
        if hits:
            results[key].append((score[name], name, sorted(hits)))

for key in SITES:
    rows = sorted(results[key])
    print("==", key, "--", len(rows), "poses with tail contact")
    for s, name, hits in rows[:5]:
        print("   %-18s dG %7.2f   touches %s" % (name.split("/")[1], s, hits))
