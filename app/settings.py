import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Data paths ─────────────────────────────────────────────
LAWS_REPO_DIR = BASE_DIR / "data" / "laws-repo"
LAWS_CONTENT_DIR = LAWS_REPO_DIR / "laws"

INDEX_DIR = BASE_DIR / "data" / "index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)

# ── Embeddings config (open source) ────────────────────────
EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "huggingface")
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
EMBED_DEVICE = os.getenv("EMBED_DEVICE", "cpu")

# ── LLM provider selection ─────────────────────────────────
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

# Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")

# OpenRouter (OpenAI-compatible endpoint)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

def debug_print_config():
    print("\n[CONFIG]")
    print(f"BASE_DIR        = {BASE_DIR}")
    print(f"LAWS_REPO_DIR   = {LAWS_REPO_DIR}")
    print(f"LAWS_CONTENT_DIR= {LAWS_CONTENT_DIR}")
    print(f"INDEX_DIR       = {INDEX_DIR}")
    print("--- Embeddings ---")
    print(f"EMBED_PROVIDER  = {EMBED_PROVIDER}")
    print(f"EMBED_MODEL     = {EMBED_MODEL}")
    print(f"EMBED_DEVICE    = {EMBED_DEVICE}")
    print("--- LLM ---")
    print(f"LLM_PROVIDER    = {LLM_PROVIDER}")
    print(f"GROQ_MODEL      = {GROQ_MODEL}")
    print(f"GEMINI_MODEL    = {GEMINI_MODEL}")
    print(f"OPENROUTER_MODEL= {OPENROUTER_MODEL}")
    print(f"GROQ_API_KEY?   = {'YES' if GROQ_API_KEY else 'NO'}")
    print(f"GOOGLE_API_KEY? = {'YES' if GOOGLE_API_KEY else 'NO'}")
    print(f"OPENROUTER_KEY? = {'YES' if OPENROUTER_API_KEY else 'NO'}")
    print("[/CONFIG]\n")
