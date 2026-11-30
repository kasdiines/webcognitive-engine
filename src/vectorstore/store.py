
"""Base vectorielle locale ChromaDB pour WebCognitive Engine."""

import json
from pathlib import Path

import chromadb
import numpy as np


# ============================================================
# Configuration
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CHUNKS_PATH = ROOT_DIR / "data" / "chunks" / "chunks_500_100.jsonl"
EMBEDDINGS_PATH = (
    ROOT_DIR
    / "data"
    / "embeddings"
    / "embeddings_500_100__all-MiniLM-L6-v2.npz"
)

DB_PATH = ROOT_DIR / "data" / "chroma_db"
COLLECTION_NAME = "webcognitive_documents"
BATCH_SIZE = 500


# ============================================================
# Chargement des segments
# ============================================================

def load_chunks(path: Path) -> list[dict]:
    """Charge les segments depuis un fichier JSONL."""
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    chunks = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                chunk = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"JSON invalide à la ligne {line_number}"
                ) from exc

            if not isinstance(chunk, dict):
                raise ValueError(
                    f"Le segment de la ligne {line_number} n'est pas un objet JSON."
                )

            chunks.append(chunk)

    if not chunks:
        raise ValueError("Aucun segment trouvé.")

    return chunks


# ============================================================
# Chargement des embeddings
# ============================================================

def load_embeddings(path: Path) -> tuple[np.ndarray, list[str]]:
    """Charge les vecteurs et identifiants depuis le fichier NPZ."""
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    with np.load(path, allow_pickle=False) as data:
        required = {"vectors", "chunk_ids", "model"}
        missing = required - set(data.files)

        if missing:
            raise ValueError(f"Clés manquantes dans le NPZ : {missing}")

        vectors = np.asarray(data["vectors"], dtype=np.float32)
        ids = data["chunk_ids"].astype(str).tolist()
        model_name = str(data["model"].item())

    if vectors.ndim != 2:
        raise ValueError("Les vecteurs doivent former une matrice 2D.")

    if len(ids) != len(vectors):
        raise ValueError("Le nombre d'identifiants ne correspond pas aux vecteurs.")

    if len(set(ids)) != len(ids):
        raise ValueError("Des identifiants de vecteurs sont dupliqués.")

    if not np.isfinite(vectors).all():
        raise ValueError("Certains vecteurs contiennent des valeurs invalides.")

    print(f"Modèle : {model_name}")
    print(f"Vecteurs : {len(vectors)}")
    print(f"Dimensions : {vectors.shape[1]}")

    return vectors, ids


# ============================================================
# Préparation du texte et des métadonnées
# ============================================================

def extract_text(chunk: dict) -> str:
    """Récupère le texte du segment."""
    text = chunk.get("text")

    if not isinstance(text, str) or not text.strip():
        raise ValueError(
            f"Texte absent pour le segment {chunk.get('chunk_id', 'inconnu')}."
        )

    return text.strip()


def extract_metadata(chunk: dict) -> dict:
    """Prépare les métadonnées compatibles avec ChromaDB."""
    excluded = {"text", "embedding", "vector", "vectors"}
    metadata = {}

    for key, value in chunk.items():
        if key in excluded or value is None:
            continue

        if isinstance(value, (str, int, float, bool)):
            metadata[key] = value

        elif (
            isinstance(value, list)
            and value
            and all(isinstance(item, str) for item in value)
        ):
            metadata[key] = value

    # Garantit la présence de la source pour la traçabilité.
    metadata.setdefault("source_file", "inconnu")

    return metadata


# ============================================================
# Création et alimentation de ChromaDB
# ============================================================

def build_vector_store() -> dict:
    """Enregistre les segments et leurs vecteurs dans ChromaDB."""

    print("Chargement des segments...")
    chunks = load_chunks(CHUNKS_PATH)

    print("Chargement des embeddings...")
    vectors, embedding_ids = load_embeddings(EMBEDDINGS_PATH)

    if len(chunks) != len(vectors):
        raise ValueError(
            f"{len(chunks)} segments pour {len(vectors)} vecteurs."
        )

    # Le vrai champ d'identifiant est chunk_id.
    chunk_ids = [
        str(chunk["chunk_id"])
        for chunk in chunks
        if "chunk_id" in chunk
    ]

    if len(chunk_ids) != len(chunks):
        raise ValueError("Au moins un segment ne possède pas de champ 'chunk_id'.")

    # Vérifie l'association entre chaque texte et son vecteur.
    if chunk_ids != embedding_ids:
        raise ValueError(
            "Les identifiants ou leur ordre diffèrent entre les segments "
            "et les embeddings. Indexation annulée."
        )

    DB_PATH.mkdir(parents=True, exist_ok=True)

    print("\nInitialisation de ChromaDB...")
    client = chromadb.PersistentClient(path=str(DB_PATH))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": "Corpus documentaire WebCognitive Engine",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        },
        configuration={"hnsw": {"space": "cosine"}},
    )

    # Enregistrement par lots pour limiter la consommation mémoire.
    for start in range(0, len(chunks), BATCH_SIZE):
        end = min(start + BATCH_SIZE, len(chunks))
        batch = chunks[start:end]

        documents = [extract_text(chunk) for chunk in batch]
        metadatas = [extract_metadata(chunk) for chunk in batch]

        collection.upsert(
            ids=embedding_ids[start:end],
            embeddings=vectors[start:end].tolist(),
            documents=documents,
            metadatas=metadatas,
        )

        print(f"Indexation : {end}/{len(chunks)} segments")

    total = collection.count()

    if total != len(chunks):
        raise RuntimeError(
            f"{total} éléments en base au lieu de {len(chunks)}."
        )

    return {
        "status": "success",
        "collection": COLLECTION_NAME,
        "segments_indexed": len(chunks),
        "segments_in_database": total,
        "vector_dimensions": int(vectors.shape[1]),
        "database_path": str(DB_PATH),
    }


# ============================================================
# Point d'entrée
# ============================================================

if __name__ == "__main__":
    result = build_vector_store()

    print("\n========================================")
    print("BASE VECTORIELLE INITIALISÉE")
    print("========================================")
    print(json.dumps(result, indent=2, ensure_ascii=False))
