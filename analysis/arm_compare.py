import glob
import math
import statistics
import sys

CUT = 5.0
JOIN = 0.3
MIN_SIZE = 10
MIN_TASKS = 5


def fingerprint(path):
    a, b = [], []
    for line in open(path):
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


def task_of(name):
    return name.split("/")[-1].split("_")[0]


for run in sys.argv[1:]:
    score = {}
    cst = {}
    sasa = {}
    for path in glob.glob(run + "/scores/*.tsv"):
        for line in open(path):
            parts = line.split()
            score[parts[0]] = float(parts[2])
            sasa[parts[0]] = float(parts[3])
            cst[parts[0]] = float(parts[4])

    attempted = 80 * len(glob.glob(run + "/scores/*.tsv"))

    order = sorted(score, key=lambda n: score[n])
    print("== %s" % run)
    print("kept %d of %d attempted" % (len(score), attempted))
    print("interface dG mean %.2f  best %.2f  median %.2f"
          % (statistics.mean(score.values()), min(score.values()), statistics.median(score.values())))
    print("buried surface mean %.0f" % statistics.mean(sasa.values()))
    best50 = sorted(score, key=lambda n: score[n])[:50]
    print("best fifty, dG mean %.2f  buried surface mean %.0f  dG per 100 square A %.2f"
          % (statistics.mean(score[n] for n in best50),
             statistics.mean(sasa[n] for n in best50),
             100.0 * statistics.mean(score[n] / sasa[n] for n in best50 if sasa[n] > 0)))
    print("constraint energy mean %.2f  satisfied under 1.0 in %d of %d"
          % (statistics.mean(cst.values()), sum(1 for v in cst.values() if v < 1.0), len(cst)))

    marks = {}
    for name in order:
        marks[name] = fingerprint(run + "/" + name)
    used = set()
    clusters = []
    order = sorted(score, key=lambda n: (score[n], n))
    for head in order:
        if head in used or not marks[head]:
            continue
        members = [head]
        used.add(head)
        for other in order:
            if other in used or not marks[other]:
                continue
            union = len(marks[head] | marks[other])
            if union and len(marks[head] & marks[other]) / union >= JOIN:
                members.append(other)
                used.add(other)
        clusters.append(members)
    clusters.sort(key=len, reverse=True)

    # Every cluster is tested. Only five are printed. Testing the printed five
    # would have missed a qualifying sixth behind five larger ones drawn from
    # too few tasks.
    converged = False
    for members in clusters:
        if len(members) >= MIN_SIZE and len(set(task_of(m) for m in members)) >= MIN_TASKS:
            converged = True
    print("clusters %d of %d poses with a contact" % (len(clusters), sum(len(c) for c in clusters)))
    for members in clusters[:5]:
        tasks = len(set(task_of(m) for m in members))
        ok = len(members) >= MIN_SIZE and tasks >= MIN_TASKS
        ranks = sorted(order.index(m) + 1 for m in members)
        print("   size %d from %d tasks, best %s dG %.2f, member ranks %d to %d%s"
              % (len(members), tasks, members[0].split("/")[-1], score[members[0]],
                 ranks[0], ranks[-1], "  MEETS THE CRITERION" if ok else ""))
    print("converged:", "yes" if converged else "no")

    with open(run + "/clusters.txt", "w") as out:
        for members in clusters:
            for m in members:
                out.write("%s\t%d\t%.3f\t%s\n"
                          % (members[0].split("/")[-1], len(members), score[m],
                             m.split("/")[-1]))
    with open(run + "/fingerprints.txt", "w") as out:
        for name in order:
            pairs = " ".join("%d-%d" % pq for pq in sorted(marks[name]))
            out.write("%s\t%s\n" % (name.split("/")[-1], pairs))
    print()
