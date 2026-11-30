"""Pipeline d'ingestion : data/raw -> data/processed.

Usage (depuis la racine du projet) :
    python -m src.ingestion.pipeline --input data/raw --output data/processed --markdown

Pour chaque document supporté, produit :
    <output>/<nom>.json   texte nettoyé + métadonnées
    <output>/<nom>.md     (option --markdown) même contenu avec en-tête YAML
et un fichier <output>/manifest.json (statistiques, avertissements, erreurs).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .cleaning import normalize_text
from .parsers import SUPPORTED, parse_file

_FR = {"le", "la", "les", "des", "et", "est", "une", "un", "du", "que", "pour", "dans", "qui", "sur", "pas", "avec", "au", "aux", "ce", "se"}
_EN = {"the", "and", "of", "to", "in", "is", "that", "for", "with", "as", "on", "are", "this", "it", "by", "from", "be", "an"}
MIN_WORDS = 50  # en dessous, le document est signalé (PDF scanné ? page vide ?)


@dataclass
class Document:
    doc_id: str
    source_file: str
    format: str
    title: str | None
    author: str | None
    date: str | None
    language: str
    n_pages: int | None
    n_words: int
    n_chars: int
    text: str


def detect_language(text: str) -> str:
    """Détection volontairement simple : compare des mots vides français et anglais."""
    words = re.findall(r"[a-zà-ÿ']+", text.lower())[:5000]
    fr = sum(1 for w in words if w in _FR)
    en = sum(1 for w in words if w in _EN)
    if fr == en == 0:
        return "unknown"
    return "fr" if fr > en else "en"


def file_id(path: Path) -> str:
    """Identifiant stable : 12 premiers caractères du SHA-1 du contenu du fichier."""
    return hashlib.sha1(path.read_bytes()).hexdigest()[:12]


def process_file(path: Path, root: Path) -> Document:
    fmt, parsed = parse_file(path)
    text = normalize_text(parsed["text"])
    title = parsed["title"] or path.stem.replace("_", " ")
    return Document(
        doc_id=file_id(path),
        source_file=str(path.relative_to(root)),
        format=fmt,
        title=title.strip(),
        author=parsed["author"],
        date=parsed["date"],
        language=detect_language(text),
        n_pages=parsed["n_pages"],
        n_words=len(text.split()),
        n_chars=len(text),
        text=text,
    )


def to_markdown(doc: Document) -> str:
    def q(v):  # valeur YAML entre guillemets
        return '"' + str(v).replace('"', '\\"') + '"'

    head = ["---", f"doc_id: {doc.doc_id}", f"title: {q(doc.title)}", f"source_file: {q(doc.source_file)}", f"format: {doc.format}", f"language: {doc.language}"]
    if doc.author:
        head.append(f"author: {q(doc.author)}")
    if doc.date:
        head.append(f"date: {doc.date}")
    if doc.n_pages:
        head.append(f"n_pages: {doc.n_pages}")
    head.append("---")
    return "\n".join(head) + "\n\n" + doc.text + "\n"


def run(input_dir: Path, output_dir: Path, markdown: bool = False, verbose: bool = False) -> dict:
    input_dir, output_dir = input_dir.resolve(), output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in input_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED)

    manifest: dict = {"input": str(input_dir), "documents": [], "warnings": [], "errors": [], "skipped": []}
    used_names: set[str] = set()

    for n, path in enumerate(files, 1):
        if verbose:
            print(f"[{n}/{len(files)}] {path.name} ...", end=" ", flush=True)
        t0 = time.time()
        try:
            doc = process_file(path, input_dir)
        except Exception as exc:  # un fichier cassé ne doit pas arrêter tout le pipeline
            manifest["errors"].append({"file": str(path.relative_to(input_dir)), "error": f"{type(exc).__name__}: {exc}"})
            if verbose:
                print(f"ERREUR ({type(exc).__name__})", flush=True)
            continue
        if verbose:
            print(f"ok ({time.time() - t0:.1f} s, {doc.n_words} mots)", flush=True)
        # Nom de sortie unique même si deux fichiers ont le même nom dans des sous-dossiers
        name = path.stem
        if name in used_names:
            name = f"{name}_{doc.doc_id}"
        used_names.add(name)

        (output_dir / f"{name}.json").write_text(json.dumps(asdict(doc), ensure_ascii=False, indent=2), encoding="utf-8")
        if markdown:
            (output_dir / f"{name}.md").write_text(to_markdown(doc), encoding="utf-8")

        summary = {k: v for k, v in asdict(doc).items() if k != "text"}
        summary["output"] = f"{name}.json"
        manifest["documents"].append(summary)
        if doc.n_words < MIN_WORDS:
            manifest["warnings"].append({"file": doc.source_file, "warning": f"texte très court ({doc.n_words} mots) : fichier vide, scanné ou mal lu ?"})

    for p in sorted(p for p in input_dir.rglob("*") if p.is_file() and p.suffix.lower() not in SUPPORTED and p.name != ".gitkeep"):
        manifest["skipped"].append(str(p.relative_to(input_dir)))

    docs = manifest["documents"]
    by_format: dict[str, int] = {}
    for d in docs:
        by_format[d["format"]] = by_format.get(d["format"], 0) + 1
    manifest["stats"] = {
        "n_documents": len(docs),
        "n_errors": len(manifest["errors"]),
        "by_format": by_format,
        "total_words": sum(d["n_words"] for d in docs),
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ingestion et nettoyage du corpus WebCognitive")
    ap.add_argument("--input", type=Path, default=Path("data/raw"), help="dossier des sources brutes")
    ap.add_argument("--output", type=Path, default=Path("data/processed"), help="dossier de sortie")
    ap.add_argument("--markdown", action="store_true", help="écrit aussi un .md avec en-tête YAML par document")
    args = ap.parse_args(argv)

    if not args.input.exists():
        print(f"Dossier introuvable : {args.input}", file=sys.stderr)
        return 1
    m = run(args.input, args.output, markdown=args.markdown, verbose=True)
    s = m["stats"]
    print(f"{s['n_documents']} documents traités, {s['n_errors']} erreur(s), {s['total_words']} mots au total.")
    print("Par format :", ", ".join(f"{k}={v}" for k, v in sorted(s["by_format"].items())) or "aucun")
    for w in m["warnings"]:
        print(f"  Avertissement : {w['file']} : {w['warning']}")
    for e in m["errors"]:
        print(f"  Erreur : {e['file']} : {e['error']}")
    if m["skipped"]:
        print(f"  Ignorés (format non pris en charge) : {', '.join(m['skipped'])}")
    return 0 if not m["errors"] else 2


if __name__ == "__main__":
    sys.exit(main())
