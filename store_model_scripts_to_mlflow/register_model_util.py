import mlflow
from mlflow import MlflowClient


def register_model(client: MlflowClient, model_name: str, model_uri: str, tags: dict | None = None):
    result = mlflow.register_model(model_uri=model_uri, name=model_name)

    if tags:
        for k, v in tags.items():
            client.set_model_version_tag(name=model_name, version=result.version, key=k, value=v)

    return result.version
