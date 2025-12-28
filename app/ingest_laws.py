from pathlib import Path
from typing import List
from langchain_core.documents import Document # type: ignore

from .settings import LAWS_CONTENT_DIR, debug_print_config


def load_mdx_file(path: Path) -> str:
    """Read MDX file as text. Keep Markdown & headings; LLM can handle it."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    # Simple clean: normalize line endings and strip leading/trailing whitespace
    text = text.replace("\r\n", "\n").strip()
    return text


def mdx_to_document(path: Path) -> Document:
    """Convert one MDX file into a LangChain Document with metadata."""
    content = load_mdx_file(path)

    # Extract some simple metadata from path
    # e.g: laws/volume-3/the-public-gambling-act-1867.mdx
    volume = path.parts[-2]          # "volume-3"
    slug = path.stem                 # "the-public-gambling-act-1867"

    metadata = {
        "source_path": str(path),
        "volume": volume,
        "slug": slug,
        "law_id": f"{volume}/{slug}",
    }

    return Document(page_content=content, metadata=metadata)


def load_all_laws(root: Path = LAWS_CONTENT_DIR) -> List[Document]:
    """Walk all volumes, load every .mdx into a Document list."""
    print("[INGEST] Starting to load MDX laws...")
    print(f"[INGEST] Root folder: {root}")

    all_files = sorted(root.rglob("*.mdx"))
    print(f"[INGEST] Found {len(all_files)} MDX files.")

    docs: List[Document] = []
    for i, path in enumerate(all_files, start=1):
        doc = mdx_to_document(path)
        docs.append(doc)

        # Log every 50th file so you can see progress
        if i % 50 == 0 or i == len(all_files):
            print(f"[INGEST] Loaded {i}/{len(all_files)} files...")

    print(f"[INGEST] Finished. Total documents: {len(docs)}")
    return docs


if __name__ == "__main__":
    debug_print_config()
    docs = load_all_laws()
    print("[TEST] Example doc metadata:", docs[0].metadata if docs else "NO DOCS")
    print("[TEST] Example doc first 400 chars:\n")
    if docs:
        print(docs[0].page_content[:400])
