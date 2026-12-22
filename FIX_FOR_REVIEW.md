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

## Open: AA UNK in the centroid file

Measured, not read from source. Residue 90 in centroid mode with the shipped
file, against the same pose with residue 90 read as plain CYS, and against the
same file with `AA ASP` substituted.

| Term on residue 90 | `AA UNK` as shipped | `AA ASP` | CYS control |
| --- | ---: | ---: | ---: |
| `interchain_env` | 0.000 | 0.287 | |
| `interchain_pair` | 1.750 | -0.480 | |
| `interchain_vdw` | 22.329 | 22.329 | |
| `interchain_cen` residue total | 24.079 | 22.136 | 21.909 |
| `env` | 0.000 | 1.594 | |
| `pair` | 0.000 | -2.476 | |
| `cbeta` | 0.000 | 0.610 | |
| `score3` residue total | 17.863 | 18.810 | 18.955 |

`aa()` returns `aa_unk` and `is_protein()` is true, so the residue is scored
rather than skipped. The amino acid keyed terms come back zero for it, while
`interchain_pair` returns 1.750, which matches neither ASP nor CYS. The
difference is about 2 REU on one residue of 397, in the low resolution stage
only, which is the stage that decides which decoys survive the filter.

Not changed. `AA ASP` would populate the terms but asserts that a sulfonate
scores as a carboxylate in the centroid tables, which is an assumption about
the chemistry, not a bug fix.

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
