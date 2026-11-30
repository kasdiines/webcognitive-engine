
"""Recherche sémantique dans les segments vectorisés."""

import argparse
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EMBEDDINGS = (
    ROOT / "data" / "embeddings"
    / "embeddings_500_100__all-MiniLM-L6-v2.npz"
)
DEFAULT_CHUNKS = ROOT / "data" / "chunks" / "chunks_500_100.jsonl"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_chunks(path: Path) -> list[dict]:
    """Charge les segments JSONL dans leur ordre d'origine."""
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def search(
    question: str,
    model: SentenceTransformer,
    vectors: np.ndarray,
    chunks: list[dict],
    top_k: int = 5,
) -> list[tuple[float, dict]]:
    """Retourne les segments les plus proches de la question."""
    if not question.strip():
        raise ValueError("La question ne peut pas être vide.")
    if top_k < 1:
        raise ValueError("top_k doit être supérieur ou égal à 1.")
    if len(chunks) != len(vectors):
        raise ValueError(
            f"Nombre de segments ({len(chunks)}) différent "
            f"du nombre de vecteurs ({len(vectors)})."
        )

    query_vector = model.encode(
        [question],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )[0]

    # Les vecteurs sont normalisés : le produit scalaire
    # correspond à la similarité cosinus.
    scores = vectors @ query_vector
    indices = np.argsort(scores)[::-1][:top_k]

    return [(float(scores[i]), chunks[i]) for i in indices]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Recherche sémantique dans les documents."
    )
    parser.add_argument(
        "--question",
        required=True,
        help="Question à rechercher.",
    )
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--embeddings", type=Path, default=DEFAULT_EMBEDDINGS)
    parser.add_argument("--chunks", type=Path, default=DEFAULT_CHUNKS)
    args = parser.parse_args()

    if not args.embeddings.is_file():
        raise FileNotFoundError(
            f"Fichier d'embeddings introuvable : {args.embeddings}"
        )
    if not args.chunks.is_file():
        raise FileNotFoundError(
            f"Fichier de segments introuvable : {args.chunks}"
        )

    with np.load(args.embeddings, allow_pickle=False) as data:
        vectors = data["vectors"].astype(np.float32)
        chunk_ids = data["chunk_ids"].tolist()
        model_name = str(data["model"].item())

    chunks = load_chunks(args.chunks)

    # Vérifie que chaque vecteur correspond au bon segment.
    if len(chunks) != len(chunk_ids):
        raise ValueError("Le nombre de segments et de vecteurs diffère.")

    for i, chunk in enumerate(chunks):
        if chunk.get("chunk_id") != chunk_ids[i]:
            raise ValueError(
                f"Ordre ou identifiant incohérent à la position {i}."
            )

    if vectors.ndim != 2 or vectors.shape[1] != 384:
        raise ValueError(f"Forme inattendue des vecteurs : {vectors.shape}")

    print(f"Chargement du modèle : {model_name}")
    model = SentenceTransformer(model_name)

    results = search(args.question, model, vectors, chunks, args.top_k)

    print(f"\nQuestion : {args.question}")
    print(f"Résultats : {len(results)}\n")

    for rank, (score, chunk) in enumerate(results, start=1):
        print(f"--- Résultat {rank} | similarité : {score:.4f} ---")
        print(f"Titre : {chunk.get('title', 'Sans titre')}")
        print(f"Source : {chunk.get('source_file', 'Inconnue')}")
        print(f"Segment : {chunk.get('chunk_id', 'Inconnu')}")
        print(chunk.get("text", ""))
        print()


if __name__ == "__main__":
    main()
