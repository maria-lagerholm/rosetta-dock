# rosetta-dock

Docking of DefA to PtkA with RosettaDock on Arrhenius, driven from Google Colab.

Open the notebook in Colab: https://colab.research.google.com/github/maria-lagerholm/rosetta-dock/blob/main/rosetta_docking.ipynb

Set three Colab secrets before you run it: CLUSTER_USER, ACCOUNT, ROOT. They are the same secrets the HADDOCK3 and molecular dynamics notebooks use.

The run lives in $ROOT/rosetta on the cluster, so it never touches the HADDOCK3 run in $ROOT/docking or the molecular dynamics runs in $ROOT/CHARMM36m. It reads the prepared PtkA file from $ROOT/docking/ptka and the DefA shape from $ROOT/CHARMM36m/pooled_ocs90.

## What the Rosetta database holds

Asked directly, PyRosetta 2026.29 answers as follows. CYS, HIS, HIS_D and MG are known. OCS, CSD, CSO and ADP are not. HIS_P is known only when -pH_mode is on.

So oxidised cysteine, the residue the whole run is about, is not in stock Rosetta. Step 6b builds it as a residue type of its own with molfile_to_params_polymer.py from the public Rosetta source, and dock.py loads it with -extra_res_fa.

ADP is left out. It and the magnesium sit in the kinase active site while the tested sites are on the surface. The absence is a stated limit of the run.

## Protonation

The MD file already carries the forms the simulation settled: OCS at 90, HISH at 132, HISE elsewhere. Rosetta runs OptH by default and would re-pick the histidine tautomer on its own energy, so the notebook writes input/protonation.tsv and dock.py sets those types on the pose with -no_optH, -keep_input_protonation_state and -pH_mode.
