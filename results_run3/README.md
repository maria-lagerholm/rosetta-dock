# Run 3, unrestrained, job 7188656

The run 2 job with every restraint removed from sampling and scoring, everything else identical. `MODE=free`, so `dock.py` writes no constraint file, `DockingProtocol.set_use_constraints` is false, the constraint weight is 0 and `atom_pair_constraint` keeps the ref2015 weight of 0. Every constraint score in `scores.tsv` is 0.0, which is the check that the mode took effect.

Inputs are the same `complex.pdb`, `protonation.tsv`, `OCS.params` and `OCS_cen.params` as run 2, copied from `run2/input/`. `dock.py` md5 `315e5cb11dd4223f6fb94bce3e6924de`, the repository copy at commit e41d494.

## Numbers

| Quantity | Run 3, free | Run 2, restrained |
|---|---|---|
| Decoys attempted | 3200 | 3200 |
| Poses kept | 2398 | 1382 |
| Poses with a peptide bond outside 1.20 to 1.50 A | 0 | 0 |
| Best interface dG | -17.83, pose 38_11 | -18.43, pose 33_58 |
| Tail 156 to 160 within 5.0 A of the basic patch | 98 | 118 |
| Tail within 5.0 A of the loop 87 to 96 | 43 | 42 |
| Tail within 5.0 A of the ATP pocket | 51 | not measured in the original pass |

Removing the restraint raised the keep rate from 43 to 75 percent and left the best interface dG unchanged within 0.6 REU. The restrained run was not buying affinity.

## What the unrestrained run converges on

`clusters_run3.txt` groups poses by PtkA contact fingerprint at Jaccard 0.5. The three largest clusters, 108, 98 and 92 of 2398 poses, sit on PtkA residues 1 to 10 and 225 to 237, the two chain termini. Those are the disordered ends of the model, not a binding site, and a global unrestrained search filling them is the expected artifact. Read the cluster file with that in mind.

The fourth cluster, 44 poses, sits on 191 to 196, inside the basic patch.

Pose 38_11, the best interface dG of the run, touches PtkA 56, 57, 58, 61 and 88 with the tail, which is the Walker A loop and the active site loop, and also reaches 189. It is the best scoring pose that lands on the pocket. Two others reach it, 13_75 at -13.60 and 17_11 at -11.32.

## Caveat on the cluster file

The clustering is greedy, single pass, seeded in order of interface dG, and the `DefA 95/150/152 in contact` line is the union over a cluster's members rather than a property of one pose. It separates binding sites; it does not measure their populations precisely.

## Files

| Path | Content |
|---|---|
| `scores.tsv` | All 2398 poses, name, total score, interface dG, dSASA, constraint score, sorted by dG |
| `top_poses/` | The 20 lowest dG poses, gzipped |
| `site_run3.txt` | `analysis/tail_site_contacts.py` on this run, three candidate sites |
| `clusters_run3.txt` | `analysis/interface_clusters.py` on this run |
| `clusters_run2.txt` | The same clustering on run 2, for the comparison |
| `run_rosetta.sh` | The submitted job script |
| `slurm_task1.out` | Log of array task 1 |

The run 2 input `complex.pdb` is in `results_run2/input_complex.pdb` and is the input here too.

## Open

Run 4, the restrained run against the PtkA residues the paper names, is held. See `LITERATURE.md`.
