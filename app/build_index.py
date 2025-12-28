# app/build_index.py

import time
from pathlib import Path
from typing import List

import numpy as np
import faiss
import pickle
from tqdm import tqdm

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from .ingest_laws import load_all_laws
from .settings import INDEX_DIR, debug_print_config
from .embeddings import make_embeddings   # ✅ HuggingFace/BGE embeddings

# -----------------------------
# Step 2: Document Chunking
# -----------------------------

def make_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=2000,
        chunk_overlap=200,
        length_function=len,
    )

def split_documents(docs: List[Document]) -> List[Document]:
    print("\n[STEP 2] CHUNKING DOCUMENTS")
    print("----------------------------------------")
    print(f"[CHUNK] Input documents: {len(docs)}")

    splitter = make_splitter()
    chunks = splitter.split_documents(docs)
    lengths = [len(c.page_content) for c in chunks]
    if lengths:
        avg = sum(lengths) / len(lengths)
        print(f"[CHUNK] Output chunks : {len(chunks)}")
        print(
            f"[CHUNK] Chunk length: min={min(lengths)}, max={max(lengths)}, avg={avg:.1f} chars"
        )
    else:
        print("[CHUNK] No chunks created (something is wrong).")

    return chunks

# -----------------------------
# Step 3 + 4: Embedding + FAISS
# -----------------------------

def build_and_persist_faiss(
    docs: List[Document],
    index_name: str = "laws_faiss",
) -> Path:
    """
    Full pipeline:
    1) chunking docs
    2) embedding chunks (with tqdm progress bar)
    3) building FAISS index (batched)
    4) saving index + chunks
    """
    start_total = time.perf_counter()

    # Step 2: chunk
    chunks = split_documents(docs)

    # Step 3: embeddings
    print("\n[STEP 3] CREATING EMBEDDINGS + FAISS INDEX (Custom)")
    print("--------------------------------------------")
    print(f"[EMBED] Total chunks to embed: {len(chunks)}")

    embed_model = make_embeddings()  # HuggingFace / BGE
    texts = [c.page_content for c in chunks]
    batch_size = 64
    all_vectors = []

    print("\n[EMBED] Embedding in batches...\n")
    for i in tqdm(range(0, len(texts), batch_size), desc="Embedding", ncols=100):
        batch = texts[i:i+batch_size]
        vecs = embed_model.embed_documents(batch)
        all_vectors.extend(vecs)

    embeddings = np.array(all_vectors).astype("float32")
    print(f"\n[EMBED] Embedding shape: {embeddings.shape}")

    # Step 3b: FAISS Index
    print("\n[FAISS] Building index...\n")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)

    for i in tqdm(range(0, len(embeddings), batch_size), desc="Adding to FAISS", ncols=100):
        index.add(embeddings[i:i+batch_size])

    print("\n[FAISS] Index build complete.")

    # Step 4: save index + chunks
    print("\n[STEP 4] SAVING INDEX TO DISK")
    print("--------------------------------------------")
    save_path = INDEX_DIR / index_name
    save_path.mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(save_path / "laws.index"))

    with open(save_path / "chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)

    total_elapsed = time.perf_counter() - start_total
    print(f"[INDEX] Save completed in {total_elapsed:.1f} seconds ✅")
    print(f"[INDEX] FAISS index + chunks saved at: {save_path}")

    return save_path

# -----------------------------
# Main execution
# -----------------------------

if __name__ == "__main__":
    print("\n[STEP 0] CONFIGURATION")
    print("----------------------------------------")
    debug_print_config()

    # Step 1: load raw laws
    print("[STEP 1] LOADING RAW MDX LAWS")
    print("----------------------------------------")
    t_load_start = time.perf_counter()
    docs = load_all_laws()
    t_load_end = time.perf_counter()
    print(
        f"[INGEST] Loaded {len(docs)} documents in "
        f"{(t_load_end - t_load_start):.1f} seconds."
    )

    # Step 2–4: build index
    path = build_and_persist_faiss(docs)
    print(f"[TEST] Index stored at: {path}\n")
