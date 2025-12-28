from langchain_huggingface import HuggingFaceEmbeddings  # :contentReference[oaicite:8]{index=8}

from .settings import (
    EMBED_PROVIDER,
    EMBED_MODEL,
    EMBED_DEVICE,
)


def make_embeddings():
    """
    Create an Embeddings object based on EMBED_PROVIDER.

    Right now we only support HuggingFace (open source),
    but you can add other providers later.
    """
    if EMBED_PROVIDER == "huggingface":
        print(
            f"[EMBED] Using HuggingFaceEmbeddings: "
            f"model={EMBED_MODEL}, device={EMBED_DEVICE}"
        )
        return HuggingFaceEmbeddings(
            model_name=EMBED_MODEL,
            model_kwargs={"device": EMBED_DEVICE},
            encode_kwargs={"normalize_embeddings": True},  # BGE likes normalized vectors :contentReference[oaicite:9]{index=9}
        )

    raise ValueError(f"Unknown EMBED_PROVIDER: {EMBED_PROVIDER}")
