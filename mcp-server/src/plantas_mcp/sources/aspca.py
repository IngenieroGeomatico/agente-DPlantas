"""ASPCA Animal Poison Control: plantas tóxicas y no tóxicas para perros, gatos y caballos.

No existe API pública; se consulta la ficha pública de ASPCA y se valida que el
nombre científico de la página coincida con la planta buscada.
"""

from __future__ import annotations

import asyncio
import re
import time
from typing import Any
from urllib.parse import quote

from bs4 import BeautifulSoup

from ..http import SourceError, get_http
from ..normalize import (
    dedupe_ci,
    normalize_sci,
    same_genus,
    same_species,
    slugify,
)

BASE = "https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants/"
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0 Safari/537.36 agente-DPlantas/0.1"
    ),
    "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
}
LABELS = [
    "Scientific Name",
    "Family",
    "Toxicity",
    "Toxic Principles",
    "Clinical Signs",
    "Additional Information",
]
# Caché de slugs que ya devolvieron 404 para no repetir peticiones.
_NOT_FOUND: dict[str, float] = {}


def _clean_text(html_text: str) -> str:
    soup = BeautifulSoup(html_text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text)
    return text


def parse_aspca_html(html_text: str) -> dict[str, Any] | None:
    """Extrae los campos estructurados de una ficha de planta de ASPCA."""
    text = _clean_text(html_text)
    label_positions: list[tuple[int, int, str]] = []
    for label in LABELS:
        for match in re.finditer(re.escape(label) + r"\s*:", text):
            label_positions.append((match.start(), match.end(), label))
    if not label_positions:
        return None
    label_positions.sort()
    fields: dict[str, str] = {}
    for idx, (_, end, label) in enumerate(label_positions):
        next_start = label_positions[idx + 1][0] if idx + 1 < len(label_positions) else len(text)
        value = text[end:next_start].strip()
        # Recorta avisos legales que siguen al último campo.
        value = re.split(
            r"If you suspect your pet|Browse To|Was this information helpful|Sign up to receive",
            value,
            maxsplit=1,
        )[0].strip()
        if label not in fields or len(value) > len(fields[label]):
            fields[label] = value
    scientific = fields.get("Scientific Name", "").strip()
    if not scientific:
        return None
    return {
        "nombre_cientifico_aspca": scientific.rstrip(",."),
        "familia": fields.get("Family") or None,
        "toxicidad_texto": fields.get("Toxicity") or None,
        "principios_toxicos": fields.get("Toxic Principles") or None,
        "signos_clinicos": fields.get("Clinical Signs") or None,
        "informacion_adicional": fields.get("Additional Information") or None,
    }


def parse_toxicity(tox_text: str | None) -> dict[str, bool | None]:
    """Convierte 'Toxic to Dogs, Non-Toxic to Cats' en booleanos por especie."""
    result: dict[str, bool | None] = {"perros": None, "gatos": None, "caballos": None}
    if not tox_text:
        return result
    mapping = {"dogs": "perros", "cats": "gatos", "horses": "caballos"}
    for match in re.finditer(r"(non[-\s]?toxic|toxic)\s+to\s+(dogs|cats|horses)", tox_text, re.I):
        kind = match.group(1).lower()
        animal = mapping[match.group(2).lower()]
        result[animal] = not kind.startswith("non")
    return result


def candidate_slugs(
    scientific_name: str,
    common_names: list[str] | None = None,
    synonyms: list[str] | None = None,
    *,
    limit: int = 16,
) -> list[str]:
    names: list[str] = []
    if common_names:
        names.extend(common_names)
    if synonyms:
        names.extend(synonyms)
    names.append(scientific_name)
    slugs: list[str] = []
    seen: set[str] = set()
    for raw in names:
        if not raw:
            continue
        # Algunos nombres comunes de GBIF traen varias alternativas separadas por comas.
        parts = re.split(r"[,;/|()]", raw)
        for part in [raw, *parts]:
            variants = [part, part.replace("'", "").replace("’", "")]
            for variant in variants:
                slug = slugify(variant)
                if not slug or len(slug) < 3 or len(slug) > 70:
                    continue
                if slug in seen:
                    continue
                seen.add(slug)
                slugs.append(slug)
                if len(slugs) >= limit:
                    return slugs
    return slugs


def _matches_target(aspca_scientific: str, targets: list[str]) -> tuple[bool, bool]:
    """Devuelve (coincide, es_exacta) comparando con el nombre aceptado y sinónimos."""
    for target in targets:
        if not target:
            continue
        if same_species(aspca_scientific, target):
            return True, True
        # Sinónimo con el mismo epíteto específico pero otro género (p. ej. Sansevieria/Dracaena)
        ga, sa = normalize_sci(aspca_scientific).split()[:2] if len(normalize_sci(aspca_scientific).split()) > 1 else ("", "")
        _, sb = (normalize_sci(target).split() + [""])[:2]
        if sa and sb and sa == sb and len(sa) > 2:
            return True, False
    for target in targets:
        if target and same_genus(aspca_scientific, target):
            return True, False
    return False, False


async def _fetch_slug(slug: str) -> tuple[str, dict[str, Any] | None]:
    miss_at = _NOT_FOUND.get(slug)
    if miss_at and time.time() - miss_at < 24 * 3600:
        return slug, None
    try:
        content, content_type, _, encoding = await get_http().get_bytes(
            BASE + slug,
            headers=BROWSER_HEADERS,
            ttl=24 * 3600,
            retries=1,
            timeout=20.0,
            max_bytes=600_000,
        )
    except SourceError as exc:
        if "404" in str(exc) or "error HTTP 4" in str(exc):
            _NOT_FOUND[slug] = time.time()
        return slug, None
    if "html" not in content_type.lower():
        return slug, None
    html_text = content.decode(encoding or "utf-8", errors="replace")
    parsed = parse_aspca_html(html_text)
    return slug, parsed


async def lookup_toxicity(
    scientific_name: str,
    *,
    common_names: list[str] | None = None,
    synonyms: list[str] | None = None,
) -> dict[str, Any]:
    targets = dedupe_ci([scientific_name, *(synonyms or [])])
    slugs = candidate_slugs(scientific_name, common_names, synonyms, limit=16)
    semaphore = asyncio.Semaphore(4)

    async def guarded(slug: str) -> tuple[str, dict[str, Any] | None]:
        async with semaphore:
            return await _fetch_slug(slug)

    results = await asyncio.gather(*(guarded(s) for s in slugs), return_exceptions=True)
    matches: list[tuple[int, str, dict[str, Any]]] = []
    for res in results:
        if isinstance(res, Exception) or res is None:
            continue
        slug, parsed = res
        if not parsed:
            continue
        matched, exact = _matches_target(parsed["nombre_cientifico_aspca"], targets)
        if not matched:
            continue
        # Preferimos coincidencia exacta de especie, luego sinónimo y luego género.
        priority = 0 if exact else 1
        matches.append((priority, slug, parsed))
    if not matches:
        return {
            "encontrado": False,
            "nombre_cientifico_consultado": scientific_name,
            "slugs_probados": slugs,
            "fuente": {
                "nombre": "ASPCA Animal Poison Control",
                "url": BASE,
            },
            "aviso": (
                "No se encontró una ficha de ASPCA para esta planta con los nombres probados. "
                "No asumas que es no tóxica: busca en la web oficial de ASPCA o consulta a un veterinario."
            ),
        }
    matches.sort(key=lambda m: m[0])
    priority, slug, parsed = matches[0]
    tox = parse_toxicity(parsed.get("toxicidad_texto"))
    any_toxic = any(v is True for v in tox.values())
    return {
        "encontrado": True,
        "coincidencia_exacta": priority == 0,
        "nombre_cientifico_consultado": scientific_name,
        "nombre_cientifico_aspca": parsed["nombre_cientifico_aspca"],
        "familia": parsed.get("familia"),
        "toxicidad": tox,
        "toxicidad_texto_original": parsed.get("toxicidad_texto"),
        "resumen": (
            "Tóxica para al menos una especie de mascota"
            if any_toxic
            else ("No tóxica según ASPCA para perros, gatos y caballos" if tox and all(v is False for v in tox.values()) else "Toxicidad no concluyente")
        ),
        "principios_toxicos": parsed.get("principios_toxicos"),
        "signos_clinicos": parsed.get("signos_clinicos"),
        "informacion_adicional": parsed.get("informacion_adicional"),
        "fuente": {
            "nombre": "ASPCA Animal Poison Control",
            "url": BASE + quote(slug),
        },
        "aviso": (
            "Información orientativa de ASPCA; no sustituye la valoración veterinaria. "
            "Ante ingestión sospechada, contacta con tu veterinario o con un servicio de toxicología."
        ),
    }
