# Run 2, restrained, job 7164702

Production array, 40 tasks times 80 decoys, PyRosetta 2026.29, ref2015, DockingProtocol with ambiguous CA to CA site constraints.

Inputs are the committed `params/OCS.params`, `params/OCS_cen.params` and `scripts/dock.py`, md5 identical to the repo at commit a3d76c0.

## Numbers

| Quantity | Value |
|---|---|
| Decoys attempted | 3200 |
| Poses kept | 1382 |
| Poses with a peptide bond outside 1.20 to 1.50 A | 0 |
| Best interface dG | -18.43 REU, pose 33_58 |
| Poses whose DefA tail 156 to 160 contacts the basic patch 189/192/199/217/221 within 5.0 A | 118 |
| Poses whose DefA tail 156 to 160 contacts the activation loop 87 to 96 within 5.0 A | 42 |

Run 1 is withdrawn. Every run 1 pose carried a broken OCS90 backbone, cause and fix in `FIX_FOR_REVIEW.md`.

## Files

| Path | Content |
|---|---|
| `scores.tsv` | All 1382 poses, columns name, total score, interface dG, dSASA, constraint score, sorted by dG |
| `top_poses/` | The 20 lowest dG poses, gzipped |
| `site_poses/` | The site contact representatives named in `site_run2.txt` that are not already in `top_poses/` |
| `site_run2.txt` | Output of `analysis/tail_site_contacts.py` on this run |
| `input_complex.pdb` | The docking input, DefA chain B, PtkA chain A, OCS at residue 90 |
| `run_rosetta.sh` | The submitted job script |
| `slurm_task1.out` | Log of array task 1 |

## Reproducing the checks

Bond geometry, run from the directory holding `poses/`.

```
python3 analysis/bond_check.py poses/*.pdb
```

EXPECTED OUTPUT

```
<name>.pdb: bad peptide bonds: []
```

Site contacts, run from a directory where `results/scores/*.tsv` and `results/poses/*.pdb` exist.

```
python3 analysis/tail_site_contacts.py
```

EXPECTED OUTPUT is `site_run2.txt`.

## Open

Which PtkA site is the activator site is not settled, so both are reported.

Items still not addressed are listed at the end of `FIX_FOR_REVIEW.md`.
