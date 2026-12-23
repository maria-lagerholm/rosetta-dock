import sys

SOURCE = sys.argv[1]
TARGET = sys.argv[2]
# PtkA 1 to 219. Only the C-terminal low confidence tail is removed, so the
# comparison is against the full chain and not against two changes at once.
DROP = list(range(220, 238))

out = open(TARGET, "w")
for line in open(SOURCE):
    if line.startswith(("ATOM", "HETATM")):
        if line[21] == "A" and int(line[22:26]) in DROP:
            continue
        out.write(line)
    elif line.startswith("TER"):
        out.write(line)
out.write("END\n")
out.close()
