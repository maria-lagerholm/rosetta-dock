# Residue pair reclustering of runs 2 and 3

Poses are grouped on the set of PtkA to DefA residue pairs within 5.0 A, heavy atoms only, by greedy single pass Jaccard at 0.3, seeded in order of interface dG. Poses with zero interface dSASA are removed first. `analysis/pair_clusters.py` produced all four files.

`trusted` repeats the clustering with PtkA residues below pLDDT 70 removed from the contact set. In `complex.pdb` those are residues 1 to 13 and 220 to 237, 31 of 237. Note that PtkA 221, one of the basic patch candidates, is in that low confidence set.

## Result

| File | Poses | Clusters | Largest cluster |
|---|---|---|---|
| `pairs_run2_all.txt` | 1382 | 988 | not read |
| `pairs_run2_trusted.txt` | 1375 | 924 | 8 |
| `pairs_run3_all.txt` | 2362 | 2140 | not read |
| `pairs_run3_trusted.txt` | 1992 | 1791 | 3 |

Neither run converges. The largest group in the restrained run holds 8 poses of 1375, and in the unrestrained run 3 of 1992. No interface is found twice in any meaningful number of attempts, with or without the disordered termini.

The earlier clusters in `results_run3/clusters_run3.txt` grouped on one sided contact faces at Jaccard 0.5 and reported clusters of 108, 98 and 92. Those were poses sharing a handful of PtkA residues on the chain termini, not poses sharing an interface. Residue pairs do not reproduce them.

Twenty six run 3 poses had zero interface dSASA and were removed. Run 2 had none.

## Counts after removing the termini

Dropping low confidence PtkA residues cost run 2 seven poses and run 3 370. Nine of every twenty run 3 poses that survive do so on contacts the model does not support, which matches the unrestrained search filling the floppy ends.
