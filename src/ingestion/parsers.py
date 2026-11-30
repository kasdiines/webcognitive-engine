"""Lecture des différents formats (PDF, HTML, DOCX, TXT/Markdown).

Chaque parseur renvoie un dictionnaire :
    {"text": str, "title": str | None, "author": str | None,
     "date": str | None, "n_pages": int | None}
Le texte retourné est brut : le nettoyage final est fait par cleaning.normalize_text.
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from pathlib import Path

SUPPORTED = {
    ".pdf": "pdf",
    ".html": "html",
    ".htm": "html",
    ".docx": "docx",
    ".txt": "txt",
    ".md": "txt",
    ".markdown": "txt",
}


# --------------------------------------------------------------------------- PDF
def _edge_key(line: str) -> str:
    """Clé de comparaison d'une ligne d'en-tête/pied de page (les chiffres sont masqués)."""
    return re.sub(r"\d+", "#", line.strip().lower())


def strip_headers_footers(pages: list[str], n_edge: int = 2, threshold: float = 0.5, min_pages: int = 3) -> list[str]:
    """Retire les lignes répétées en haut ou en bas d'au moins `threshold` des pages."""
    if len(pages) < min_pages:
        return pages
    split = [[l for l in p.split("\n")] for p in pages]
    counter: Counter[str] = Counter()
    for lines in split:
        non_empty = [l for l in lines if l.strip()]
        n = min(n_edge, len(non_empty) // 2)  # évite que haut et bas se recouvrent sur les pages courtes
        edges = non_empty[:n] + non_empty[len(non_empty) - n:]
        counter.update({_edge_key(l) for l in edges})
    repeated = {k for k, c in counter.items() if c / len(pages) >= threshold and k}
    cleaned = []
    for lines in split:
        non_empty_idx = [i for i, l in enumerate(lines) if l.strip()]
        n = min(n_edge, len(non_empty_idx) // 2)
        edge_idx = set(non_empty_idx[:n] + non_empty_idx[len(non_empty_idx) - n:])
        kept = [l for i, l in enumerate(lines) if not (i in edge_idx and _edge_key(l) in repeated)]
        cleaned.append("\n".join(kept))
    return cleaned


def _median(values: list[float]) -> float:
    v = sorted(values)
    return v[len(v) // 2] if v else 0.0


def _page_text_with_layout(textpage) -> str | None:
    """Texte d'une page avec des lignes vides aux endroits où la mise en page montre un changement
    de paragraphe (grand espace vertical) ou un titre (police plus grande).

    Renvoie None si l'analyse échoue ou semble peu fiable : on utilise alors le texte simple.
    """
    try:
        n = textpage.count_rects()
        items = []  # (texte, bas, haut)
        for i in range(n):
            left, bottom, right, top = textpage.get_rect(i)
            txt = (textpage.get_text_bounded(left, bottom, right, top) or "").replace("\r", " ").replace("\n", " ").strip()
            if txt:
                items.append([txt, bottom, top])
        if len(items) < 2:
            return None
        heights = [t - b for _, b, t in items if t - b > 0]
        med_h = _median(heights)
        if med_h <= 0:
            return None
        # Fusion des morceaux situés sur la même ligne
        lines = [items[0]]
        for txt, b, t in items[1:]:
            prev = lines[-1]
            if abs(prev[2] - t) < 0.4 * med_h:
                prev[0] += " " + txt
                prev[1], prev[2] = min(prev[1], b), max(prev[2], t)
            else:
                lines.append([txt, b, t])
        pitches = [lines[i - 1][2] - lines[i][2] for i in range(1, len(lines)) if lines[i - 1][2] - lines[i][2] > 0.5 * med_h]
        # Interligne normal : premier quartile (la médiane serait faussée par les espaces entre paragraphes)
        pitch = (sorted(pitches)[len(pitches) // 4] if pitches else 1.2 * med_h)
        out: list[str] = []
        prev_heading = False
        for i, (txt, b, t) in enumerate(lines):
            heading = (t - b) > 1.12 * med_h
            if i > 0:
                d = lines[i - 1][2] - t  # distance verticale entre deux lignes (positive = vers le bas)
                if heading or prev_heading or d > 1.4 * pitch or d < -0.5 * med_h:
                    out.append("")
            out.append(txt)
            prev_heading = heading
        text = "\n".join(out)
        # Contrôle de cohérence avec le texte simple (caractères perdus ou dupliqués ?)
        plain = textpage.get_text_range() or ""
        a, c = len("".join(text.split())), len("".join(plain.split()))
        if c == 0 or abs(a - c) > 0.05 * c:
            return None
        return text
    except Exception:
        return None


def _read_pdf_pdfium(path: Path) -> tuple[list[str], dict]:
    """Lecture rapide avec pypdfium2 (installé avec pdfplumber)."""
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(path))
    pages: list[str] = []
    try:
        try:
            meta = dict(pdf.get_metadata_dict())
        except Exception:
            meta = {}
        for i in range(len(pdf)):
            page = pdf[i]
            textpage = page.get_textpage()
            laid_out = _page_text_with_layout(textpage)
            if laid_out is None:
                laid_out = (textpage.get_text_range() or "").replace("\r\n", "\n").replace("\r", "\n")
            pages.append(laid_out)
            textpage.close()
            page.close()
    finally:
        pdf.close()
    return pages, meta


def _read_pdf_pdfplumber(path: Path) -> tuple[list[str], dict]:
    """Lecture plus lente mais parfois plus fidèle (repli)."""
    import pdfplumber

    with pdfplumber.open(path) as pdf:
        meta = pdf.metadata or {}
        pages = [(page.extract_text() or "") for page in pdf.pages]
    return pages, dict(meta)


def _read_pdf_pypdf(path: Path) -> tuple[list[str], dict]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    meta = {k.lstrip("/"): v for k, v in dict(reader.metadata or {}).items()}
    return [(p.extract_text() or "") for p in reader.pages], meta


def parse_pdf(path: Path) -> dict:
    """Essaie pypdfium2 (rapide), puis pdfplumber, puis pypdf si le texte est vide ou si la lecture échoue."""
    pages: list[str] = []
    meta: dict = {}
    opened = False
    last_error: Exception | None = None
    for reader in (_read_pdf_pdfium, _read_pdf_pdfplumber, _read_pdf_pypdf):
        try:
            pages, meta = reader(path)
        except Exception as exc:
            last_error = exc
            continue
        opened = True
        if sum(len(p.strip()) for p in pages) >= 20:
            break
    if not opened:  # aucun lecteur n'a pu ouvrir le fichier : PDF corrompu ou faux PDF
        raise ValueError(f"PDF illisible ({type(last_error).__name__}: {last_error})")
    pages = strip_headers_footers(pages)
    return {
        "text": "\n\n".join(pages),
        "title": (meta.get("Title") or None),
        "author": (meta.get("Author") or None),
        "date": _pdf_date(meta.get("CreationDate")),
        "n_pages": len(pages),
    }


def _pdf_date(raw) -> str | None:
    """'D:20260310120000+01'00'' -> '2026-03-10'."""
    if not raw:
        return None
    m = re.search(r"(\d{4})(\d{2})(\d{2})", str(raw))
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None


# -------------------------------------------------------------------------- HTML
_DROP_TAGS = ["script", "style", "noscript", "svg", "iframe", "nav", "footer", "aside", "form", "button", "template"]
_DROP_HINTS = re.compile(r"cookie|consent|advert|newsletter|sidebar|popup|modal|paywall", re.IGNORECASE)
_BLOCKS = ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre", "blockquote"]


def _meta(soup, *names: str) -> str | None:
    for n in names:
        tag = soup.find("meta", attrs={"name": n}) or soup.find("meta", attrs={"property": n})
        if tag and tag.get("content"):
            return tag["content"].strip()
    return None


def _link_density(node, text: str) -> float:
    """Part du texte d'un bloc qui est dans des liens (1.0 = bloc fait uniquement de liens)."""
    link_chars = sum(len(a.get_text(" ", strip=True)) for a in node.find_all("a"))
    return link_chars / max(len(text), 1)


def _iso_date(value: str | None) -> str | None:
    """Convertit '2021-11-30T18:07', '30/11/2021 18:07:48' ou '2021-11-30' en '2021-11-30'."""
    if not value:
        return None
    m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})", value)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.match(r"\s*(\d{2})/(\d{2})/(\d{4})", value)
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return value[:10]


_NEVER_CONTENT = {"script", "style", "noscript", "svg", "iframe", "template"}


def _blocks(container, fallback: bool) -> list[tuple[str, str]]:
    """Blocs de texte (titres, paragraphes, puces) d'une zone de la page."""
    parts: list[tuple[str, str]] = []  # (type, texte)
    for el in container.find_all(_BLOCKS):
        if el.name == "blockquote" and el.find("p"):
            continue  # le contenu sera lu via les <p> internes
        if el.name == "p" and el.find_parent("li"):
            continue
        node = el
        if el.name == "li" and el.find(["ul", "ol"]):
            node = copy.copy(el)
            for sub in node.find_all(["ul", "ol"]):
                sub.decompose()
        text = node.get_text(" ", strip=True)
        if not text:
            continue
        if fallback and el.name in ("li", "p") and _link_density(node, text) > 0.8 and len(text) < 150:
            continue  # bloc quasi entièrement fait de liens : menu, pied de page, partage
        if el.name.startswith("h") and len(el.name) == 2:
            parts.append(("h", "#" * int(el.name[1]) + " " + text))
        elif el.name == "li":
            parts.append(("li", "- " + text))
        else:
            parts.append(("p", text))
    if not parts:
        # Page dont le texte est dans des <div> ou <span> : on prend le texte brut ligne par ligne
        lines = [l.strip() for l in container.get_text("\n", strip=True).split("\n") if l.strip()]
        parts = [("p", l) for l in lines]
    return parts


def _n_words(parts: list[tuple[str, str]]) -> int:
    return sum(len(t.split()) for _, t in parts)


def parse_html(path: Path) -> dict:
    from bs4 import BeautifulSoup

    raw = path.read_bytes()
    soup = BeautifulSoup(raw, "lxml")

    title = _meta(soup, "og:title", "twitter:title")
    if not title:
        h1 = soup.find("h1")
        title = h1.get_text(" ", strip=True) if h1 else (soup.title.get_text(strip=True) if soup.title else None)
    author = _meta(soup, "author", "article:author")
    date = _meta(soup, "article:published_time", "date", "datePublished")
    if not date:
        t = soup.find("time", attrs={"datetime": True})
        date = t["datetime"] if t else None
    date = _iso_date(date)

    # Suppression des éléments parasites (menus, scripts, bandeaux cookies…).
    # Garde-fou : on ne supprime jamais <html>, <body> ni un élément qui contient une grande
    # partie du texte de la page (certains sites mettent « modal » ou « cookie » dans la classe
    # de la page entière, ou enveloppent tout dans un <form>).
    total = len(soup.get_text(" ", strip=True)) or 1

    def too_big(el) -> bool:
        return len(el.get_text(" ", strip=True)) > 0.4 * total

    for tag in soup.find_all(_DROP_TAGS):
        if tag.attrs is None:
            continue
        if tag.name not in _NEVER_CONTENT and too_big(tag):
            continue
        tag.decompose()
    for el in soup.find_all(True):
        if el.attrs is None or el.name in ("html", "body"):  # déjà supprimé, ou page entière
            continue
        hints = " ".join([" ".join(el.get("class", [])), el.get("id", "") or ""])
        if _DROP_HINTS.search(hints) and not too_big(el):
            el.decompose()

    # Zone principale : on compare toutes les candidates et on garde la plus riche en texte.
    candidates = list(soup.find_all("article"))
    for sel in (
        soup.find("main"),
        soup.find(attrs={"role": "main"}),
        soup.find(id=re.compile(r"^(main|content|main-content|maincontent|contenu)$", re.IGNORECASE)),
    ):
        if sel is not None:
            candidates.append(sel)
    body = soup.body or soup
    body_parts = _blocks(body, fallback=True)

    best_parts: list[tuple[str, str]] = []
    for cand in candidates:
        parts = _blocks(cand, fallback=False)
        if _n_words(parts) > _n_words(best_parts):
            best_parts = parts
    # La zone repérée n'est retenue que si elle contient l'essentiel du texte de la page
    # (sinon c'était un simple aperçu, et l'article se trouve ailleurs : on lit toute la page).
    parts = best_parts if _n_words(best_parts) >= 0.5 * _n_words(body_parts) and best_parts else body_parts

    out: list[str] = []
    for i, (kind, text) in enumerate(parts):
        sep = "\n" if (kind == "li" and i > 0 and parts[i - 1][0] == "li") else "\n\n"
        out.append((sep if out else "") + text)
    return {"text": "".join(out), "title": title, "author": author, "date": date, "n_pages": None}


# -------------------------------------------------------------------------- DOCX
def parse_docx(path: Path) -> dict:
    import docx

    d = docx.Document(str(path))
    parts: list[str] = []
    first_heading = None
    for p in d.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        style = (p.style.name or "") if p.style is not None else ""
        if style.lower().startswith(("heading", "titre")):
            m = re.search(r"(\d)", style)
            level = int(m.group(1)) if m else 1
            parts.append("#" * level + " " + text)
            first_heading = first_heading or text
        elif style.lower().startswith("list"):
            parts.append("- " + text)
        else:
            parts.append(text)
    for table in d.tables:
        rows = []
        for row in table.rows:
            rows.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))
        parts.append("\n".join(rows))
    cp = d.core_properties
    date = cp.created.date().isoformat() if cp.created else None
    return {
        "text": "\n\n".join(parts),
        "title": (cp.title or first_heading or None),
        "author": (cp.author or None),
        "date": date,
        "n_pages": None,
    }


# --------------------------------------------------------------------------- TXT
def read_text_file(path: Path) -> str:
    """Lit un fichier texte en essayant plusieurs encodages."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def parse_txt(path: Path) -> dict:
    text = read_text_file(path)
    first = next((l.strip() for l in text.splitlines() if l.strip()), None)
    title = first.lstrip("# ").strip() if first and len(first) <= 150 else None
    return {"text": text, "title": title, "author": None, "date": None, "n_pages": None}


PARSERS = {"pdf": parse_pdf, "html": parse_html, "docx": parse_docx, "txt": parse_txt}


def parse_file(path: Path) -> tuple[str, dict]:
    """Détecte le format d'après l'extension et renvoie (format, résultat du parseur)."""
    fmt = SUPPORTED.get(path.suffix.lower())
    if fmt is None:
        raise ValueError(f"Format non pris en charge : {path.suffix}")
    return fmt, PARSERS[fmt](path)
