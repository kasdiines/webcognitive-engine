"""Nettoyage et normalisation du texte brut extrait des documents.

Toutes les fonctions sont pures (texte en entrée, texte en sortie) pour
pouvoir être testées facilement.
"""
from __future__ import annotations

import re
import unicodedata

# Caractères invisibles fréquents dans les pages web et les PDF
_INVISIBLES = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
# Signes typiques d'un texte UTF-8 lu comme du cp1252 ("Ã©" au lieu de "é")
_MOJIBAKE = re.compile(r"Ã[\u0080-\u00bf\u2018-\u203a]|â€")
# Lignes qui ne contiennent qu'un numéro de page : "12", "Page 12", "12 / 40", "- 12 -"
_PAGE_NUMBER = re.compile(
    r"^\s*[-–—]?\s*(?:page|p\.)?\s*\d{1,4}\s*(?:/\s*\d{1,4})?\s*[-–—]?\s*$",
    re.IGNORECASE,
)
# Début de ligne qui doit rester sur sa propre ligne (liste, titre markdown)
_LIST_OR_HEADING = re.compile(r"^\s*(?:[-*•▪◦]\s+|\d{1,2}[.)]\s+|#{1,6}\s+)")
_SENTENCE_END = re.compile(r"[.!?»:;)”\"]$")
# Césures dont le tiret est mal décodé (caractère privé ou U+FFFD) : "trajec<?>\ntoire"
_BROKEN_HYPHEN = re.compile(r"([a-zà-öø-ÿ])[\ufffd\ue000-\uf8ff]\s*([a-zà-öø-ÿ])")
# Autres tirets Unicode en fin de ligne : "exem\u2010\nple"
_UNICODE_HYPHEN = re.compile(r"([a-zà-öø-ÿ])[\u2010-\u2012][ \t]*\n[ \t]*([a-zà-öø-ÿ])")


def fix_encoding(text: str) -> str:
    """Répare le texte mal décodé (ex. 'Ã©' -> 'é') quand c'est possible."""
    if not _MOJIBAKE.search(text):
        return text
    for codec in ("cp1252", "latin-1"):
        try:
            return text.encode(codec).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
    return text


def remove_page_numbers(text: str) -> str:
    """Supprime les lignes ne contenant qu'un numéro de page."""
    return "\n".join(l for l in text.split("\n") if not _PAGE_NUMBER.match(l))


def _reflow_block(block: str) -> str:
    """Reconstitue les paragraphes d'un bloc dont les lignes sont coupées à largeur fixe.

    On recolle les lignes avec un espace sauf dans ces cas :
    - la ligne commence une liste ou un titre markdown : elle reste sur sa propre ligne ;
    - la ligne précédente est courte (fin de paragraphe ou titre) et la suivante
      commence par une majuscule : retour à la ligne, avec un paragraphe si la
      ligne précédente finit une phrase.
    Une ligne qui commence par une minuscule, ou qui suit une ligne presque pleine,
    continue toujours la phrase.
    """
    lines = [l.strip() for l in block.split("\n") if l.strip()]
    if not lines:
        return ""
    lengths = sorted(len(l) for l in lines)
    width = lengths[int(0.9 * (len(lengths) - 1))]  # largeur typique d'une ligne pleine
    out: list[str] = []
    prev_raw = ""  # dernière ligne physique lue (et non le paragraphe déjà recollé)
    for line in lines:
        if not out:
            out.append(line)
        elif _LIST_OR_HEADING.match(line) or _LIST_OR_HEADING.match(prev_raw):
            out.append(line)  # nouvelle ligne conservée (liste, titre)
        elif line[0].islower():
            out[-1] = out[-1] + " " + line  # la phrase continue
        elif len(prev_raw) >= 0.75 * width:
            out[-1] = out[-1] + " " + line  # ligne précédente pleine : même paragraphe
        elif _SENTENCE_END.search(prev_raw):
            out.append("\n" + line)  # nouveau paragraphe
        else:
            out.append(line)  # titre ou ligne courte : retour à la ligne simple
        prev_raw = line
    return "\n".join(out)


def normalize_text(text: str, *, drop_page_numbers: bool = True) -> str:
    """Nettoie un texte brut : encodage, espaces, césures, sauts de ligne, paragraphes."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", fix_encoding(text))
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ").replace("\t", " ")
    text = _INVISIBLES.sub("", text)
    if drop_page_numbers:
        text = remove_page_numbers(text)
    # Césures en fin de ligne : "exem-\nple" -> "exemple"
    text = re.sub(r"([a-zà-öø-ÿ])-\n([a-zà-öø-ÿ])", r"\1\2", text)
    text = _UNICODE_HYPHEN.sub(r"\1\2", text)
    text = _BROKEN_HYPHEN.sub(r"\1\2", text)
    # Espaces multiples et espaces en fin de ligne
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r" +\n", "\n", text)
    # Paragraphes = blocs séparés par au moins une ligne vide
    blocks = re.split(r"\n\s*\n+", text)
    paragraphs = [_reflow_block(b) for b in blocks]
    text = "\n\n".join(p for p in paragraphs if p)
    return text.strip()