from typing import Literal

from langchain_groq import ChatGroq                     # Groq Llama models :contentReference[oaicite:10]{index=10}
from langchain_google_genai import ChatGoogleGenerativeAI  # Gemini :contentReference[oaicite:11]{index=11}
from langchain_openai import ChatOpenAI                 # OpenRouter via OpenAI-compatible API :contentReference[oaicite:12]{index=12}

from .settings import (
    LLM_PROVIDER,
    GROQ_API_KEY,
    GROQ_MODEL,
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    OPENROUTER_MODEL,
)


def make_llm():
    """
    Return a LangChain ChatModel depending on LLM_PROVIDER.

    - "groq"       -> Groq Llama 3.x
    - "gemini"     -> Google Gemini
    - "openrouter" -> OpenRouter (any OSS model, using OpenAI-compatible API)
    """
    provider: Literal["groq", "gemini", "openrouter"] = LLM_PROVIDER  # for type hint

    if provider == "groq":
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is missing in .env")
        print(f"[LLM] Using Groq: model={GROQ_MODEL}")
        return ChatGroq(
            model=GROQ_MODEL,
            api_key=GROQ_API_KEY,
            temperature=0.1,
        )

    if provider == "gemini":
        if not GOOGLE_API_KEY:
            raise RuntimeError("GOOGLE_API_KEY is missing in .env")
        print(f"[LLM] Using Gemini: model={GEMINI_MODEL}")
        return ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=0.1,
        )

    if provider == "openrouter":
        if not OPENROUTER_API_KEY:
            raise RuntimeError("OPENROUTER_API_KEY is missing in .env")
        print(f"[LLM] Using OpenRouter: model={OPENROUTER_MODEL}")
        return ChatOpenAI(
            # NOTE: this is just a client wrapper, not OpenAI’s own API
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
            model=OPENROUTER_MODEL,
            temperature=0.1,
        )

    raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER}")
