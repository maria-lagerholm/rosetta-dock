# Fix for review

Run 1 is withdrawn and its files are removed. The defect it was built on is
fixed below. Nothing has been rerun. Review this, then the production array
goes back on the queue.

## What was wrong

`OCS.params` was passed with `-extra_res_fa` only. The low resolution stage of
`DockingProtocol` switches the pose to the centroid residue type set, which
held no OCS, so Rosetta substituted a generic `pdb_OCS` with no polymer
connections. Residue 90 came back from the switch detached from the chain.

Isolated with `SwitchResidueTypeSetMover` on a loaded pose, no docking
involved.

| Stage | Gly89 C to OCS90 N | OCS90 C to Leu91 N | Residue 90 type |
| --- | ---: | ---: | --- |
| after `pose_from_pdb` | 1.384 A | 1.388 A | OCS |
| after `DockingPrepackProtocol` | 1.384 A | 1.388 A | OCS |
| after switch to centroid | 2.286 A | 3.697 A | `pdb_OCS` |
| after switch back to full atom | 2.323 A | 3.710 A | OCS |

A [reference peptide C to N distance](https://www.ruppweb.org/Xray/tutorial/engtabl.html)
is about 1.33 A. The run 1 output values of 2.323 and 3.710 A are reproduced
exactly, so the switch accounts for the whole defect.

The warning that atom type `S` on `SG` has no centroid equivalent was a symptom
of the same missing type, not a separate issue.

## Second defect, found with it

The three oxygen `ICOOR_INTERNAL` lines in `params/OCS.params` carried the
opposite torsion sign to Rosetta's convention, so the sulfonate was mirrored
whenever it was rebuilt. Caught by computing CB from the MD structure with the
same function, which returned +128.0 degrees where
`fa_standard/residue_types/l-caa/CYS.params` gives -121.6.

## What changed

`params/OCS_cen.params`, new, built from
`centroid/residue_types/l-caa/CYS.params` with `AA UNK`, `BACKBONE_AA CYS`,
`NET_FORMAL_CHARGE -1` and `CEN_ASP` as the centroid atom type. The `CEN`
internal coordinates are the CYS values unchanged. Derived from the MD they
came out at 147 degrees from N, far outside the 108 to 113 degree range every
canonical residue sits in, so the standard values were kept instead. `CEN`
carries zero LJ radius and the residue is `AA UNK`, so it acts only as
`NBR_ATOM`.

`params/OCS.params`, the three oxygen torsions negated.

`scripts/dock.py`, splits `input/*_cen.params` off and passes them with
`-extra_res_cen`, and reads `get_last_move_status()` against `MS_SUCCESS`
alongside `pose.is_fullatom()`. It now exits with a message when a full atom
params file has no `_cen` partner, instead of carrying on without one. The
first version of this fix left that path silent, so a clean notebook run would
have rebuilt the original defect.

Notebook Step 6d, new, builds `OCS_cen.params` on the cluster. Step 6e copies
both files into `input/`, where it copied only `OCS.params` before.

Notebook Step 6c, the torsion sign negated there too. The cell still carried
the original sign, so rerunning it would have regenerated the mirrored
sulfonate over the corrected file. It now also refuses to continue if CB
measured off the MD lands more than 30 degrees from the CYS value, and no
longer duplicates `NET_FORMAL_CHARGE` when run twice. Verified by rebuilding
from `ocs_poly.sdf` through Steps 6b and 6c on the cluster, which reproduces
the committed `params/OCS.params` byte for byte.

## Evidence it works

Switch test above, rerun with both params files: 1.384 and 1.388 A at every
stage, S to O at 1.434, 1.478 and 1.401 A before and after, no warning.

Pilot job 7163062, 4 tasks of 10 attempts, in `$ROOT/rosetta/pilot`, separate
from any earlier run. 17 decoys kept of 40. All 17 have every DefA peptide
bond between 1.20 and 1.50 A. Total ref2015 score moved from about -200 to
about -590 REU, which is the repulsion the broken residue was adding.

Best pilot decoy `1_9.pdb`, interface dG -14.16 REU, buried SASA 1650.8 A^2,
constraint energy 0.0.

## Fixed: AA UNK read past the end of the docking tables

Verified against
[protocols/scoring/InterchainPotential.cc](https://github.com/RosettaCommons/rosetta/blob/main/source/src/protocols/scoring/InterchainPotential.cc).
Both tables are sized to the twenty canonical amino acids,
`core::Size const max_aa( 20 ); // just the standard aa's for now`, and then
indexed directly as `interchain_env_log_( rsd.aa(), env )` and
`interchain_pair_log_( rsd1.aa(), rsd2.aa() )`. Neither read is bounds checked.
The only guard on either path is `rsd.is_protein()`, which OCS passes.

`aa_unk` is index 100 against `num_canonical_aas` of 20, confirmed at runtime.
So the shipped centroid type read 80 past the end of the env array on every
residue 90 evaluation, and out of range in the pair array for every partner.
This is undefined behaviour, not an approximation. The `interchain_pair` value
of 1.750 reported earlier, matching neither ASP nor CYS, was a garbage read.

It affected the low resolution stage, which decides which decoys survive the
filter, so it affected which poses exist at all, in run 1 and in pilot 7163062.

`params/OCS_cen.params` now declares `AA ASP`. ASP is the nearest of the
twenty, a charged group of about the same size, the same reason the full atom
file gives the three oxygens the carboxylate types `OOC` and `OC`. That is an
approximation and it is documented as one in notebook Step 6d.

The full atom file keeps `AA UNK`. That is safe there because `BACKBONE_AA CYS`
and `ROTAMER_AA CYS` redirect the lookups keyed by amino acid.

`scripts/dock.py` now switches the starting pose to centroid once before
docking and exits if any residue is `is_protein()` with `aa()` above
`num_canonical_aas`. Tested by restoring `AA UNK`, which stops the run with
`residue OCS at 327 is protein with aa() 100, outside the 20 the docking
tables hold`.

Measured for residue 90 in centroid mode, before and after, against the same
pose read as plain CYS.

| Term on residue 90 | `AA UNK`, out of range | `AA ASP`, as shipped now | CYS control |
| --- | ---: | ---: | ---: |
| `interchain_env` | 0.000 | 0.287 | |
| `interchain_pair` | 1.750 | -0.480 | |
| `interchain_vdw` | 22.329 | 22.329 | |
| `interchain_cen` residue total | 24.079 | 22.136 | 21.909 |
| `env` | 0.000 | 1.594 | |
| `pair` | 0.000 | -2.476 | |
| `cbeta` | 0.000 | 0.610 | |
| `score3` residue total | 17.863 | 18.810 | 18.955 |

Pilot 7163062 is withdrawn with run 1. Its decoys passed a filter scored with
the out of range read.

## Sensitivity control, ASP against CYS

Two matched pilots, same inputs, same script, 8 tasks of 10 attempts each,
differing only in the `AA` line of the centroid file. Jobs 7164329 and 7164330.

| | `AA ASP` | `AA CYS` |
| --- | ---: | ---: |
| kept of 80 attempts | 42 | 34 |
| poses with a broken peptide bond | 0 | 0 |
| best interface dG, REU | -12.33 | -12.03 |
| median interface dG, REU | -3.67 | -3.33 |
| tail 156 to 160 on basic patch 189/192/199/217/221 | 1 | 5 |
| tail 156 to 160 on activation loop 87 to 96 | 2 | 3 |

The concern was that ASP would bias docking toward basic surfaces. It did not
in this test. ASP gave fewer basic patch contacts than CYS, 1 against 5, which
is the opposite direction. With 42 and 34 poses those counts carry no weight
either way, so the honest reading is that the control does not show a bias,
not that it rules one out. Best and median interface dG agree to within 0.4
REU, and the keep rate differs by 8 decoys of 80.

ASP is kept, on the chemistry rather than on these counts. A repeat at
production size would settle the contact question if it matters later.

## Not addressed

HSP132 falls back to `HIS_D` and loses its +1 charge. `-pH_mode` is what makes
`HIS_P` exist, but it also lets the packer re-pick protonation during the run,
which overwrote the table in testing. B136 reads back as `HIS_D` where the MD
asked for `HIS`.

ADP and the magnesium are absent. `KEEP_COFACTORS` is `False`.

The contact counts of 113 and 57 poses came from run 1 and are withdrawn.

`analysis/tail_contacts.py` and `analysis/tail_site_contacts.py` still read a
cluster layout and return nothing in a checkout. `tail_contacts.py` starts the
tail at 140, `tail_site_contacts.py` at 156.

The quoted heredocs in notebook Steps 6b and 6c leave `$ROOT` literal.

## Run 3, unrestrained control, proposed

Run 2 restrained DefA 95, 150 and 152 to 76 PtkA residues. Those 76 are the PtkA surface at relative accessibility above 0.4 with pLDDT above 70, inherited from the HADDOCK notebook, so the restraint covered most of the protein and barely narrowed the search. The three DefA residues are known from mutagenesis to be needed for binding, which does not mean they touch PtkA.

Run 3 repeats run 2 with no restraint in sampling or scoring and everything else identical, the same `input/complex.pdb` with OCS at residue 90, the same params, 40 tasks times 80 decoys. `scripts/dock.py` takes `free` as its third argument for this.

```
python scripts/dock.py <task> 80 free
```

In that mode no constraint file is written, `DockingProtocol.set_use_constraints` is false, the constraint weight is 0, and `atom_pair_constraint` is left at its ref2015 weight of 0 in the score function.

Both runs are then clustered separately by PtkA contact fingerprint, Jaccard 0.5, with `analysis/interface_clusters.py`, which reports cluster size, best interface dG, which of DefA 95, 150 and 152 touch PtkA, and where the tail 156 to 160 lands against both candidate sites.

Run 2 stays as the restrained control and is not deleted.

## Lysine 59 clash introduced by the docking protocol, open

The receptor leaves `input/complex.pdb` clean and arrives at every saved pose
clashing. Measured on the cluster input and on all eight archived refinement
structures.

| Atom pair | input/complex.pdb | every saved pose |
|---|---|---|
| Lys59 NZ to Asp161 OD1 | 3.34 A | 1.92 A |
| Lys59 CE to Thr162 O | 3.00 A | 2.01 A |

The distance is identical in all eight, so it is set before refinement, in the
centroid round trip or in `DockingPrepackProtocol`, not by docking itself.
Lys59 carries about 66 REU of `fa_rep` in pose 38_11. Lys59 is the Walker A
lysine, so this sits in the ATP site. DefA stays at least 16.5 A from these
three residues in the refinement structures, so it does not explain the
truncation result, but it blocks any quantitative statement about the active
site. Found by the Codex review, verified here.
