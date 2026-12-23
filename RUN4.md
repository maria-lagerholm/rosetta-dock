# Run 4, unrestrained global docking of DefA against PtkA 14 to 219

Two changes from run 3, and nothing else.

## The centroid round trip no longer touches the docking pose

`scripts/dock.py` switched `start` to centroid to run `check_amino_acids`, then
switched it back. Centroid carries no side chains, so the return trip rebuilt
every side chain of both partners at a default rotamer and discarded the input
conformations. Traced on the cluster in `rosetta/clash`, job 7210286.

| Stage | Lys59 NZ to Asp161 OD1 | Lys59 CE to Thr162 O |
|---|---|---|
| input/complex.pdb | 3.34 A | 3.00 A |
| after the centroid round trip | 9.00 A | 7.04 A |
| after DockingPrepackProtocol | 1.92 A | 2.01 A |

The 1.92 A clash is present in all 46 archived run 2 and run 3 poses and in all
eight archived refinement structures. Lys59 is the Walker A lysine, so the
defect sits in the ATP site.

The check now runs on a clone. Job 7210373 then measured 3.51 A and 3.00 A
after prepack. `-use_input_sc` changed nothing and was not added.

## PtkA is cut to 14 to 219

Run 3 put its three largest clusters, 108, 98 and 92 poses of 2398, on PtkA 1
to 10 and 225 to 237. Both regions are below pLDDT 70, the two disordered ends
of the AlphaFold model, and an unrestrained global search fills them because
they are exposed and flexible. Low pLDDT says the coordinates are unreliable, not that the residues cannot bind, so this removes them from the search rather than ruling them out. `scripts/trim.py ends`
removes residues 1 to 13 and 220 to 237.

## Not a defect

The input complex scores 587000 REU of `fa_rep` because chains A and B are
superimposed in the file, 1877 heavy atom pairs under 2.2 A between them.
`-docking:randomize1 -docking:randomize2` throws that placement away before
sampling. Each chain on its own has no heavy atom pair under 2.5 A between residues more than one apart.
Nothing was done about it.

## The run

Identical to run 3 otherwise. Forty tasks times 80 decoys, no restraint in
sampling or scoring, same OCS90 params, same protonation table, same DefA.

```
python scripts/dock.py <task> 80 free 14-219
```

`dock.py` now takes the PtkA range as a fourth argument and exits if the pose
it loaded does not match, because `input/complex.pdb` is written by `trim.py`
and read back nowhere else, so the wrong construct would look like the right
one. `trim.py` no longer defaults to `tail`. `run_run4.sh` sets `set -eu`,
refuses to run outside an array, and imports pyrosetta before it starts.

The traces quoted above are archived in `results_prep/`.
