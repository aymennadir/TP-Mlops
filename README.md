# Projet « Médicaments » — du référentiel CNOPS au modèle servi

Prédire si un médicament est un **générique (1)** ou un **princeps (0)** à partir de ses prix,
dosage et taux de remboursement. Suivi MLflow, pipeline reproductible, registre, alias, service HTTP.

Toutes les commandes sont pour **PowerShell**, lancées depuis la racine du projet.

## Relancer le projet en trois commandes

```powershell
# 1. Installer les dépendances (dans un venv)
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt

# 2. Démarrer le serveur MLflow (terminal dédié, laissé ouvert)
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts

# 3. Exécuter le pipeline (autre terminal, venv activé)
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mlflow run . --env-manager local --experiment-name medicaments-pipeline
```

Le fichier `data/brut/ref-des-medicaments-cnops-2014.xlsx` doit être présent (téléchargé sur data.gov.ma).

## Toutes les commandes, phase par phase

```powershell
# --- Phase A ---------------------------------------------------------------
Get-Item data\brut\ref-des-medicaments-cnops-2014.xlsx | Select-Object Name, Length
Get-FileHash data\brut\ref-des-medicaments-cnops-2014.xlsx -Algorithm MD5
pip list | Select-String "mlflow|scikit-learn|pandas|openpyxl"
python src/explorer.py        # exploration complète
python src/donnees.py         # contrôle de la fonction de préparation

# --- Phase B (serveur MLflow lancé) ----------------------------------------
python src/comparer.py        # 6 algorithmes, 6 familles -> medicaments-exploration

# --- Phase C ---------------------------------------------------------------
python pipeline.py                                 # accepté (algorithme de params.yaml)
python pipeline.py regression-logistique ; "code de sortie = $LASTEXITCODE"   # refusé, code 1
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mlflow run . --env-manager local --experiment-name medicaments-pipeline
mlflow run . --env-manager local --experiment-name medicaments-pipeline -P algorithme=hist-gradient-boosting-simple

# --- Phase D ---------------------------------------------------------------
python src/registre.py        # versions + F1, alias, description, promotion, retour arrière
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mlflow models serve -m "models:/medicament-generique@production" -p 8000 --env-manager local
# dans un autre terminal :
Invoke-RestMethod -Uri http://127.0.0.1:8000/invocations -Method Post -ContentType "application/json" -InFile reports\requete_valide.json
try { Invoke-RestMethod -Uri http://127.0.0.1:8000/invocations -Method Post -ContentType "application/json" -InFile reports\requete_invalide.json } catch { $_.ErrorDetails.Message }

# --- Bonus -----------------------------------------------------------------
python src/bonus.py           # apport des variables par molécule + GroupShuffleSplit
```

## Arborescence

```
data/brut/        fichier XLSX téléchargé, jamais modifié
data/prepare/     train.csv, test.csv (produits par src/preparer.py)
src/donnees.py    LA fonction unique de préparation (charger, preparer)
src/explorer.py   Phase A    src/comparer.py  Phase B
src/preparer.py, src/entrainer.py, src/evaluer.py   les 3 étapes du pipeline
src/registre.py   Phase D    src/bonus.py     défis bonus
models/ reports/  modèle entraîné, metrics.json, confusion.png, corps de requêtes HTTP
params.yaml       tous les réglages (découpage, algorithme, hyperparamètres, seuil)
pipeline.py       run parent + 3 runs enfants + règle de validation
MLproject         point d'entrée (paramètre -P algorithme=...)
```

## Archive à rendre

Exclure `.venv/`, `mlflow.db`, `mlartifacts/` (et `__pycache__/`).
