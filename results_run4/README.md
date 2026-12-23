# Run 4, unrestrained global docking against PtkA 14 to 219, job 7211507

Forty tasks times 80 decoys, no restraint in sampling or scoring, the centroid
round trip fixed, both PtkA regions below pLDDT 70 removed. See `RUN4.md`.

| | Run 4 | Run 3 |
|---|---|---|
| Decoys attempted | 3200 | 3200 |
| Poses kept | 2330 | 2398 |
| Peptide bonds outside 1.20 to 1.50 A | 0 | 0 |
| Best interface dG | -19.01, pose 38_34 | -17.83, pose 38_11 |
| Lys59 NZ to Asp161 OD1 | 3.51 A | 1.92 A |

## It does not converge

2297 poses have a nonzero buried surface and 2290 of those have at least one
residue pair within 5 A. They give 2025 clusters at Jaccard 0.3 on residue
pairs and the largest holds four poses. The twenty best poses by interface
energy share almost no residue pair, pairwise Jaccard 0.00 to 0.11. Three
thousand two hundred rigid body decoys are not enough to converge a search of a
160 residue partner against a 206 residue one, so cluster size carries no
information here and is not used below.

## What recurs instead

`analysis/tail_enrich.py` asks where the DefA C-terminal tail 156 to 160 lands,
and compares the best 300 poses with all 2330.

| PtkA | In the top 300 | In all poses | Ratio |
|---|---|---|---|
| 214 | 3.7 % | 1.2 % | 3.05 |
| 190 | 2.3 % | 0.8 % | 2.86 |
| 188 | 3.3 % | 1.2 % | 2.77 |
| 189 | 4.3 % | 1.7 % | 2.52 |
| 187 | 2.3 % | 0.9 % | 2.47 |
| 217 | 4.3 % | 1.8 % | 2.46 |

Taken together, the tail reaches the basic patch 187 to 192 and 214 to 219 in
28 of the best 300 poses, 9.3 percent, against 102 of the remaining 2030, 5.0
percent. Odds ratio 1.95, one sided Fisher exact p 0.0032. The twelve residue
definition of the patch was written after these poses were inspected, so that
p value describes the observation and does not confirm it. Other residues are
enriched too, PtkA 28 at 2.77 fold, 14 at 1.94 and 56 at 1.85, and no
systematic comparison of competing surfaces was made. Poses in the best 300
also bury more surface on average, 865 square A against 670, which gives them
more chances to touch anything.

The same measurement on run 3 returns PtkA 1, 4, 7, 225 to 235 at the top, the
two disordered ends. That is the artifact run 4 was built to remove, and
removing it is what lets the basic patch show.

On the DefA side 149, 151, 153 and 154 are among the residues most often in the
best 100 interfaces, ratios 2.26, 2.46, 1.65 and 1.97 against their rate over
all poses. That is the C-terminal helix carrying Tyr150 and Glu152, the two
residues whose mutation abolishes binding, and nothing restrained them. DefA 9
and 5 reach 2.32 and 2.10 and belong to the flexible N terminus, so the helix
is not alone at the top, and `analysis/hotspots.py` ranks single residues
rather than regions. It also counts contact with any PtkA residue, so it says
nothing about where on PtkA the helix goes.

## The candidate is a surface, not a pose

Twenty eight of the best 300 poses put the tail on the basic patch. The eight
that engage it most sit 11 to 66 A apart in DefA Ca RMSD, so they are the same
patch approached from every direction, not one pose found repeatedly.

| Pose | dG | Buried surface | Patch residues touched |
|---|---|---|---|
| 15_51 | -16.51 | 1266 | 187 188 189 190 192 214 |
| 4_65 | -14.05 | 1164 | 187 188 189 190 214 217 218 |
| 33_43 | -13.83 | 1043 | 187 188 189 190 214 217 218 |
| 26_33 | -11.10 | 569 | 187 188 189 214 216 217 218 |

4_65 and 33_43 touch the same seven residues and are still 11.19 A apart, over
159 DefA CA atoms. `analysis/cmp_poses.py` reads ATOM records only, so OCS90
is left out. Including it gives 11.17 A.

## Reading

Run 4 supports a hypothesis and not a site. The best supported statement the
data carry is that the DefA C-terminal tail 156 to 160 reaches the PtkA basic
patch about twice as often among the best scoring poses as among the rest, and
that the DefA helix 149 to 154 is often at the interface. That agrees with the
mutagenesis, which was never given to the search.

The patch was chosen after seeing the data, exposure is not controlled, and
nothing converged. Run 5 tests it.
