# Run 5, is the basic patch a site or the most exposed surface

Run 4 found the DefA C-terminal tail on the PtkA basic patch in 9.3 percent of
its best 300 poses against 5.0 percent of the remaining 2030, odds ratio 1.95,
one sided Fisher p 0.0032. The twelve residue definition of the patch was
written after looking at run 4, so that p value describes the observation and
cannot confirm it. Run 4 also converged on nothing. Run 5 is the test.

## Design

The DefA tail 156 to 160 is held to one PtkA surface. Everything else moves.
Four arms, twenty tasks of 80 decoys each, 6400 decoys in all.

| Arm | PtkA surface | Neighbours per residue within 10 A | Longest CA to CA |
|---|---|---|---|
| patch | 187 to 192 and 214 to 219 | 95 | 20.5 A |
| c1 | 106 to 111 and 130 to 135 | 108 | 20.8 A |
| c2 | 39 to 44 and 203 to 208 | 108 | 22.7 A |
| c3 | 94 to 99 and 110 to 115 | 121 | 21.1 A |

Every arm is two segments of six, like the patch, and every arm spans about
the same distance, so the 11 A restraint has the same geometric freedom in
each.

## The confound that cannot be removed

The basic patch is the most exposed surface of this construct. No pair of six
residue segments anywhere else reaches 95 neighbours per residue, and the best
available is 108. Exposure therefore cannot be matched, only spanned. The
three controls run from 108 to 121 so the result can be read against exposure
rather than against a single matched surface. If the patch does no better than
the trend its exposure predicts, the run 4 enrichment is explained by exposure.

## Prespecified, before the run

A cluster is a set of poses within Jaccard 0.3 of a head pose on the set of
residue pairs within 5.0 A, which is `analysis/pair_clusters.py` unchanged.

An arm converges if it produces a cluster of at least ten poses drawn from at
least five different tasks. The task requirement is there because tasks are the
independent units, not poses.

Interface energy is read from `InterfaceAnalyzerMover`, which scores with
ref2015 and no constraint term, so the restraint does not enter the number it
is judged by.

Each arm reports its rejection rate and the constraint energy of its kept
poses, so an arm that converged by ignoring its restraint is visible.

The single best score is not a criterion. It moves with sample size.

## What the answer looks like

The patch is a site if it converges and the controls do not, or if its
converged cluster scores clearly better than theirs once exposure is taken
into account. The patch is the most exposed surface and nothing more if the
controls converge as readily and score as well.

Four surfaces cannot establish specificity against every exposed surface. They
can show whether holding the tail anywhere exposed produces the same thing.
