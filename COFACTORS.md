# ADP and magnesium

## Why ADP is built and not loaded

The Rosetta 2026.29 database has no ADP. `has_name("ADP")` is false in both residue type sets. It has ATP, in `fa_standard/residue_types/coenzymes/ATP.params`, and that file carries no `NET_FORMAL_CHARGE`, so its phosphates are neutral. UDP, the other nucleotide diphosphate in the database, is neutral too.

`scripts/make_adp.py` builds ADP from ATP. It deletes the gamma phosphate with every bond and internal coordinate that names one of its atoms, retypes the bridging oxygen `3OPB` from `ON2` to `ON3` because it becomes terminal, and replaces every partial charge with the CHARMM36 value for ADP from `na.rtp` in the force field used for the molecular dynamics. Those charges sum to exactly −3, which is the state that dominates at pH 7.

Taking the ATP charges and forcing the total to −3 was tried first and rejected. It puts −1.5 on single oxygens.

Columns 1 to 20 of every ATOM line are copied byte for byte from ATP, because Rosetta reads the atom name as a fixed width field. Rebuilding that field by hand once destroyed `OCS.params`.

## The centroid file

A copy of the full atom file is refused with `unrecognized atom_type_name 'Oet2'`. The centroid atom type set holds 17 heavy atom types and has no ether oxygen, so `Oet2` and `Oet3` become `OH`, and the mm type column becomes `X` as the database's own centroid ligand files have it.

## Verification after the round trip

Loaded with `-extra_res_fa ADP.params -extra_res_cen ADP_cen.params`, converted to centroid and back.

| Stage | ADP atoms | Net charge | PA to PB |
|---|---|---|---|
| Input | 41 | −3.000 | 2.856 A |
| Centroid | 41 | | |
| Returned to full atom | 41 | −3.000 | 2.856 A |

Magnesium is the native Rosetta `MG` type in both sets and is not rebuilt.

## The magnesium clash

In `docking/ptka/ptka_AF_chainA_adp_mg.pdb` the magnesium sits 2.08 A from the Lys59 NZ of the Walker A motif. Two cations cannot be that close.

`scripts/fix_cofactor.py` repacks the 25 side chains within 8 A of the metal with the backbone, the ADP and the metal held, then minimises those side chains, then releases the metal jump alone.

| Stage | MG to LYS59 NZ |
|---|---|
| Input | 2.08 A |
| After repacking the side chains | 2.97 A |
| After releasing the metal | 4.23 A |

Repacking alone was not enough. At 2.97 A a lysine hydrogen was still 2.12 A from the metal, so the lysine cannot leave while the magnesium stays where the template put it.

The metal then settles on ADP O2B at 1.77 A and Ser60 OG at 2.10 A. The O2B distance is short against the 2.0 to 2.1 A a magnesium oxygen bond usually measures, so the coordination is plausible but not refined.

## Not done

The docking inputs still carry no cofactors. Building `complex.pdb` from `receptor_fixed.pdb` is the next step and has not been taken. The local refinement running now is full atom only and uses the cofactor free model.
