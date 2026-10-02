import json
import os
import sys
import joblib
import pandas as pd
import matplotlib
matplotlib.use('Agg') # pas de fenetre graphique
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score, precision_score, recall_score, ConfusionMatrixDisplay

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

os.makedirs('reports', exist_ok=True)
te = pd.read_csv('data/prepare/test.csv')
X, y = te.drop(columns='fraude'), te['fraude']
m = joblib.load('models/model.pkl')
pred = m.predict(X)
mets = {
    'f1': round(f1_score(y, pred), 4),
    'precision': round(precision_score(y, pred), 4),
    'recall': round(recall_score(y, pred), 4)
}
with open('reports/metrics.json', 'w') as f:
    json.dump(mets, f, indent=2)

ConfusionMatrixDisplay.from_predictions(y, pred)
plt.savefig('reports/confusion.png', dpi=110, bbox_inches='tight')
plt.close()
print('evaluation :', mets)
