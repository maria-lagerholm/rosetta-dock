# Run 1 results, superseded

**Do not select poses from this run.** Every decoy carries a broken DefA
backbone at residue 90. Scores and rankings here are not usable.

Job array 7150358 on Arrhenius, 40 tasks, 80 attempts each, 22 December 2026.
3200 attempts, 1481 decoys kept.

`scores.tsv` holds every kept decoy, ranked by interface dG in Rosetta energy
units. Columns are pose, total ref2015 score, interface dG, buried SASA,
constraint energy. `top_poses/` holds the 20 best by interface dG, gzipped.
The full 787 MB of poses stays on the cluster at `$ROOT/rosetta/run1/poses`.

## The defect

`OCS.params` was passed with `-extra_res_fa` only. The low resolution stage of
`DockingProtocol` switches the pose to the centroid residue type set, which had
no OCS, so Rosetta substituted a generic `pdb_OCS` with no polymer connections.
Residue 90 came back from the switch detached from the chain.

| Peptide bond | Input complex | Run 1 output | Reference |
| --- | ---: | ---: | ---: |
| Gly89 C to OCS90 N | 1.384 A | 2.323 A | about 1.33 A |
| OCS90 C to Leu91 N | 1.388 A | 3.710 A | about 1.33 A |

Isolated by switching the loaded pose to centroid and back. Loading and
prepacking leave both bonds intact, the centroid switch alone breaks them.

Two further errors were found with it. The three oxygen `ICOOR_INTERNAL` lines
carried the opposite torsion sign to Rosetta's convention, so the sulfonate was
mirrored whenever it was rebuilt. And the centroid warning about atom type `S`
on `SG` was a symptom of the same missing type, not a separate issue.

## The fix

`params/OCS_cen.params` is built from the centroid `CYS.params`, and `dock.py`
now passes any `input/*_cen.params` with `-extra_res_cen`. `dock.py` also reads
`get_last_move_status()`, because `DockingProtocol` can fail after full atom
refinement without returning a centroid pose.

Pilot job 7163062, 4 tasks of 10 attempts, 23 December 2026. 17 decoys kept,
17 of 17 with every peptide bond between 1.20 and 1.50 A, and no centroid
warning. Total scores moved from about -200 to about -590 REU, which is the
repulsion the broken residue was contributing.

## Still open

HSP132 falls back to `HIS_D` and loses its +1 charge. `-pH_mode` is what makes
`HIS_P` exist, but it also lets the packer re-pick protonation during the run,
which overwrote the table in testing. B136 reads back as `HIS_D` where the MD
asked for `HIS`.

ADP and the magnesium are absent. `KEEP_COFACTORS` is `False` and no params
file was built for ADP, so the kinase active site is empty.

The contact counts previously reported here, 113 poses on the basic patch and
57 on the activation loop, came from run 1 and are withdrawn.
