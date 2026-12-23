# What the tail was worth, job 7211566

The two starting poses were rescored with the bound coordinates held where they
were, once whole, once without PtkA 220 to 237, once without PtkA 1 to 13 as
well. No docking and no minimisation. `InterfaceAnalyzerMover` with
`set_pack_separated(True)` does repack the separated reference, so the number
is the bound pose against a repacked unbound state, as in every other interface
dG in this repository.

| Pose | Construct | Interface dG | Buried surface |
|---|---|---|---|
| 19_41 | full | -15.68 | 1326 |
| 19_41 | 1 to 219 | -3.06 | 738 |
| 19_41 | 14 to 219 | -3.06 | 738 |
| 31_78 | full | -15.90 | 1306 |
| 31_78 | 1 to 219 | -2.72 | 701 |
| 31_78 | 14 to 219 | -2.72 | 701 |

Deleting the C-terminal tail alone removes 80 and 83 percent of the interface
energy of these two poses. The N-terminal region 1 to 13 is worth nothing in
them, which is why the two truncations give the same number.

This separates the deletion from the relaxation. In the paired local redocking
the trimmed conditions fell to about -9 REU, better than the -3 measured here,
so refinement recovers roughly 6 REU after the cut. The starting orientation
itself, minus the tail, is worth about 3 REU over 700 to 740 square A of buried
surface, which is a weak interface, not nothing.

The reading of the paired redocking stands and is now sharper. In 19_41 and
31_78 DefA sits on the disordered C-terminal tail of the PtkA model. The 22 to
42 patch that survives truncation carries almost none of the energy.
