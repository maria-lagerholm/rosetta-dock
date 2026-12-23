# Run 5, is the basic patch a site or an accident

Run 4 found that the DefA C-terminal tail reaches the PtkA basic patch in 9.3
percent of its best 300 poses against 5.6 percent of all of them. That is a
preference of 1.7 fold on a surface, and run 4 converged on nothing, so it
cannot say whether a good complex exists with the tail there.

Run 5 holds the tail at one surface and lets everything else move, twice, and
compares the two.

| Condition | DefA held | Held to PtkA | Tasks |
|---|---|---|---|
| patch | 156 to 160 | 187 to 192 and 214 to 219 | 1 to 20 |
| control | 156 to 160 | 34 to 45 | 21 to 40 |

PtkA 34 to 45 is the most exposed twelve residue window of the construct that
is not the patch, 112 heavy atom neighbours within 10 A per residue against 95
for the patch. It is not a strawman. Five of its residues, 38 and 41 to 44,
are among the ones most often seen in the best interfaces of run 4.

Every other setting is run 4. Same construct, same params, same protonation,
twenty tasks times 80 decoys each, 3200 decoys in total across the two.

The restraint is the one `dock.py` already writes, an AmbiguousConstraint per
held DefA residue, CA to CA, FLAT_HARMONIC 0.0 1.0 11.0 against every residue
of the target surface.

## What would count as an answer

The patch is a site if its decoys converge, if the best of them score below
the -19.01 run 4 reached without help, and if the control does neither. The
patch is an accident if the control does as well on both counts, because then
holding the tail anywhere exposed produces the same thing.
