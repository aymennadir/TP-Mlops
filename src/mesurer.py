import os
import json
import time
import statistics
import sys
import joblib
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

os.makedirs('reports', exist_ok=True)
m = joblib.load('models/model.pkl')
X = pd.read_csv('data/prepare/test.csv').drop(columns='fraude')
taille = os.path.getsize('models/model.pkl') / 1e6 # taille en Mo

# Premier appel de chauffe (warmup)
m.predict(X)

t = []
for _ in range(20): # 20 mesures, on garde la mediane
    d = time.perf_counter()
    m.predict(X)
    t.append((time.perf_counter() - d) * 1000)

latence = statistics.median(t) # ms pour les 1 250 lignes
with open('reports/mesures.json', 'w') as f:
    json.dump({'taille_mo': round(taille, 2), 'latence_ms': round(latence, 1)}, f, indent=2)

print(f'taille : {taille:.2f} Mo | latence : {latence:.1f} ms pour {len(X)} lignes')
