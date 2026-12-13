
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_DIR = BASE_DIR / "chroma_db"

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_collection("hospital_knowledge")


def search_knowledge(query: str, n_results: int = 3):
    if collection.count() == 0:
        return []

    query_embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, collection.count())
    )

    matches = []

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        matches.append({
            "content": document,
            "source": metadata["source"],
            "distance": distance
        })

    return matches


if __name__ == "__main__":
    answer = search_knowledge("What are the hospital working hours?")

    for item in answer:
        print("\nSource:", item["source"])
        print("Content:", item["content"])
        print("Distance:", item["distance"])
