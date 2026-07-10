"""
Thin wrapper around the OpenAI chat completion API used to synthesize a
final answer from retrieved context. If no API key is configured, callers
fall back to a extractive-summary style answer built from retrieved chunks
so the app remains fully functional without any external credentials.
"""
from typing import List

from app.config import settings

SYSTEM_PROMPT = (
    "You are a helpful document assistant. Answer the user's question using "
    "ONLY the provided context excerpts. If the answer is not contained in "
    "the context, say you don't have enough information. Cite which source "
    "number(s) you used, e.g. [1], [2]."
)


def is_llm_configured() -> bool:
    return bool(settings.openai_api_key)


def generate_answer(question: str, context_chunks: List[str]) -> str:
    if not is_llm_configured():
        return _fallback_answer(context_chunks)

    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    context_block = "\n\n".join(
        f"[{i + 1}] {chunk}" for i, chunk in enumerate(context_chunks)
    )
    user_prompt = (
        f"Context:\n{context_block}\n\nQuestion: {question}\n\nAnswer:"
    )

    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=600,
    )
    return response.choices[0].message.content.strip()


def _fallback_answer(context_chunks: List[str]) -> str:
    if not context_chunks:
        return (
            "No relevant content was found in the indexed documents for this "
            "question."
        )
    preview = "\n\n".join(f"- {c[:400]}" for c in context_chunks[:3])
    return (
        "No LLM API key is configured, so here are the most relevant excerpts "
        f"retrieved from your documents:\n\n{preview}\n\n"
        "Set OPENAI_API_KEY in your .env file to enable AI-generated answers."
    )
