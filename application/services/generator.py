import openai


def generate_text(prompt: str, model: str = "gpt-3.5-turbo", max_tokens: int = 500,
                  temperature: float = 0.0) -> str:

    response = openai.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are an AI assistant helping with documents and invoices."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=max_tokens,
        temperature=temperature,
    )

    return response.choices[0].message.content

