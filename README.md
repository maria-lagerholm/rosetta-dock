# rosetta-dock

Docking of DefA to PtkA with RosettaDock on Arrhenius, driven from Google Colab.

Open the notebook in Colab: https://colab.research.google.com/github/maria-lagerholm/rosetta-dock/blob/main/rosetta_docking.ipynb

Set three Colab secrets before you run it: CLUSTER_USER, ACCOUNT, ROOT. They are the same secrets the HADDOCK3 and molecular dynamics notebooks use.

The run lives in $ROOT/rosetta on the cluster, so it never touches the HADDOCK3 run in $ROOT/docking or the molecular dynamics runs in $ROOT/CHARMM36m. It reads the prepared PtkA file from $ROOT/docking/ptka and the DefA shape from $ROOT/CHARMM36m/pooled_ocs90.

Three differences from the HADDOCK3 run, each marked in the notebook. ADP and the magnesium are dropped, because Rosetta holds no parameter file for ADP. Residue 90 is plain CYS, not CYM, so its negative charge is lost. The cofactor restraints are gone, because Rosetta moves the chains as rigid bodies and holds chain A together by construction.
