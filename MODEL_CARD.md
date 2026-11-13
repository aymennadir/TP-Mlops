# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Donnees : version v1 du TP 4 (md5 cf9f6f86). Le modele est lie a l'echelle des montants :
  sur la version v2 (montants x1,3), le meme dossier de 1 800 MAD passe de P = 0,89 a P = 0,67.
  Tout changement d'unite ou d'inflation des montants impose un reentrainement.
- Seulement 4 variables, 5 000 lignes et 568 fraudes : le modele ignore le commercant,
  le pays, l'appareil et l'historique propre du client.
- Equite : les clients recents (anciennete < 24 mois) recoivent environ deux fois plus de
  fausses alertes ; l'anciennete agit comme variable proxy d'un groupe.
- Effets non monotones : sans contrainte, le risque remonte vers 45 mois d'anciennete,
  ce qui n'a pas de justification metier (voir reports/monotonie.png).
- Explications : SHAP (TreeExplainer) est exact pour ce modele ; LIME est instable sur
  anciennete et freq_24h (changement de signe selon la graine) : ne communiquer au client
  que montant et nuit.
- Contrefactuel actionnable : seul "le meme paiement de jour" (P = 0,098) est proposable ;
  baisser le montant sous 530 MAD ou avoir 92 mois d'anciennete ne l'est pas.
- Un garde-fou d'explicabilite (src/flow_xai.py) doit etre execute a chaque reentrainement
  pour detecter une variable connue apres coup (fuite de donnees).
## Revue
Auteurs : binome TP 8 - revue prevue dans 6 mois.
