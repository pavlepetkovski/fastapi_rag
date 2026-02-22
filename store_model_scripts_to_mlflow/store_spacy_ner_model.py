import os
import mlflow
import spacy
from dotenv import load_dotenv
from mlflow import MlflowClient

from store_model_scripts_to_mlflow.register_model_util import register_model

if __name__ == '__main__':
    load_dotenv()
    MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    client = MlflowClient()
    nlp = spacy.load("en_core_web_sm")

    EXPERIMENT_NAME = "storing_spacy_ner_model"
    mlflow.set_experiment(EXPERIMENT_NAME)

    with mlflow.start_run() as run:
        mlflow.spacy.log_model(spacy_model=nlp, artifact_path="model")

        run_id = run.info.run_id
        model_uri = f"runs:/{run_id}/model"

        version = register_model(client=client, model_name="ner_model", model_uri=model_uri,
                                 tags={"framework": "spaCy", "type": "NER", "language": "en", "name": "en_core_web_sm"})

        print(f"Registered NER version {version}")
