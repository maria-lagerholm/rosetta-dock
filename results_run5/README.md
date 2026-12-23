# Run 5, the basic patch is not a site, job 7215816

The DefA tail 156 to 160 was held to four PtkA surfaces in turn, twenty tasks
of 80 decoys each, 6400 decoys. The criteria were fixed before the run and are
in `RUN5.md`. `analysis/arm_compare.py`.

| Arm | Surface | Kept | Mean dG | Best dG | Mean buried | Converged |
|---|---|---|---|---|---|---|
| patch | 187-192, 214-219 | 550 of 1600 | 0.02 | -18.59 | 876 | no |
| c1 | 106-111, 130-135 | 541 of 1600 | 3.05 | -15.42 | 754 | no |
| c2 | 39-44, 203-208 | 550 of 1600 | -0.63 | -18.49 | 804 | no |
| c3 | 94-99, 110-115 | 466 of 1600 | -1.58 | -20.68 | 735 | yes |

The restraint was satisfied, constraint energy below 1.0 REU in 482, 469, 474
and 407 of the kept poses, so no arm reached its numbers by ignoring where it
was told to hold the tail.

## The patch fails every criterion it was given

It does not converge. Its largest cluster holds eight poses from five tasks
against the ten from five that was required. The only arm that converged is
c3, a control, and its converged cluster scores -5.57.

It is not the best. c3 reached -20.68 and c2 -18.49 against the patch's
-18.59.

## Why its raw numbers looked better

| Arm | Best fifty, mean dG | Best fifty, mean buried surface | dG per 100 square A |
|---|---|---|---|
| patch | -12.93 | 1146 | -1.22 |
| c1 | -10.21 | 910 | -1.21 |
| c2 | -12.58 | 1082 | -1.28 |
| c3 | -11.07 | 955 | -1.26 |

Interface energy per unit of buried surface is the same on all four surfaces,
-1.21 to -1.28 REU per 100 square A, a spread of 6 percent. The patch scores
better in raw energy because it buries more surface, and it buries more
surface because it is the most exposed part of the protein. Nothing about it
is specific to DefA.

## What this settles

The run 4 enrichment of the DefA tail on the basic patch is explained by
exposure. Holding the tail on any exposed surface of this size produces the
same interfaces at the same energy per square A.

More generally, at this level of sampling the score behaves as a buried
surface function. It ranks poses by how much they bury, not by where they
bury it, so neither run 4 nor run 5 can name a binding site, and more decoys
of the same kind would not change that.
