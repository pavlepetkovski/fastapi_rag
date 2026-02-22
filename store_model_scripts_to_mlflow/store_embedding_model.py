import mlflow
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from mlflow import MlflowClient

from store_model_scripts_to_mlflow.register_model_util import register_model



if __name__ == "__main__":
    load_dotenv()
    MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    client = MlflowClient()
    model = SentenceTransformer("all-MiniLM-L6-v2")
    EXPERIMENT_NAME = "storing_embeddings"
    mlflow.set_experiment(EXPERIMENT_NAME)

    with mlflow.start_run() as run:
        mlflow.sentence_transformers.log_model(model=model, artifact_path="model")

        run_id = run.info.run_id
        model_uri = f"runs:/{run_id}/model"

    version = register_model(client=client, model_name="embedding_model", model_uri=model_uri,
                             tags={"framework": "sentence-transformers", "type": "embedding", "dim": "384",
                                   "name": "all-MiniLM-L6-v2"})

    print(f"Registered embedding_model version {version}")
