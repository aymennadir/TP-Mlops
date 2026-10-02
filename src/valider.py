import sys
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/transactions.csv'
df = pd.read_csv(fichier)

erreurs = []

# 1. Vérification des montants strictement positifs
if (df['montant'] <= 0).any():
    erreurs.append(f"montants <= 0 : {int((df['montant'] <= 0).sum())} lignes")

# 2. Vérification des colonnes attendues
colonnes_attendues = {'montant', 'anciennete', 'freq_24h', 'nuit', 'fraude'}
colonnes_manquantes = colonnes_attendues - set(df.columns)
if colonnes_manquantes:
    erreurs.append(f"colonnes manquantes : {list(colonnes_manquantes)}")

# 3. Vérification des valeurs manquantes (NaN / null)
nb_na = df.isna().sum().sum()
if nb_na > 0:
    erreurs.append(f"valeurs manquantes : {int(nb_na)}")

# 4. Vérification de la variable 'nuit' (binaire 0 ou 1)
if 'nuit' in df.columns:
    if not df['nuit'].dropna().isin([0, 1]).all():
        erreurs.append("nuit doit valoir 0 ou 1")

# 5. Vérification de freq_24h >= 1
if 'freq_24h' in df.columns:
    if (df['freq_24h'] < 1).any():
        erreurs.append(f"freq_24h < 1 : {int((df['freq_24h'] < 1).sum())} lignes")

# 6. Vérification du taux de fraude (doit être entre 1 % et 50 %)
if 'fraude' in df.columns:
    taux = df['fraude'].mean()
    if not (0.01 <= taux <= 0.50):
        erreurs.append(f"taux de fraude aberrant : {taux:.1%}")

if erreurs:
    print('VALIDATION ECHOUEE')
    for e in erreurs:
        print(' -', e)
    sys.exit(1)

print(f'validation OK : {len(df)} lignes, taux de fraude {df.fraude.mean():.1%}')
