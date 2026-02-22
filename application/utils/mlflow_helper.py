import mlflow
from mlflow.tracking import MlflowClient
from contextlib import contextmanager

client = MlflowClient()


@contextmanager
def mlflow_run(experiment_name: str, run_name: str, tags: dict | None = None, ):
    mlflow.set_experiment(experiment_name)

    with mlflow.start_run(run_name=run_name):
        if tags:
            mlflow.set_tags(tags)
        yield


def register_model(model_name: str, model_uri: str, tags: dict | None = None):
    result = mlflow.register_model(model_uri=model_uri, name=model_name)

    if tags:
        for k, v in tags.items():
            client.set_model_version_tag(name=model_name, version=result.version, key=k, value=v)

    return result.version


def load_sentence_transformer_from_mlflow(model_name: str, version: str):
    return mlflow.sentence_transformers.load_model(f"models:/{model_name}/{version}")


def load_spacy_from_mlflow(model_name: str, version: str):
    return mlflow.spacy.load_model(f"models:/{model_name}/{version}")
