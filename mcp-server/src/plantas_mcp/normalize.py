"""Utilidades de normalización de texto, nombres científicos y HTML."""

from __future__ import annotations

import html
import re
import unicodedata
from typing import Any

RANK_WORDS = {
    "var",
    "subsp",
    "ssp",
    "f",
    "forma",
    "subvar",
    "nothosubsp",
    "nothovar",
    "cv",
}

RANK_ES = {
    "SPECIES": "especie",
    "GENUS": "género",
    "FAMILY": "familia",
    "SUBSPECIES": "subespecie",
    "VARIETY": "variedad",
    "FORM": "forma",
    "SECTION": "sección",
    "SUBGENUS": "subgénero",
    "ORDER": "orden",
    "CLASS": "clase",
    "PHYLUM": "filo",
    "KINGDOM": "reino",
}

PLANTAE_ICONIC_ID = 47126


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_text(text: str) -> str:
    """Minúsculas, sin acentos, sin puntuación y con espacios colapsados."""
    if not text:
        return ""
    text = strip_accents(str(text)).lower()
    text = re.sub(r"['’`\"“”]", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokens(text: str) -> list[str]:
    return [t for t in normalize_text(text).split() if t]


def normalize_sci(name: str) -> str:
    """Normaliza un nombre científico eliminando palabras de rango (var., subsp., cv.)."""
    text = normalize_text(name)
    return " ".join(tok for tok in text.split() if tok not in RANK_WORDS)


def genus_species(name: str) -> tuple[str, str]:
    """Devuelve (género, epíteto) normalizados; epíteto vacío si es monomio."""
    parts = normalize_sci(name).split()
    if not parts:
        return "", ""
    return parts[0], parts[1] if len(parts) > 1 else ""


def same_species(a: str, b: str) -> bool:
    ga, sa = genus_species(a)
    gb, sb = genus_species(b)
    if not ga or ga != gb:
        return False
    return sa == sb


def same_genus(a: str, b: str) -> bool:
    ga, _ = genus_species(a)
    gb, _ = genus_species(b)
    return bool(ga) and ga == gb


def extract_cultivar_from_quotes(query: str) -> tuple[str, str | None]:
    """Extrae un cultivar entre comillas ('Confetti', “Confetti”) y devuelve la consulta limpia."""
    match = re.search(r"['‘’`\"“”]([^'‘’`\"“”]{1,60})['‘’`\"“”]", query)
    if not match:
        return query.strip(), None
    cultivar = match.group(1).strip()
    clean = (query[: match.start()] + " " + query[match.end() :]).strip()
    clean = re.sub(r"\s+", " ", clean)
    return clean, cultivar or None


def slugify(text: str) -> str:
    text = strip_accents(str(text)).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")


def clean_html_text(fragment: str | None) -> str:
    """Convierte un fragmento HTML (p. ej. resúmenes de Europe PMC) en texto limpio."""
    if not fragment:
        return ""
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str | None, limit: int) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return (cut or text[:limit]).rstrip(",.;:") + " […]"


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Reconstruye el resumen de OpenAlex a partir de su índice invertido."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    positions: dict[int, str] = {}
    for word, idxs in inverted_index.items():
        if not isinstance(idxs, list):
            continue
        for idx in idxs:
            if isinstance(idx, int) and 0 <= idx < 10000:
                positions[idx] = word
    if not positions:
        return ""
    return " ".join(positions[i] for i in sorted(positions))


def rank_es(rank: str | None) -> str:
    if not rank:
        return "desconocido"
    key = str(rank).upper()
    return RANK_ES.get(key, key.lower())


def dedupe_ci(items: list[str], limit: int | None = None) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        item = re.sub(r"\s+", " ", str(item)).strip()
        if not item:
            continue
        key = normalize_text(item)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(item)
        if limit and len(out) >= limit:
            break
    return out


def first_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
