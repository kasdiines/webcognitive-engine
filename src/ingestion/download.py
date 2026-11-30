"""Télécharge les documents du corpus listés dans data/corpus_manifest.csv.

Usage (depuis la racine du projet, avec internet) :
    python -m src.ingestion.download
    python -m src.ingestion.download --only 01 05 18      # quelques documents
    python -m src.ingestion.download --force              # retélécharger

Règles selon la colonne `format_cible` :
  pdf, html : le fichier est enregistré tel quel ;
  docx      : enregistré tel quel si l'URL est un .docx, sinon la page web est
              convertie en .docx (titres, listes, paragraphes) ;
  txt       : la page web est convertie en texte brut.
Un compte rendu est écrit dans data/download_report.csv.

Erreur « CERTIFICATE_VERIFY_FAILED » (fréquente sous Windows, antivirus ou réseau
d'établissement) : `pip install truststore` suffit en général (utilisé
automatiquement). Dernier recours : l'option --insecure.
"""
from __future__ import annotations

import argparse
import csv
import ssl
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Callable

from .cleaning import normalize_text
from .parsers import parse_html

# Utilise les certificats du système (Windows, macOS) si le paquet truststore est installé
try:
    import truststore

    truststore.inject_into_ssl()
except Exception:  # paquet absent ou Python trop ancien : on garde les certificats par défaut
    pass

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 WebCognitive/1.0 (usage pedagogique)"


def fetch(url: str, timeout: int = 40, insecure: bool = False) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr,en;q=0.8", "Accept": "*/*"})
    ctx = ssl._create_unverified_context() if insecure else None
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read()


def html_to_text(raw: bytes) -> tuple[str, str | None]:
    """Page web (octets) -> (texte nettoyé en markdown léger, titre)."""
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "page.html"
        p.write_bytes(raw)
        parsed = parse_html(p)
    return normalize_text(parsed["text"]), parsed["title"]


def text_to_docx(text: str, title: str | None, dest: Path) -> None:
    import docx

    d = docx.Document()
    if title:
        d.core_properties.title = title
    for block in text.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("#"):
            level = len(block) - len(block.lstrip("#"))
            d.add_heading(block.lstrip("# ").strip(), min(level, 4))
        elif block.startswith("- "):
            for line in block.split("\n"):
                d.add_paragraph(line[2:].strip(), style="List Bullet")
        else:
            d.add_paragraph(block)
    d.save(str(dest))


def _check(raw: bytes, fmt: str) -> str | None:
    """Renvoie un message si le contenu ne ressemble pas au format attendu."""
    if fmt == "pdf" and not raw.lstrip().startswith(b"%PDF"):
        return "le fichier reçu n'est pas un PDF (page d'erreur ou de blocage ?)"
    if fmt == "docx" and not raw.startswith(b"PK"):
        return "le fichier reçu n'est pas un DOCX"
    if fmt in ("html", "txt", "docx") and len(raw) < 200:
        return "contenu presque vide"
    return None


def process_row(row: dict, out_dir: Path, fetch_fn: Callable[[str], bytes], force: bool = False) -> tuple[str, str]:
    dest = out_dir / row["fichier"]
    if dest.exists() and not force:
        return "existe", "déjà présent (utiliser --force pour retélécharger)"
    fmt, url = row["format_cible"], row["url"]
    try:
        raw = fetch_fn(url)
    except Exception as exc:
        msg = f"{type(exc).__name__}: {exc}"
        if "CERTIFICATE_VERIFY_FAILED" in msg:
            msg = "certificat refusé (voir l'aide : pip install truststore, ou option --insecure)"
        elif "404" in msg or "403" in msg:
            msg += " (le site refuse peut-être les téléchargements automatiques : enregistrer à la main)"
        return "erreur", msg

    native_docx = url.lower().endswith(".docx")
    if fmt in ("pdf", "html") or (fmt == "docx" and native_docx):
        problem = _check(raw, fmt)
        if problem:
            return "suspect", problem
        dest.write_bytes(raw)
        return "ok", f"{len(raw)} octets"

    # Conversion d'une page web en docx ou en txt
    problem = _check(raw, "html")
    if problem:
        return "suspect", problem
    text, title = html_to_text(raw)
    if len(text.split()) < 50:
        return "suspect", f"texte extrait trop court ({len(text.split())} mots) : page bloquée ou vide ?"
    if fmt == "docx":
        text_to_docx(text, title, dest)
    else:
        dest.write_text((f"{title}\n\n" if title else "") + text + "\n", encoding="utf-8")
    return "ok", f"converti ({len(text.split())} mots)"


def run(manifest: Path, out_dir: Path, only: list[str] | None = None, force: bool = False, fetch_fn: Callable[[str], bytes] = fetch) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(manifest, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if only:
        rows = [r for r in rows if r["id"] in set(only)]
    report = []
    for row in rows:
        status, detail = process_row(row, out_dir, fetch_fn, force)
        report.append({"id": row["id"], "fichier": row["fichier"], "statut": status, "detail": detail})
        print(f"[{row['id']}] {status:8} {row['fichier']} : {detail}")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Télécharge le corpus WebCognitive")
    ap.add_argument("--manifest", type=Path, default=Path("data/corpus_manifest.csv"))
    ap.add_argument("--output", type=Path, default=Path("data/raw"))
    ap.add_argument("--only", nargs="*", help="identifiants à télécharger (ex. 01 05 18)")
    ap.add_argument("--force", action="store_true", help="retélécharger même si le fichier existe")
    ap.add_argument("--insecure", action="store_true", help="ne pas vérifier les certificats HTTPS (dernier recours, documents publics uniquement)")
    args = ap.parse_args(argv)

    if args.insecure:
        print("Attention : vérification des certificats désactivée.")
    report = run(args.manifest, args.output, args.only, args.force, fetch_fn=lambda u: fetch(u, insecure=args.insecure))
    rpt = args.manifest.parent / "download_report.csv"
    with open(rpt, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "fichier", "statut", "detail"])
        w.writeheader()
        w.writerows(report)
    ok = sum(r["statut"] in ("ok", "existe") for r in report)
    print(f"\n{ok}/{len(report)} documents disponibles. Compte rendu : {rpt}")
    if ok < len(report):
        print("Pour les documents en échec : ouvrir le lien dans le navigateur et enregistrer la page à la main.")
    return 0 if ok == len(report) else 1


if __name__ == "__main__":
    sys.exit(main())
