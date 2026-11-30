"""Vectorisation locale des segments avec un modèle d'embedding open-source.

Entrée  : data/chunks/chunks_<taille>_<chevauchement>.jsonl   (résultat du chunking)
Sortie  : data/embeddings/embeddings_<taille>_<chevauchement>__<modèle>.npz

Le fichier .npz contient :
    vectors    tableau (nombre de segments, dimension) de nombres décimaux
    chunk_ids  identifiants des segments, dans le même ordre que les lignes du .jsonl
    model      nom du modèle utilisé

Usage (depuis la racine du projet) :
    python -m src.embedding.embedder --chunks data/chunks/chunks_500_100.jsonl

Le premier lancement télécharge le modèle (une seule fois). Ensuite tout se passe sur
l'ordinateur, sans internet.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def use_system_certificates() -> None:
    """Utilise les certificats de Windows pour le téléchargement du modèle (si truststore est installé)."""
    try:
        import truststore

        truststore.inject_into_ssl()
    except Exception:
        pass


class SentenceEncoder:
    """Enveloppe autour de sentence-transformers : texte -> vecteur normalisé."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        use_system_certificates()
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        from sentence_transformers import SentenceTransformer  # import tardif : bibliothèque lourde

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.max_tokens = getattr(self.model, "max_seq_length", None)

    @property
    def dimension(self) -> int:
        return int(self.model.get_sentence_embedding_dimension())

    def encode(self, texts: list[str], batch_size: int = 64, show_progress: bool = False) -> np.ndarray:
        # normalize_embeddings=True : chaque vecteur a une longueur de 1, donc
        # le produit scalaire de deux vecteurs est directement leur similarité (cosinus).
        return self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
        )

    def count_tokens(self, texts: list[str]) -> list[int]:
        ids = self.model.tokenizer(texts, add_special_tokens=True, truncation=False)["input_ids"]
        return [len(x) for x in ids]


def load_chunks(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def embed_chunks(chunks: list[dict], encoder, batch_size: int = 64, show_progress: bool = False) -> np.ndarray:
    """Vecteurs (float32) des segments, dans l'ordre de la liste."""
    texts = [c["text"] for c in chunks]
    vectors = encoder.encode(texts, batch_size=batch_size, show_progress=show_progress)
    return np.asarray(vectors, dtype=np.float32)


def save_embeddings(path: Path, vectors: np.ndarray, chunk_ids: list[str], model_name: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, vectors=vectors, chunk_ids=np.array(chunk_ids), model=np.array(model_name))


def load_embeddings(path: Path) -> tuple[np.ndarray, list[str], str]:
    with np.load(path, allow_pickle=False) as data:
        return data["vectors"], [str(x) for x in data["chunk_ids"]], str(data["model"])


def output_name(chunks_path: Path, model_name: str) -> str:
    """chunks_500_100.jsonl + all-MiniLM-L6-v2 -> embeddings_500_100__all-MiniLM-L6-v2.npz"""
    suffix = chunks_path.stem.replace("chunks_", "", 1)
    return f"embeddings_{suffix}__{model_name.split('/')[-1]}.npz"


def truncation_report(chunks: list[dict], encoder) -> str | None:
    """Part des segments plus longs que la limite du modèle (le surplus serait ignoré)."""
    limit = getattr(encoder, "max_tokens", None)
    if not limit or not hasattr(encoder, "count_tokens"):
        return None
    try:
        lengths = encoder.count_tokens([c["text"] for c in chunks])
    except Exception:
        return None
    too_long = sum(1 for n in lengths if n > limit)
    mean = sum(lengths) / len(lengths)
    return (f"Longueur moyenne d'un segment : {mean:.0f} tokens (limite du modèle : {limit}). "
            f"{too_long} segment(s) sur {len(lengths)} dépassent la limite ({100 * too_long / len(lengths):.1f} %) : leur fin est ignorée.")


def run(chunks_path: Path, output_dir: Path, encoder, batch_size: int = 64, show_progress: bool = False) -> tuple[Path, np.ndarray, dict]:
    chunks = load_chunks(chunks_path)
    if not chunks:
        raise ValueError(f"Aucun segment dans {chunks_path}")
    t0 = time.time()
    vectors = embed_chunks(chunks, encoder, batch_size, show_progress)
    out = output_dir / output_name(chunks_path, encoder.model_name)
    save_embeddings(out, vectors, [c["chunk_id"] for c in chunks], encoder.model_name)
    info = {
        "n_chunks": len(chunks),
        "dimension": int(vectors.shape[1]),
        "seconds": round(time.time() - t0, 1),
        "truncation": truncation_report(chunks, encoder),
    }
    return out, vectors, info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Transforme les segments en vecteurs avec un modèle local")
    ap.add_argument("--chunks", type=Path, default=Path("data/chunks/chunks_500_100.jsonl"))
    ap.add_argument("--output", type=Path, default=Path("data/embeddings"))
    ap.add_argument("--model", default=DEFAULT_MODEL, help="modèle Hugging Face (par défaut all-MiniLM-L6-v2)")
    ap.add_argument("--batch-size", type=int, default=64)
    args = ap.parse_args(argv)

    if not args.chunks.exists():
        print(f"Fichier introuvable : {args.chunks}\nLancer d'abord : python -m src.chunking.chunker", file=sys.stderr)
        return 1
    print(f"Chargement du modèle {args.model} (le premier lancement le télécharge)...", flush=True)
    try:
        encoder = SentenceEncoder(args.model)
    except ImportError:
        print("La bibliothèque sentence-transformers n'est pas installée.\nLancer : pip install sentence-transformers", file=sys.stderr)
        return 1
    print(f"Modèle prêt (dimension {encoder.dimension}). Vectorisation des segments...", flush=True)
    out, vectors, info = run(args.chunks, args.output, encoder, args.batch_size, show_progress=True)
    print(f"\n{info['n_chunks']} segments transformés en vecteurs de {info['dimension']} nombres en {info['seconds']} s.")
    if info["truncation"]:
        print(info["truncation"])
    print(f"Fichier écrit : {out}")
    print("Exemple : les 8 premiers nombres du vecteur du segment 0 :", np.round(vectors[0][:8], 3).tolist())
    return 0


if __name__ == "__main__":
    sys.exit(main())
