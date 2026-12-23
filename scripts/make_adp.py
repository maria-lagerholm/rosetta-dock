import sys

ATP = sys.argv[1]
RTP = sys.argv[2]
TARGET = sys.argv[3]
CENTROID = sys.argv[4]

# ADP is not in the Rosetta database. ATP is, so the topology comes from there
# with the gamma phosphate deleted, and every charge is replaced by the
# CHARMM36 value for ADP, which sums to -3 as it does at pH 7. Taking the ATP
# charges and forcing the total to -3 would have put -1.5 on single oxygens.
GAMMA = ["PG", "1OPG", "2OPG", "3OPG"]
CHARGE = -3.0

# Rosetta name to CHARMM36 name, where the two differ.
SAME_AS = {"3OPA": "O3A", "1OPA": "O1A", "2OPA": "O2A",
           "3OPB": "O3B", "1OPB": "O1B", "2OPB": "O2B",
           "H2'": "H2''", "HO2'": "H2'", "HO3'": "H3T",
           "1H5'": "H5'", "2H5'": "H5''",
           "1H6": "H61", "2H6": "H62"}

charge = {}
inside = False
for line in open(RTP):
    if line.strip().startswith("[ ADP ]"):
        inside = True
        continue
    if inside and line.strip().startswith("[ bonds ]"):
        break
    if inside:
        parts = line.split()
        if len(parts) == 4 and parts[0] != ";":
            charge[parts[0]] = float(parts[2])

total = 0.0
for value in charge.values():
    total = total + value
if abs(total - CHARGE) > 1e-6:
    sys.exit("the CHARMM36 ADP entry sums to %.3f, not %.1f" % (total, CHARGE))


def drops(line):
    parts = line.split()
    if not parts:
        return False
    if parts[0] in ("ATOM", "ATOM_ALIAS", "BOND", "BOND_TYPE", "ICOOR_INTERNAL", "CUT_BOND"):
        for name in GAMMA:
            if name in parts[1:]:
                return True
    return False


out = []
used = set()
for line in open(ATP).read().splitlines():
    if drops(line):
        continue
    parts = line.split()
    if parts[:1] == ["ATOM"] and len(parts) >= 5:
        name = line[5:9].strip()
        if parts[3] == "VIRT":
            value = 0.0
        else:
            key = SAME_AS.get(name, name)
            if key not in charge:
                sys.exit("CHARMM36 ADP has no atom " + key + " for Rosetta " + name)
            value = charge[key]
            used.add(key)
        # Columns 6 to 20 are kept byte for byte. Rebuilding the atom name
        # field by hand once destroyed it in OCS.params, because Rosetta reads
        # that name as fixed width.
        head = line[:20]
        if name == "3OPB":
            # The bridging oxygen to the gamma phosphate is terminal in ADP.
            head = head.replace("ON2", "ON3")
        line = head + "%6.3f" % value
    elif parts[:1] == ["NAME"]:
        line = "NAME ADP                  # adenosine_diphosphate"
    elif parts[:1] == ["IO_STRING"]:
        line = "IO_STRING ADP Z"
    elif parts[:1] == ["MAINCHAIN_ATOMS"]:
        line = "MAINCHAIN_ATOMS   C1'  C2'  C3'  C4'  C5'  O5'  PA  3OPA  PB  3OPB"
    elif parts[:1] == ["PROPERTIES"]:
        line = line + "\nNET_FORMAL_CHARGE -3"
    out.append(line)

missing = sorted(set(charge) - used)
if missing:
    sys.exit("CHARMM36 atoms with no Rosetta partner: " + " ".join(missing))

check = 0.0
for line in out:
    parts = line.split()
    if parts[:1] == ["ATOM"] and len(parts) >= 5:
        check = check + float(parts[4])
if abs(check - CHARGE) > 1e-6:
    sys.exit("the written charges sum to %.6f" % check)

open(TARGET, "w").write("\n".join(out) + "\n")

# The centroid atom type set is much smaller than the full atom one. It has no
# ether oxygen, so those become hydroxyl, and it carries no mm types at all.
# A copy of the full atom file is refused with "unrecognized atom_type_name".
CENTROID_TYPE = {"Oet2": "OH  ", "Oet3": "OH  "}
cen = []
for line in out:
    parts = line.split()
    if parts[:1] == ["ATOM"] and len(parts) >= 5:
        kind = line[10:15].strip()
        head = line[:10] + CENTROID_TYPE.get(kind, kind.ljust(4) + " ")
        line = head + " X   " + line[20:].strip()
    cen.append(line)
open(CENTROID, "w").write("\n".join(cen) + "\n")
print("wrote", TARGET, "and", CENTROID, "net charge", round(check, 6))
