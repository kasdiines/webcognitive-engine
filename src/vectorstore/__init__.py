
"""Gestion de la base vectorielle locale ChromaDB pour WebCognitive Engine."""

import json
from pathlib import Path

import chromadb
import numpy as np


# ============================================================
# Configuration du projet
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CHUNKS_PATH = (
    ROOT_DIR / "data" / "chunks" / "chunks_500_100.jsonl"
)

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
        raise FileNotFoundError(
            f"Fichier de segments introuvable : {path}"
        )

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
        raise ValueError("Aucun segment trouvé dans le fichier.")

    return chunks


# ============================================================
# Chargement des embeddings
# ============================================================

def load_embeddings(path: Path) -> tuple[np.ndarray, list[str]]:
    """Charge les vecteurs et identifiants depuis le fichier NPZ."""

    if not path.exists():
        raise FileNotFoundError(
            f"Fichier d'embeddings introuvable : {path}"
        )

    with np.load(path, allow_pickle=False) as data:
        required_keys = {"vectors", "chunk_ids", "model"}
        missing_keys = required_keys - set(data.files)

        if missing_keys:
            raise ValueError(
                f"Clés manquantes dans le fichier NPZ : {missing_keys}"
            )

        vectors = np.asarray(data["vectors"], dtype=np.float32)
        ids = data["chunk_ids"].astype(str).tolist()
        model_name = str(data["model"].item())

    if vectors.ndim != 2:
        raise ValueError("Les vecteurs doivent former une matrice 2D.")

    if len(ids) != len(vectors):
        raise ValueError(
            f"{len(ids)} identifiants pour {len(vectors)} vecteurs."
        )

    if len(set(ids)) != len(ids):
        raise ValueError("Des identifiants de segments sont dupliqués.")

    if not np.isfinite(vectors).all():
        raise ValueError("Certains vecteurs contiennent des valeurs invalides.")

    print(f"Modèle utilisé : {model_name}")
    print(f"Nombre de vecteurs : {len(vectors)}")
    print(f"Dimensions : {vectors.shape[1]}")

    return vectors, ids


# ============================================================
# Extraction du texte et des métadonnées
# ============================================================

def extract_text(chunk: dict) -> str:
    """Récupère le texte du segment selon son champ disponible."""

    for key in ("text", "content", "chunk_text"):
        value = chunk.get(key)

        if isinstance(value, str) and value.strip():
            return value.strip()

    raise ValueError(
        f"Aucun champ de texte exploitable pour le segment "
        f"{chunk.get('id', 'sans identifiant')}."
    )


def extract_metadata(chunk: dict) -> dict:
    """Conserve les métadonnées simples acceptées par ChromaDB."""

    excluded_keys = {
        "id",
        "text",
        "content",
        "chunk_text",
        "embedding",
        "vector",
        "vectors",
    }

    metadata = {}

    for key, value in chunk.items():
        if key in excluded_keys or value is None:
            continue

        # ChromaDB accepte les valeurs scalaires et les listes
        # de chaînes non vides.
        if isinstance(value, (str, int, float, bool)):
            metadata[key] = value

        elif (
            isinstance(value, list)
            and all(isinstance(item, str) for item in value)
            and value
        ):
            metadata[key] = value

    if not metadata.get("source"):
        metadata["source"] = "inconnu"

    return metadata


# ============================================================
# Initialisation et indexation ChromaDB
# ============================================================

def build_vector_store() -> dict:
    """Enregistre les segments et leurs vecteurs dans ChromaDB."""

    print("Chargement des segments...")
    chunks = load_chunks(CHUNKS_PATH)

    print("Chargement des embeddings...")
    vectors, embedding_ids = load_embeddings(EMBEDDINGS_PATH)

    if len(chunks) != len(vectors):
        raise ValueError(
            f"Nombre différent : {len(chunks)} segments "
            f"et {len(vectors)} vecteurs."
        )

    # Vérifie que chaque vecteur correspond au bon segment.
    chunk_ids = [str(chunk["id"]) for chunk in chunks if "id" in chunk]

    if len(chunk_ids) != len(chunks):
        raise ValueError(
            "Au moins un segment ne possède pas de champ 'id'."
        )

    if chunk_ids != embedding_ids:
        raise ValueError(
            "Les identifiants ou leur ordre diffèrent entre les "
            "segments et les embeddings. Indexation annulée."
        )

    print(f"\nSegments vérifiés : {len(chunks)}")
    print("Initialisation de ChromaDB...")

    DB_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(DB_PATH))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": "Corpus documentaire WebCognitive Engine",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        },
        configuration={
            "hnsw": {"space": "cosine"}
        },
    )

    # L'utilisation de upsert permet de mettre à jour les segments
    # existants sans créer de doublons lors d'une nouvelle exécution.
    for start in range(0, len(chunks), BATCH_SIZE):
        end = min(start + BATCH_SIZE, len(chunks))
        batch = chunks[start:end]

        documents = [extract_text(chunk) for chunk in batch]
        metadatas = [extract_metadata(chunk) for chunk in batch]
        ids = embedding_ids[start:end]
        batch_vectors = vectors[start:end].tolist()

        collection.upsert(
            ids=ids,
            embeddings=batch_vectors,
            documents=documents,
            metadatas=metadatas,
        )

        print(f"Indexation : {end}/{len(chunks)} segments")

    # Vérification du nombre d'éléments conservés.
    total = collection.count()

    if total != len(chunks):
        raise RuntimeError(
            f"Vérification échouée : {total} éléments dans la base "
            f"au lieu de {len(chunks)}."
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
    try:
        result = build_vector_store()

        print("\n========================================")
        print("BASE VECTORIELLE INITIALISÉE AVEC SUCCÈS")
        print("========================================")
        print(json.dumps(result, indent=2, ensure_ascii=False))

    except Exception as error:
        print(f"\nERREUR : {error}")
        raise
