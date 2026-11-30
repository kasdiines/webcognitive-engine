"""Découpage (chunking) des documents nettoyés en segments avec chevauchement.

Entrée  : data/processed/*.json  (résultat de l'étape 2)
Sortie  : data/chunks/chunks_<taille>_<chevauchement>.jsonl  (un segment par ligne)

Usage (depuis la racine du projet) :
    python -m src.chunking.chunker --size 500 --overlap 100

Principe : on avance dans le texte par fenêtres d'environ `size` caractères.
La coupure est placée, par ordre de préférence, à une fin de paragraphe, à une fin
de ligne, à une fin de phrase, puis à un espace : un mot n'est jamais coupé en deux.
Le segment suivant recommence `overlap` caractères avant la fin du précédent, pour
que le sens d'une phrase coupée se retrouve des deux côtés.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

_SENTENCE_END = re.compile(r"(?<=[.!?…])\s")


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    title: str | None
    source_file: str
    format: str
    language: str
    chunk_index: int
    char_start: int
    char_end: int
    n_chars: int
    text: str


def _find_cut(text: str, start: int, hard_end: int, min_end: int) -> int:
    """Position de coupure (exclue) dans [min_end, hard_end], en évitant de couper un mot."""
    region = text[min_end:hard_end]
    pos = region.rfind("\n\n")
    if pos != -1:
        return min_end + pos
    pos = region.rfind("\n")
    if pos != -1:
        return min_end + pos
    last = None
    for m in _SENTENCE_END.finditer(region):
        last = m
    if last is not None:
        return min_end + last.start() + 1  # on garde la ponctuation dans le segment
    pos = region.rfind(" ")
    if pos != -1:
        return min_end + pos
    return hard_end  # aucun espace : mot ou suite de caractères plus long que la fenêtre


def split_text(text: str, size: int = 500, overlap: int = 100) -> list[tuple[int, int, str]]:
    """Découpe `text` en segments de `size` caractères au plus, avec `overlap` caractères de chevauchement.

    Renvoie une liste de (début, fin, texte).
    """
    if size < 50:
        raise ValueError("size doit être d'au moins 50 caractères")
    if not 0 <= overlap < size:
        raise ValueError("overlap doit être compris entre 0 et size - 1")
    n = len(text)
    chunks: list[tuple[int, int, str]] = []
    start = 0
    while start < n and text[start].isspace():
        start += 1
    while start < n:
        hard_end = min(start + size, n)
        if hard_end >= n:
            end = n
        else:
            end = _find_cut(text, start, hard_end, min_end=start + int(0.6 * size))
        piece = text[start:end].strip()
        if piece:
            chunks.append((start, end, piece))
        if end >= n:
            break
        # Début du segment suivant : `overlap` caractères avant la fin, calé sur un début de mot
        nxt = max(end - overlap, start + 1)
        if nxt > 0 and not text[nxt - 1].isspace():
            while nxt < end and not text[nxt].isspace():
                nxt += 1
        while nxt < n and text[nxt].isspace():
            nxt += 1
        start = nxt if nxt > start else end
    return chunks


def chunk_document(doc: dict, size: int = 500, overlap: int = 100) -> list[Chunk]:
    out = []
    for i, (a, b, piece) in enumerate(split_text(doc.get("text", ""), size, overlap)):
        out.append(Chunk(
            chunk_id=f"{doc['doc_id']}_{i:04d}",
            doc_id=doc["doc_id"],
            title=doc.get("title"),
            source_file=doc.get("source_file", ""),
            format=doc.get("format", ""),
            language=doc.get("language", ""),
            chunk_index=i,
            char_start=a,
            char_end=b,
            n_chars=len(piece),
            text=piece,
        ))
    return out


def run(input_dir: Path, output_dir: Path, size: int, overlap: int) -> tuple[Path, list[Chunk], dict]:
    files = sorted(p for p in input_dir.glob("*.json") if p.name != "manifest.json")
    if not files:
        raise FileNotFoundError(f"Aucun document nettoyé dans {input_dir} : lancer d'abord l'étape 2.")
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"chunks_{size}_{overlap}.jsonl"
    all_chunks: list[Chunk] = []
    per_doc: dict[str, int] = {}
    for f in files:
        doc = json.loads(f.read_text(encoding="utf-8"))
        cs = chunk_document(doc, size, overlap)
        per_doc[doc.get("source_file", f.name)] = len(cs)
        all_chunks.extend(cs)
    with open(out_path, "w", encoding="utf-8") as fh:
        for c in all_chunks:
            fh.write(json.dumps(asdict(c), ensure_ascii=False) + "\n")
    return out_path, all_chunks, per_doc


def stats(chunks: list[Chunk]) -> dict:
    lengths = [c.n_chars for c in chunks]
    return {
        "n_chunks": len(chunks),
        "mean": round(statistics.mean(lengths), 1) if lengths else 0,
        "median": statistics.median(lengths) if lengths else 0,
        "min": min(lengths) if lengths else 0,
        "max": max(lengths) if lengths else 0,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Découpe le corpus nettoyé en segments avec chevauchement")
    ap.add_argument("--input", type=Path, default=Path("data/processed"))
    ap.add_argument("--output", type=Path, default=Path("data/chunks"))
    ap.add_argument("--size", type=int, default=500, help="taille maximale d'un segment, en caractères")
    ap.add_argument("--overlap", type=int, default=100, help="chevauchement entre deux segments, en caractères")
    ap.add_argument("--no-preview", action="store_true", help="ne pas afficher l'exemple de chevauchement")
    args = ap.parse_args(argv)

    try:
        out_path, chunks, per_doc = run(args.input, args.output, args.size, args.overlap)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    s = stats(chunks)
    print(f"{len(per_doc)} documents découpés en {s['n_chunks']} segments "
          f"(taille {args.size}, chevauchement {args.overlap}).")
    print(f"Longueur des segments : moyenne {s['mean']}, médiane {s['median']}, min {s['min']}, max {s['max']} caractères.")
    print(f"Fichier écrit : {out_path}")

    if not args.no_preview:
        for i in range(len(chunks) - 1):
            a, b = chunks[i], chunks[i + 1]
            if a.doc_id == b.doc_id and i >= 2:
                print("\n--- Exemple de chevauchement (deux segments consécutifs) ---")
                print(f"Document : {a.source_file}")
                print(f"\n[segment {a.chunk_index}] ...{a.text[-160:]}")
                print(f"\n[segment {b.chunk_index}] {b.text[:160]}...")
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
