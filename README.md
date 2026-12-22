# rosetta-dock

Docking of DefA to PtkA with Rosetta on Arrhenius, driven from Google Colab.

Started as a copy of docking-haddock-manual. The code still calls HADDOCK3 and is being changed to Rosetta.

Open the notebook in Colab: https://colab.research.google.com/github/maria-lagerholm/rosetta-dock/blob/main/rosetta_docking.ipynb

Set three Colab secrets before you run it: CLUSTER_USER, ACCOUNT, ROOT. They are the same secrets the other notebooks use.

The run lives in $ROOT/rosetta on the cluster, so it never touches the HADDOCK3 run in $ROOT/docking or the molecular dynamics runs in $ROOT/CHARMM36m. It reads the prepared PtkA files from $ROOT/docking/ptka.
