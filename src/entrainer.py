import sys
import yaml
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv') # entree : sortie de l'etape 1
X, y = tr.drop(columns='fraude'), tr['fraude']
m = RandomForestClassifier(
    n_estimators=p['n_estimators'],
    max_depth=p['max_depth'],
    random_state=42
).fit(X, y)
joblib.dump(m, 'models/model.pkl') # sortie : l'artefact modele
print('entrainement : modele ecrit dans models/model.pkl')
