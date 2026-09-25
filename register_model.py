import sys
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri('http://127.0.0.1:5000')
client = MlflowClient()

if len(sys.argv) > 1:
    run_id = sys.argv[1]
    print(f"Utilisation du Run ID fourni : {run_id}")
else:
    # Recherche automatique de l'exécution ayant le meilleur score f1_test
    exp = client.get_experiment_by_name('tp1-decouverte')
    if not exp:
        print("Erreur : l'expérience 'tp1-decouverte' n'a pas été trouvée.")
        sys.exit(1)
    runs = client.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=["metrics.f1_test DESC"],
        max_results=1
    )
    if not runs:
        print("Erreur : aucun run trouvé dans 'tp1-decouverte'.")
        sys.exit(1)
    run_id = runs[0].info.run_id
    f1_val = runs[0].data.metrics.get('f1_test', 'N/A')
    print(f"Meilleur run identifié : {runs[0].data.tags.get('mlflow.runName', run_id)} (ID: {run_id}) avec F1 = {f1_val}")

mv = mlflow.register_model(f'runs:/{run_id}/model', 'fraude-tp1')
client.set_registered_model_alias('fraude-tp1', 'production', mv.version)
print(f"Successfully registered model 'fraude-tp1'.")
print(f"version {mv.version} promue en production")
