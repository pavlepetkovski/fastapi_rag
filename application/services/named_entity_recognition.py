from application.core.config import get_ner_model_name_and_version, get_ner_entity_labels_to_be_excluded
from application.utils.mlflow_helper import load_spacy_from_mlflow


def extract_ner(text, nlp_model):
    doc = nlp_model(text)
    excluded_entities = get_ner_entity_labels_to_be_excluded()
    entities = [{"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char} for ent in
                doc.ents if ent.label_ not in excluded_entities]
    return {"text": text, "entities": entities}


model_name, version = get_ner_model_name_and_version()
ner_model = load_spacy_from_mlflow(model_name, version)
