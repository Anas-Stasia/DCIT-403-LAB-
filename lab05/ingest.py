import argparse
from pathlib import Path

import chromadb


HERE = Path(__file__).resolve().parent
DOCS = HERE / "docs"
DB = HERE / "db"


def split(text: str, size: int = 500, overlap: int = 100) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("size must be positive and overlap must be between 0 and size")
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def load_chunks(size: int = 500, overlap: int = 100) -> list[dict]:
    chunks = []
    for path in sorted(DOCS.iterdir()):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        for index, chunk in enumerate(split(text, size, overlap)):
            chunks.append({"source": path.name, "index": index, "text": chunk})
    return chunks


def ingest(size: int = 500, overlap: int = 100) -> int:
    chunks = load_chunks(size, overlap)
    client = chromadb.PersistentClient(path=str(DB))
    collection = client.get_or_create_collection("clinic")
    collection.delete(where={"source": {"$ne": ""}})
    collection.upsert(
        ids=[f"{chunk['source']}-{chunk['index']}" for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{"source": chunk["source"]} for chunk in chunks],
    )
    print(f"{len(chunks)} chunks stored")
    return len(chunks)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, default=500)
    parser.add_argument("--overlap", type=int, default=100)
    args = parser.parse_args()
    ingest(args.size, args.overlap)


if __name__ == "__main__":
    main()
