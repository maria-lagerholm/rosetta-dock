# Paired local redocking, job 7199422

Starting poses 19_41 from run 2 and 31_78 from run 3, each against full length PtkA and against PtkA 1 to 219. Fifty trials per condition, 200 in all. `scripts/refine.py` with `set_docking_local_refine(True)`, no constraints, no randomization, no low resolution stage. OCS90, full length DefA and apo conditions unchanged. PtkA did not move in any trial, so the reported DefA RMSD is the ligand RMSD in the input frame.

## Result

| Condition | Mean dG | Best dG | Mean dSASA | Mean DefA RMSD | Mean core contacts kept |
|---|---|---|---|---|---|
| 19_41 full | -19.69 | -20.64 | 1409 | 0.99 A | 10.6 of 12 |
| 19_41 trimmed | -9.42 | -17.77 | 853 | 3.77 A | 10.7 of 12 |
| 31_78 full | -19.46 | -21.11 | 1375 | 0.83 A | 10.6 of 12 |
| 31_78 trimmed | -8.69 | -14.90 | 837 | 5.16 A | 9.6 of 12 |

The twelve core contacts are the ones both starting poses shared on PtkA residues above pLDDT 70, from `results_clustering/DefA_PtkA_contacts_19_41_31_78.csv`.

## N95 to T34

| Condition | Minimum | Median | Maximum |
|---|---|---|---|
| 19_41 full | 3.19 | 3.45 | 6.02 |
| 19_41 trimmed | 2.87 | 3.94 | 8.00 |
| 31_78 full | 3.15 | 3.44 | 3.56 |
| 31_78 trimmed | 2.91 | 3.84 | 8.04 |

## Reading

Removing PtkA 220 to 237 costs about 10 REU of interface energy, cuts the buried surface by 39 percent, and lets DefA drift 3.8 to 5.2 A instead of 0.8 to 1.0 A. Seventeen of the roughly 31 starting interface pairs are deleted outright with the tail, before any refinement, so part of that loss is arithmetic rather than a result.

The mean contact retention hides two populations. Eighty nine of the 100 trimmed trials stay within 7 A of the start and keep 10 to 11 of the 12 core contacts, but only reach about -9 REU. Eleven trials leave, and in each condition the best scoring pose is one of them. The three best of those eleven, 19_41_trim_14 at -17.77, 19_41_trim_3 at -16.70 and 31_78_trim_27 at -14.90, sit within 1.23 A of one another in DefA Ca RMSD although two come from one starting pose and one from the other. Only two of the three are archived here, and those two are 0.91 A apart. They keep 5 of the 12 core contacts. That is the one piece of independent convergence in this experiment and it is not the starting interface.

The two starting poses are themselves only 0.98 A apart, so the four conditions are two geometries, not four. The experiment therefore shows that a competing orientation scores better than the original one once the tail is gone. It does not show which orientation the protocol generally settles on, since 89 of the 100 trimmed trials stayed near the start, and it does not show that truncated PtkA has no DefA interface.

The full length result is the stronger reading of the same fact. With the disordered tail present DefA barely moves and buries 1400 square A. Of that interface, the part on well modelled PtkA is the 22 to 42 patch, and the rest rests on residues the model does not support.

In the full length runs the median N95 to T34 distance is 3.45 and 3.44 A. In 31_78 full it never exceeds 3.56 A across 50 trials, while 19_41 full reaches 6.02 A once. That contact is the most stable feature of the pose.

## Files

| Path | Content |
|---|---|
| `*.tsv` | One row per kept pose, name, total score, interface dG, dSASA, DefA RMSD, PtkA RMSD |
| `best/` | The four starting poses and the lowest dG pose of each condition, gzipped |
| `per_trial.tsv` | All 200 trials, with the core contact count and the N95 to T34 distance of each, from `analysis/per_trial.py` |

The criterion the reviewer set, that both truncated models recover the interface consistently, is not met, so global redocking of truncated PtkA has not been started. The converged alternative orientation above is the reason to revisit that decision.
