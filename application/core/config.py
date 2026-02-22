import os
import openai
import yaml
from dotenv import load_dotenv

# Load .env file automatically
load_dotenv()
config_file_location = "application/core/config.yml"

# Access variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")

openai.api_key = OPENAI_API_KEY

# Get configuration from yaml
with open(config_file_location, 'r') as file:
    yaml_config = yaml.safe_load(file)


def get_embedding_model_name_and_version():
    return yaml_config["models"]["embeding"]["name"], yaml_config["models"]["embeding"]["version"]


def get_rag_prompt_name_and_version():
    return yaml_config["prompts"]["rag_prompt"]["name"], yaml_config["prompts"]["rag_prompt"]["version"]


def get_ner_model_name_and_version():
    return yaml_config["models"]["ner"]["name"], yaml_config["models"]["ner"]["version"]


def get_ner_entity_labels_to_be_excluded():
    return list(yaml_config["models"]["ner"]["exclude_entity_labels"])


def get_openai_model_settings():
    return (yaml_config["models"]["openai"]["name"], yaml_config["models"]["openai"]["max_tokens"],
            yaml_config["models"]["openai"]["temperature"])


def get_rate_limiter_rpm():
    return yaml_config["rate_limiter"]["requests_per_minute"]
