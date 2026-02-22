import openai
import mlflow
from application.core.config import get_rag_prompt_name_and_version


def generate_text(prompt: str, model: str = "gpt-3.5-turbo", max_tokens: int = 500,
                  temperature: float = 0.0) -> str:
    response = openai.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are an AI assistant helping with documents and invoices."},
            {"role": "user", "content": prompt}
        ],
        max_completion_tokens=max_tokens,
        temperature=temperature,
    )

    return response.choices[0].message.content


name, version = get_rag_prompt_name_and_version()
rag_qa_prompt = None
if version == 'latest':
    rag_qa_prompt = mlflow.genai.load_prompt(f"prompts:/{name}@latest")
else:
    rag_qa_prompt = mlflow.genai.load_prompt(f"prompts:/{name}/{version}")
