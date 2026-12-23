import sys

SOURCE = sys.argv[1]
TARGET = sys.argv[2]
# Which low confidence region to remove. tail drops the C terminus only, which
# is what the paired local redocking used. ends drops both regions below pLDDT
# 70, 1 to 13 and 220 to 237, because run 3 put its three largest clusters on
# PtkA 1 to 10 and 225 to 237 and those are the two disordered ends.
MODE = sys.argv[3] if len(sys.argv) > 3 else "tail"
if MODE == "tail":
    DROP = list(range(220, 238))
elif MODE == "ends":
    DROP = list(range(1, 14)) + list(range(220, 238))
else:
    sys.exit("usage: trim.py <source> <target> <tail|ends>")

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
