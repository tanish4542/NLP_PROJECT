"""
Gemini LLM integration for generating AI answers.
"""
import os
from typing import Optional

import google.generativeai as genai

from cache import cache

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')


class GeminiUnavailable(Exception):
    """Raised when Gemini cannot provide an answer."""


def initialize_gemini():
    """Initialize Gemini API client."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable not set")
    genai.configure(api_key=GEMINI_API_KEY)


def get_ai_answer(query: str, context_documents: Optional[list] = None) -> str:
    """
    Get a 1-2 paragraph AI answer from Gemini for the query.
    Raises GeminiUnavailable if Gemini cannot respond.
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable not set")

    context_documents = context_documents or []
    context_signature = "|".join(
        f"{document.get('title', '')}:{document.get('url', '')}:{(document.get('snippet') or document.get('text') or '')[:300]}"
        for document in context_documents[:5]
    )
    cache_value = f"{query}|context={context_signature}"
    cached = cache.get('gemini', cache_value)
    if cached:
        return cached

    try:
        initialize_gemini()
        model = genai.GenerativeModel('models/gemini-2.5-flash')

        context_lines = []
        for index, document in enumerate(context_documents[:5], start=1):
            title = document.get("title") or "Retrieved document"
            url = document.get("url")
            content = document.get("snippet") or document.get("text") or ""
            content = content[:600]
            context_lines.append(
                f"[Source {index}] Title: {title}\nURL: {url or 'not provided'}\nContent: {content}"
            )
        context_block = "\n\n".join(context_lines)
        if context_block:
            prompt = (
                "You are helping a student use retrieved search context.\n"
                f"User question: {query}\n\n"
                "Retrieved context:\n"
                f"{context_block}\n\n"
                "Answer in 1-2 short paragraphs (3-6 sentences total).\n"
                "Use the retrieved context where it is sufficient.\n"
                "Do not invent citations or URLs.\n"
                "Clearly say when the context is insufficient and encourage the student "
                "to verify details in the listed sources."
            )
        else:
            prompt = (
                "You are writing a concise explanation for a student researching a topic.\n"
                f"Topic: {query}\n\n"
                "No retrieved search context is available.\n"
                "Write 1-2 short paragraphs (3-6 sentences total), clearly distinguish "
                "general knowledge from retrieved evidence, do not invent citations or URLs, "
                "and encourage verification."
            )

        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.4,
                "max_output_tokens": 256,
            },
            request_options={"timeout": 7},
        )

        answer = (response.text or "").strip()
        if not answer:
            raise GeminiUnavailable("Gemini returned an empty response.")

        # Add source suggestion
        if context_documents:
            answer += "\n\nThis answer was informed by the retrieved results shown below."
        else:
            answer += "\n\nNo retrieved documents were available; this is general guidance, not a sourced conclusion."

        # Cache the answer
        cache.set('gemini', cache_value, answer)

        return answer
    except GeminiUnavailable:
        raise
    except Exception as e:
        error_msg = str(e)
        lower_err = error_msg.lower()
        if any(keyword in lower_err for keyword in ["dns", "timeout", "503", "network", "unavailable"]):
            raise GeminiUnavailable("Gemini API network timeout or DNS error.") from e
        raise GeminiUnavailable(f"Gemini API error: {error_msg}") from e
