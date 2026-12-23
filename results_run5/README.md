# Run 5, the basic patch shows no specificity, job 7215816

The DefA tail 156 to 160 was held to four PtkA surfaces in turn, twenty tasks
of 80 decoys each, 6400 decoys. The criteria were fixed before the run and are
in `RUN5.md`. `analysis/arm_compare.py`.

| Arm | Surface | Kept of 1600 | Mean dG | Median dG | Best dG | Mean buried | Converged |
|---|---|---|---|---|---|---|---|
| patch | 187-192, 214-219 | 550 | 0.02 | -4.40 | -18.59 | 876 | no |
| c1 | 106-111, 130-135 | 541 | 3.05 | -3.62 | -15.42 | 754 | no |
| c2 | 39-44, 203-208 | 550 | -0.63 | -3.51 | -18.49 | 804 | no |
| c3 | 94-99, 110-115 | 466 | -1.58 | -3.49 | -20.68 | 735 | yes |

The restraint was satisfied, constraint energy below 1.0 REU in 482, 469, 474
and 407 of the kept poses, so no arm reached its numbers by ignoring where it
was told to hold the tail. Those are arm wide counts and say nothing about any
one cluster.

## The patch fails the criterion it was given

Its largest cluster holds eight poses from five tasks, against the ten from
five that was required. Every cluster was tested, not only the five printed.

The only arm that converged is c3, a control. Its qualifying cluster of eleven
poses holds ranks 146 to 373 of 466, so it is a recurring geometry and not a
recurring minimum. c2's cluster of seven contains that arm's best pose, ranks
1 to 124, and fails on size.

Best single scores are not a criterion, by `RUN5.md`, and are listed above only
to show that the patch does not hold the best one either.

## Energy per buried surface

| Arm | Best fifty, mean dG | Best fifty, mean buried | Mean of dG over buried, per 100 square A |
|---|---|---|---|
| patch | -12.93 | 1146 | -1.219 |
| c1 | -10.21 | 910 | -1.206 |
| c2 | -12.58 | 1082 | -1.281 |
| c3 | -11.07 | 955 | -1.259 |

The last column is the mean of the per pose ratio, not the ratio of the means.
The range across the four arms is 0.075 REU per 100 square A, 6 percent of
their mean.

A bootstrap over whole tasks, resampling the twenty tasks of each arm, taking
the best fifty again in every replicate and centring each arm on its own
estimate, puts that range at p 0.79 against equal arms, 20000 replicates. So
the four arms are compatible with being equal. That is not the same as showing
they are equal, and no tolerance was set in advance, so this is not an
equivalence test. It bounds nothing.

## What this does and does not settle

It settles that the patch shows no specificity under this protocol. It did not
converge, its energies are ordinary, and the one arm that converged is a
control.

It does not settle that exposure explains the run 4 enrichment. Exposure is
still confounded with surface identity, the patch is more exposed than any
control at 95 neighbours per residue against 108, 108 and 121, no exposure
trend was fitted, and the two controls with the same exposure differ by 2.4 REU
in their best fifty mean.

It does not settle that the score ranks by burial alone. Spearman correlation
between interface dG and buried surface is -0.106, -0.048, -0.134 and -0.148
per arm and -0.113 over all 2107 poses. Burial helps and is a weak predictor.

It does not exclude the patch biologically. Failing to show specificity in a
rigid body docking protocol is not evidence of absence.

## Files

| Path | Content |
|---|---|
| `scores_*.tsv` | Every kept pose, name, total score, interface dG, buried surface, constraint energy |
| `clusters_*.txt` | Cluster head, cluster size, interface dG, member, one row per pose |
| `fingerprints_*.txt` | The residue pairs within 5.0 A of each pose, so the clustering can be redone without the coordinates |
| `run5_compare.txt` | The printed comparison |
