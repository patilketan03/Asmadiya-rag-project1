# services/llm.py
import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_answer(context: str, query: str):
    """
    Generate answer from Groq LLM using context
    """
    prompt = f"""
    Answer the question based on the context below:

    Context:
    {context}

    Question:
    {query}

    Answer in short:
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content