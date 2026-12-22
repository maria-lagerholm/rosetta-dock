# Run 1 results

Job array 7150358 on Arrhenius, 40 tasks, 80 attempts each, 22 December 2026.
3200 attempts, 1481 decoys kept. The rest were returned in centroid mode by
the low resolution filter and discarded.

`scores.tsv` holds every kept decoy, ranked by interface dG. Columns are pose,
total ref2015 score, interface dG, buried SASA, constraint energy.

`top_poses/` holds the 20 best by interface dG, gzipped. The full 787 MB of
poses stays on the cluster at `$ROOT/rosetta/run1/poses`.

## What the run found

Best interface dG is -20.2 kcal/mol, `12_72.pdb`. DefA binds through tail
residues 152 to 160 in every top pose, but reaches a different PtkA patch
each time. No single site dominates.

Tail residues 156 to 160 reach the basic patch 189/192/199/217/221 in 113
poses, best `34_23.pdb` at -19.8, and the activation loop 87 to 96 in 57
poses, best `13_25.pdb` at -17.5.

## Known limits

HSP132 falls back to `HIS_D` and loses its +1 charge. `-pH_mode` is what makes
`HIS_P` exist, but it also lets the packer re-pick protonation during the run,
which overwrote the table in testing.

ADP and the magnesium are absent. `KEEP_COFACTORS` is `False` and no params
file was built for ADP, so the kinase active site is empty.

Rosetta warns that atom type `S` on `SG` of OCS has no centroid equivalent and
assumes `CAbb`. That affects the low resolution stage only.

The analysis in `analysis/` uses a 5 A heavy atom cutoff and treats DefA
residues 156 to 160 as the tail.
