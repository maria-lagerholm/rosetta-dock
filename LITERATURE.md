# What the literature says about the site DefA should bind

PtkA here is the 237 residue BY-kinase of *Bacillus subtilis*, not the *Mycobacterium tuberculosis* protein of the same name. The sequence of chain A in `results/input_complex.pdb` carries the Walker A motif GEGKSTT at residue 56 and the C-terminal tyrosine cluster YGYYG at 225, and the numbering matches the native protein.

## The activator site is the ATP binding pocket

TkmA activates PtkA by binding there, and DefA inhibits by taking the same place. The PNAS 2024 study states it directly, [Rafael Garcia et al., PNAS 121:e2321890121](https://pmc.ncbi.nlm.nih.gov/articles/PMC11194573).

> The tight interaction of the DefA C-terminal α-helix with the ATP binding site of PtkA blocks access to TkmA, which normally activates PtkA.

The same arrangement is seen in the homologue CapB, activated by CapA, [Olivares-Illana et al., PLoS Biol 6:e143](https://pmc.ncbi.nlm.nih.gov/articles/PMC2443188).

> The C terminus of CapA possesses an α-helix, followed by a β-sheet, which both interact with the ATP binding site of CapB.

DefA carries the helix but not the sheet.

## The contacts the paper names

| DefA residue | PtkA partner |
|---|---|
| Asn95 | the head group of bound ADP |
| Tyr150 | Thr19, Phe94, ADP |
| Glu152 | Thr88, Thr91, on the loop covering the active site |

Each of the three is required. N95T, Y150F and E152K each abolished the interaction in vivo and each lost inhibition in vitro.

The paper calls residue 95 asparagine in the abstract and aspartic acid in the docking section. The mutant is N95T, so asparagine is the reading to use.

## The C-terminal helix

Removing only residues 156 to 160 was enough to lose the protective effect in vivo and the inhibition in vitro. The helix is the part that occupies the ATP pocket, and it is highly negatively charged.

## Consequences for this repo

The basic patch 189/192/199/217/221 is not the activator site and should be dropped as a candidate. The site is the ATP pocket, Walker A 56 to 63 with the catalytic Lys59, together with the active site loop 88 to 94 and Thr19.

The run 2 restraint tied DefA 95/150/152 to 76 residues covering most of the PtkA surface, so it did not select that pocket.

ADP and magnesium are absent from `input/complex.pdb`, `KEEP_COFACTORS` is false. Asn95 and Tyr150 are reported to contact ADP, so the pocket is empty and wider than the real one in every pose produced so far.

PtkA activity is not needed for DefA to bind, since the catalytically dead K59M mutant still interacted. The empty pocket is therefore a geometric problem, not a chemical one.

## Proposed runs

| Run | Restraint |
|---|---|
| 2, done | DefA 95/150/152 to 76 exposed PtkA residues |
| 3 | none |
| 4 | DefA 150 to PtkA 19 and 94, DefA 152 to PtkA 88 and 91, DefA 95 to the Walker A loop 56 to 63 |

Run 4 is the published interface stated as restraints. Run 3 tests whether the same interface appears without being asked for.
