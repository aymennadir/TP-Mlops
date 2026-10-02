import joblib
import numpy as np
import pandas as pd
import sys
from sklearn.metrics import confusion_matrix

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

COUT_FN, COUT_FP = 1000, 50 # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1] # probabilite de fraude

def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return COUT_FN * fn + COUT_FP * fp, fn, fp

cout_base, fn_base, fp_base = cout(0.50)
print(f'seuil 0.50 : ({cout_base}, {fn_base}, {fp_base}) # {cout_base} MAD : {fn_base} fraudes manquees, {fp_base} fausses alertes')

# Parcours des seuils de 0.05 a 0.95 par pas de 0.01
meilleur_seuil = 0.50
cout_min = cout_base
meilleur_fn = fn_base
meilleur_fp = fp_base

for s in np.arange(0.05, 0.96, 0.01):
    s = round(s, 2)
    c, fn, fp = cout(s)
    if c < cout_min:
        cout_min = c
        meilleur_seuil = s
        meilleur_fn = fn
        meilleur_fp = fp

economie = cout_base - cout_min
print(f"Meilleur seuil : {meilleur_seuil:.2f}")
print(f"Cout minimal   : {cout_min} MAD ({meilleur_fn} fraudes manquees, {meilleur_fp} fausses alertes)")
print(f"Economie       : {economie} MAD (par rapport au seuil 0.50)")
