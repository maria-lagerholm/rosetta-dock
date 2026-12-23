import sys

SOURCE = sys.argv[1]
TARGET = sys.argv[2]
DROP = list(range(1, 14)) + list(range(220, 238))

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
