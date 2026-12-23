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

2290 poses with a nonzero interface give 2025 clusters at Jaccard 0.3 on
residue pairs. The largest holds four poses. The twenty best poses by interface
energy share almost no residue pair, pairwise Jaccard 0.00 to 0.04. Three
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
9.3 percent of the best 300 poses against 5.6 percent of all 2330, a 1.7 fold
enrichment over a contiguous surface. No other PtkA surface is enriched in the
tail contacts of the best poses.

The same measurement on run 3 returns PtkA 1, 4, 7, 225 to 235 at the top, the
two disordered ends. That is the artifact run 4 was built to remove, and
removing it is what lets the basic patch show.

On the DefA side the residues most enriched in the best 100 interfaces are 149,
151, 153 and 154, ratios 2.26, 2.46, 1.65 and 1.97. That is the C-terminal
helix carrying Tyr150 and Glu152, the two residues whose mutation abolishes
binding. Nothing restrained them.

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

4_65 and 33_43 touch the same seven residues and are still 11.19 A apart.

## Reading

Run 4 supports a site and not a structure. The best supported statement the
data carry is that the DefA C-terminal region, the helix 149 to 154 and the
tail 156 to 160, prefers the PtkA basic patch 187 to 192 and 214 to 219. That
agrees with the mutagenesis, which was never given to the search.

It is a preference of about 2 fold, not a converged complex.
