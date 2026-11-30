#!/usr/bin/env python3
"""
WebCognitive Engine - Étape 7 : analyse exploratoire du corpus.

Lit les chunks indexés (fichier JSONL) et calcule :
  - la répartition des documents par format ;
  - la distribution de la longueur des segments ;
  - la fréquence de mots-clés stratégiques (total, nombre de documents, et par document) ;
  - (optionnel) des indicateurs sur la base vectorielle ChromaDB.

Sorties :
  - analytics_data.json      : données consommées par le tableau de bord (/analytics/data) ;
  - corpus_statistics.json   : mêmes indicateurs au format précédent (rétro-compatible) ;
  - figures/*.png            : graphiques Matplotlib pour le rapport (option --figures).

Exemples :
  python analyze_corpus.py
  python analyze_corpus.py --figures
  python analyze_corpus.py --chroma-path data/chroma --collection energie
"""

import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

DEFAULT_KEYWORDS = [
    "énergie", "électricité", "éolien", "solaire", "nucléaire",
    "hydrogène", "carbone", "renouvelable", "consommation", "production",
]

# Noms de champs possibles dans le JSONL : on prend le premier qui existe.
TEXT_KEYS = ("text", "content", "chunk_text", "chunk", "page_content", "document")
FILE_KEYS = ("source_file", "source", "filename", "file_name", "file", "path")
TITLE_KEYS = ("title", "document_title")

BIN_SIZE = 20


def first_value(record, keys):
    for key in keys:
        value = record.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    # Les métadonnées sont parfois imbriquées
    meta = record.get("metadata")
    if isinstance(meta, dict):
        return first_value(meta, keys)
    return None


def pretty_title(filename):
    """Titre de secours dérivé du nom de fichier (sans numéro ni extension)."""
    stem = Path(filename).stem
    stem = re.sub(r"^\d+[_\- ]*", "", stem)
    return re.sub(r"[_\-]+", " ", stem).strip().capitalize() or filename


def load_chunks(path):
    chunks = []
    with open(path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                sys.exit(f"Ligne {line_number} invalide dans {path} : {error}")

            text = first_value(record, TEXT_KEYS)
            filename = first_value(record, FILE_KEYS)
            if text is None or filename is None:
                sys.exit(
                    "Champs introuvables dans le JSONL.\n"
                    f"Champs présents : {sorted(record.keys())}\n"
                    f"Texte attendu parmi {TEXT_KEYS}, fichier parmi {FILE_KEYS}.\n"
                    "Adaptez TEXT_KEYS / FILE_KEYS en haut du script."
                )

            chunks.append({
                "text": text,
                "file": Path(filename.replace("\\", "/")).name,
                "title": first_value(record, TITLE_KEYS),
            })
    if not chunks:
        sys.exit(f"Aucun chunk lu dans {path}.")
    return chunks


def count_keyword(text_lower, keyword):
    return len(re.findall(re.escape(keyword), text_lower))


def analyse(chunks, keywords):
    lengths = [len(c["text"]) for c in chunks]

    docs = defaultdict(lambda: {"chunks": 0, "chars": 0, "title": None,
                                "keywords": Counter()})
    keyword_total = Counter()

    for chunk in chunks:
        doc = docs[chunk["file"]]
        doc["chunks"] += 1
        doc["chars"] += len(chunk["text"])
        if chunk["title"] and not doc["title"]:
            doc["title"] = chunk["title"]
        lowered = chunk["text"].lower()
        for keyword in keywords:
            n = count_keyword(lowered, keyword)
            if n:
                doc["keywords"][keyword] += n
                keyword_total[keyword] += n

    doc_rows = []
    for filename, doc in docs.items():
        doc_rows.append({
            "title": doc["title"] or pretty_title(filename),
            "file": filename,
            "format": Path(filename).suffix.lower().lstrip(".") or "inconnu",
            "chunks": doc["chunks"],
            "chars": doc["chars"],
            "keywords": {k: doc["keywords"].get(k, 0) for k in keywords},
        })
    doc_rows.sort(key=lambda d: d["chunks"], reverse=True)

    formats = Counter(d["format"] for d in doc_rows)
    keyword_docs = {k: sum(1 for d in doc_rows if d["keywords"][k] > 0) for k in keywords}

    start = (min(lengths) // BIN_SIZE) * BIN_SIZE
    n_bins = (max(lengths) - start) // BIN_SIZE + 1
    counts = [0] * n_bins
    for value in lengths:
        counts[(value - start) // BIN_SIZE] += 1

    return {
        "documents": len(doc_rows),
        "chunks": len(chunks),
        "avgLength": round(statistics.mean(lengths), 2),
        "minLength": min(lengths),
        "maxLength": max(lengths),
        "formats": dict(formats.most_common()),
        "keywordOccurrences": {k: keyword_total.get(k, 0) for k in keywords},
        "keywordDocuments": keyword_docs,
        "histogram": {"start": start, "step": BIN_SIZE, "counts": counts},
        "docs": doc_rows,
        "lengths": lengths,
    }


def vector_store_stats(chroma_path, collection_name, expected_chunks):
    """Indicateurs sur la base vectorielle (ChromaDB). Retourne None en cas d'échec."""
    try:
        import chromadb
    except ImportError:
        print("chromadb n'est pas installé : base vectorielle ignorée.")
        return None

    try:
        client = chromadb.PersistentClient(path=chroma_path)
        collection = client.get_collection(collection_name)
        count = collection.count()
        dimension = None
        if count:
            sample = collection.get(limit=1, include=["embeddings"])
            embeddings = sample.get("embeddings")
            if embeddings is not None and len(embeddings) > 0:
                dimension = int(len(embeddings[0]))
        metric = (collection.metadata or {}).get("hnsw:space", "l2")
    except Exception as error:  # noqa: BLE001 - on veut continuer sans la base
        print(f"Base vectorielle illisible ({error}) : ignorée.")
        return None

    return {
        "collection": collection_name,
        "vectors": count,
        "dimension": dimension,
        "metric": metric,
        "matchesChunks": count == expected_chunks,
    }


def write_outputs(stats, source, vector_store, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)

    dashboard = {k: v for k, v in stats.items() if k != "lengths"}
    dashboard["source"] = source
    dashboard["vectorStore"] = vector_store
    (out_dir / "analytics_data.json").write_text(
        json.dumps(dashboard, ensure_ascii=False, indent=2), encoding="utf-8")

    legacy = {
        "chunk_file": source,
        "number_of_documents": stats["documents"],
        "number_of_chunks": stats["chunks"],
        "average_chunk_length": stats["avgLength"],
        "minimum_chunk_length": stats["minLength"],
        "maximum_chunk_length": stats["maxLength"],
        "formats": stats["formats"],
        "keywords_occurrences": stats["keywordOccurrences"],
        "documents_containing_keywords": stats["keywordDocuments"],
    }
    (out_dir / "corpus_statistics.json").write_text(
        json.dumps(legacy, ensure_ascii=False, indent=2), encoding="utf-8")


def make_figures(stats, out_dir):
    """Graphiques Matplotlib (PNG) pour le rapport et la documentation."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib n'est pas installé : figures ignorées (pip install matplotlib).")
        return

    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    blue, purple, green, amber = "#356bdf", "#7c65dc", "#169b76", "#d49a32"

    # 1. Formats
    fig, ax = plt.subplots(figsize=(5.5, 5))
    labels = [f.upper() for f in stats["formats"]]
    ax.pie(list(stats["formats"].values()), labels=labels, autopct="%1.0f %%",
           colors=[blue, purple, green, amber, "#98a3b5"], startangle=90,
           wedgeprops={"width": 0.45, "edgecolor": "white"})
    ax.set_title("Répartition des documents par format")
    fig.tight_layout()
    fig.savefig(fig_dir / "formats.png", dpi=160)
    plt.close(fig)

    # 2. Distribution des longueurs
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.hist(stats["lengths"], bins=30, color=green, edgecolor="white")
    ax.set_title("Distribution de la longueur des segments")
    ax.set_xlabel("Longueur (caractères)")
    ax.set_ylabel("Nombre de segments")
    fig.tight_layout()
    fig.savefig(fig_dir / "longueur_segments.png", dpi=160)
    plt.close(fig)

    # 3. Mots-clés
    ordered = sorted(stats["keywordOccurrences"].items(), key=lambda kv: kv[1])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].barh([k for k, _ in ordered], [v for _, v in ordered], color=purple)
    axes[0].set_title("Occurrences des mots-clés")
    docs_sorted = sorted(stats["keywordDocuments"].items(), key=lambda kv: kv[1])
    axes[1].barh([k for k, _ in docs_sorted], [v for _, v in docs_sorted], color=green)
    axes[1].set_title(f"Documents concernés (sur {stats['documents']})")
    fig.tight_layout()
    fig.savefig(fig_dir / "mots_cles.png", dpi=160)
    plt.close(fig)

    # 4. Thèmes par document (densité pour 1 000 caractères)
    keywords = list(stats["keywordOccurrences"])
    top = stats["docs"][:12]
    matrix = [[(d["keywords"][k] / d["chars"] * 1000) if d["chars"] else 0
               for k in keywords] for d in top]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    image = ax.imshow(matrix, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(keywords)), labels=keywords, rotation=40, ha="right")
    ax.set_yticks(range(len(top)), labels=[d["file"][:38] for d in top])
    ax.set_title("Thèmes par document (occurrences pour 1 000 caractères)")
    fig.colorbar(image, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(fig_dir / "themes_par_document.png", dpi=160)
    plt.close(fig)

    print(f"Figures enregistrées dans {fig_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--chunks", default="data/chunks/chunks_500_100.jsonl",
                        help="fichier JSONL des chunks")
    parser.add_argument("--out", default="data/analytics", help="dossier de sortie")
    parser.add_argument("--keywords", nargs="+", default=DEFAULT_KEYWORDS,
                        help="mots-clés à suivre")
    parser.add_argument("--figures", action="store_true",
                        help="génère aussi des PNG Matplotlib")
    parser.add_argument("--chroma-path", help="dossier de la base ChromaDB (optionnel)")
    parser.add_argument("--collection", help="nom de la collection ChromaDB")
    args = parser.parse_args()

    chunks_path = Path(args.chunks)
    if not chunks_path.exists():
        sys.exit(f"Fichier introuvable : {chunks_path}")

    keywords = [k.lower() for k in args.keywords]
    chunks = load_chunks(chunks_path)
    stats = analyse(chunks, keywords)

    vector_store = None
    if args.chroma_path and args.collection:
        vector_store = vector_store_stats(args.chroma_path, args.collection, stats["chunks"])

    out_dir = Path(args.out)
    write_outputs(stats, str(chunks_path).replace("\\", "/"), vector_store, out_dir)
    if args.figures:
        make_figures(stats, out_dir)

    print(f"{stats['documents']} documents, {stats['chunks']} segments analysés.")
    print(f"Résultats écrits dans {out_dir / 'analytics_data.json'}")
    if vector_store:
        state = "cohérent" if vector_store["matchesChunks"] else "INCOHÉRENT avec les chunks"
        print(f"Base vectorielle : {vector_store['vectors']} vecteurs ({state}).")


if __name__ == "__main__":
    main()
