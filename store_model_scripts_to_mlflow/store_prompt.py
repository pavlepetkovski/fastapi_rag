import mlflow
import os
from dotenv import load_dotenv


prompt = """
You are an AI assistant helping with documents and invoices. Use the following context to answer the question, if the context 
doesnt provide sufficient information, return answer that you cannot answer the questions with the documents provided. 
The output should be raw text without special formatting characters, just human readable text

Context:
{{context}}

Question:
{{question}}

Answer:
"""
if __name__ == '__main__':
    load_dotenv()
    MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    prompt = mlflow.genai.register_prompt(
        name="rag_qa_prompt",
        template=prompt,
        commit_message="Initial commit",
        tags={
            "task": "rag_qa",
            "language": "en",
        }
    )

    print(f"Created prompt '{prompt.name}' (version {prompt.version})")
