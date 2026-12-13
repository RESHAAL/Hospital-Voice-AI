from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = BASE_DIR / "knowledge_base"
CHROMA_DIR = BASE_DIR / "chroma_db"

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_or_create_collection(
    name="hospital_knowledge",
    metadata={"hnsw:space": "cosine"}
)


def chunk_text(text, chunk_size=1000):
    paragraphs = text.split("\n\n")
    chunks = []
    current = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(current) + len(paragraph) > chunk_size and current:
            chunks.append(current)
            current = ""

        current = f"{current}\n\n{paragraph}".strip()

    if current:
        chunks.append(current)

    return chunks


def ingest_documents():
    documents = []
    metadatas = []
    ids = []

    for file_path in KNOWLEDGE_BASE.rglob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        for index, chunk in enumerate(chunk_text(content)):
            documents.append(chunk)
            metadatas.append({
                "source": str(file_path.relative_to(KNOWLEDGE_BASE))
            })
            ids.append(f"{file_path.stem}_{index}")

    if not documents:
        print("No Markdown documents found.")
        return

    embeddings = model.encode(documents).tolist()

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print(f"Successfully indexed {len(documents)} document chunks.")


if __name__ == "__main__":
    ingest_documents()
