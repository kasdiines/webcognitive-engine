
"""Recherche sémantique dans la base vectorielle ChromaDB."""

from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

from src.vectorstore.store import COLLECTION_NAME, DB_PATH

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model():
    """Charge le modèle une seule fois."""
    return SentenceTransformer(MODEL_NAME)


def get_collection():
    """Ouvre la collection vectorielle existante."""
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_collection(name=COLLECTION_NAME)


def search_documents(question: str, top_k: int = 5) -> list[dict]:
    """Retourne les top_k passages les plus proches de la question."""

    if not question or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    if top_k < 1:
        raise ValueError("top_k doit être supérieur ou égal à 1.")

    collection = get_collection()
    total = collection.count()

    if total == 0:
        return []

    top_k = min(top_k, total)

    # Encoder la question avec le même modèle que les documents.
    query_vector = get_model().encode(
        question.strip(),
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    # Interroger la base vectorielle.
    results = collection.query(
        query_embeddings=[query_vector.tolist()],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    passages = []

    for i, chunk_id in enumerate(results["ids"][0]):
        metadata = (results["metadatas"] or [[]])[0][i] or {}
        document = (results["documents"] or [[]])[0][i] or ""
        distance = (results["distances"] or [[]])[0][i]

        passages.append({
            "chunk_id": chunk_id,
            "text": document,
            "metadata": metadata,
            "distance": float(distance),
        })

    return passages


if __name__ == "__main__":
    question = input("Pose ta question : ").strip()
    passages = search_documents(question, top_k=5)

    if not passages:
        print("Aucun passage trouvé.")
    else:
        for rank, passage in enumerate(passages, start=1):
            print(f"\n{'=' * 60}")
            print(f"Résultat {rank} — {passage['chunk_id']}")
            print(f"Distance : {passage['distance']:.4f}")
            print(f"Source : {passage['metadata'].get('source_file', 'Inconnue')}")
            print(passage["text"][:1200])
