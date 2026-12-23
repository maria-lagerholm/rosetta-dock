# Where the docking stands, 23 December 2026

No DefA to PtkA pose can be named. Five runs, 15 min of reading below, and
the short version is that the method cannot separate the right answer from an
exposed surface.

## The runs

| Run | What it was | Why it cannot name a pose |
|---|---|---|
| 1 | restrained, full PtkA | OCS90 had no centroid type, every pose had broken peptide bonds, withdrawn |
| 2 | restrained, full PtkA, 3200 decoys | the restraint covered most of the surface, 1382 poses gave 988 clusters, Lys59 clash |
| 3 | unrestrained, full PtkA, 3200 decoys | the three largest clusters sat on the disordered termini, same clash |
| 4 | unrestrained, PtkA 14 to 219, clash fixed, 3200 decoys | 2290 poses gave 2025 clusters, largest four |
| 5 | DefA tail held to four surfaces, 6400 decoys | the candidate surface did not converge, a control did |

Every defect found was traced to its line and fixed before the next run. The
record is in `FIX_FOR_REVIEW.md`, `RUN4.md`, `RUN5.md`, `COFACTORS.md` and the
README of each results folder. Nothing below rests on run 1 or on an
uncorrected run.

## What survives

The DefA C-terminal region is the part that keeps turning up. In run 4, with
nothing restrained, DefA 149, 151, 153 and 154 are among the residues most
often at the interface of the best 100 poses, and that helix carries Tyr150
and Glu152, the two residues whose mutation abolishes binding in the
published mutagenesis. That agreement was not put in by hand.

That is the whole of it. It names a part of DefA, not a part of PtkA, and not
an orientation.

## What does not survive

The 19_41 and 31_78 poses, which agreed to 0.98 A across two independent runs
and looked like the best candidate, are DefA bound to the disordered
C-terminal tail of the PtkA model. Deleting PtkA 220 to 237 and changing
nothing else costs them 80 and 83 percent of their interface energy.

The PtkA basic patch, which run 4 enriched 1.9 fold, failed every test run 5
set it. The enrichment may still be exposure; run 5 did not settle that
either way.

## Why more of the same would not help

The search is not the limit so much as the score. Across the 2107 poses of run
5 the correlation between interface energy and buried surface is -0.11, which
is weak, and the four surfaces tested cannot be told apart by energy per
buried square A. A protocol that cannot rank four surfaces will not pick one
pose out of a hundred thousand.

## What would

1. One or two real distances. Cross-linking mass spectrometry or
   paramagnetic relaxation enhancement, chosen to separate the competing
   orientations rather than to confirm one.
2. The existing mutagenesis used as evidence of involvement only. DefA N95,
   Y150, E152 and the 156 to 160 tail are known to matter. Their PtkA partners
   are not known, they come from a docking model in the same paper.
3. Ensembles rather than one structure. PtkA loop conformations, DefA tail
   conformations, and the ADP and magnesium state resolved first. The params
   are built and verified in `COFACTORS.md` and have never been docked.
4. A second method and a blind set. Information driven docking in HADDOCK3,
   which is the sibling repository, with some measured distances held back,
   and agreement required on recurring residue pairs rather than on energy.
5. A prediction that distinguishes the survivors, tested by reciprocal
   substitution.

Steps 1 and 5 are experiments. Nothing in steps 2 to 4 will produce an answer
on its own, which is the finding.
