"""GBIF Species API: taxonomía, nombres vernáculos, distribución, sinónimos y descripciones."""

from __future__ import annotations

from typing import Any

from ..http import SourceError, get_http
from ..normalize import dedupe_ci, normalize_text, truncate

GBIF = "https://api.gbif.org/v1"
_PLANT_RANKS = {"SPECIES", "GENUS", "SUBSPECIES", "VARIETY", "FORM", "FAMILY", "ORDER", "CLASS"}


def _summary(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "gbif_key": data.get("usageKey") or data.get("key"),
        "nombre_cientifico": data.get("scientificName"),
        "nombre_canonico": data.get("canonicalName"),
        "autoria": data.get("authorship"),
        "rango": str(data.get("rank") or "").lower() or None,
        "estado": data.get("status") or data.get("taxonomicStatus"),
        "familia": data.get("family"),
        "genero": data.get("genus"),
        "especie": data.get("species"),
        "reino": data.get("kingdom"),
        "publicado_en": data.get("publishedIn"),
        "confianza": data.get("confidence"),
        "tipo_coincidencia": data.get("matchType"),
    }


async def match_name(name: str) -> dict[str, Any] | None:
    """Coincidencia taxonómica de GBIF. Devuelve None si no hay coincidencia vegetal."""
    data = await get_http().get_json(
        f"{GBIF}/species/match",
        params={"name": name},
        ttl=12 * 3600,
    )
    if not data or data.get("matchType") == "NONE":
        return None
    if data.get("rank") and str(data.get("rank")).upper() not in _PLANT_RANKS:
        return None
    if data.get("status") == "SYNONYM" and data.get("acceptedUsageKey"):
        accepted = await species_detail(int(data["acceptedUsageKey"]))
        if accepted is not None:
            result = _summary(data)
            result["aceptado"] = accepted
            return result
    if data.get("kingdom") and data.get("kingdom") != "Plantae":
        return None
    detail = await species_detail(int(data["usageKey"])) if data.get("usageKey") else None
    if detail is None:
        # Algunas coincidencias de rango superior no traen usageKey; si no es Plantae, descartar.
        if data.get("kingdom") != "Plantae":
            return None
        return _summary(data)
    # Conserva la confianza y el tipo de coincidencia que solo trae /species/match.
    detail["confianza"] = data.get("confidence")
    detail["tipo_coincidencia"] = data.get("matchType")
    if data.get("status") == "SYNONYM" and data.get("acceptedUsageKey"):
        detail["estado"] = "SYNONYM"
        detail["nombre_coincidente"] = data.get("scientificName")
    return detail


async def species_detail(key: int) -> dict[str, Any] | None:
    data = await get_http().get_json(f"{GBIF}/species/{key}", ttl=12 * 3600)
    if not data or data.get("kingdom") != "Plantae":
        return None
    out = _summary(data)
    out.update(
        {
            "gbif_key": data.get("key"),
            "nombre_cientifico": data.get("scientificName"),
            "nombre_canonico": data.get("canonicalName"),
            "estado": data.get("taxonomicStatus"),
            "rango": str(data.get("rank") or "").lower() or None,
            "url": f"https://www.gbif.org/species/{data.get('key')}",
        }
    )
    return out


async def vernacular_names(key: int, *, limit: int = 100) -> dict[str, list[str]]:
    try:
        data = await get_http().get_json(
            f"{GBIF}/species/{key}/vernacularNames",
            params={"limit": limit},
            ttl=24 * 3600,
        )
    except SourceError:
        return {"es": [], "en": [], "otros": []}
    es: list[str] = []
    en: list[str] = []
    other: list[str] = []
    for item in data.get("results") or []:
        name = (item.get("vernacularName") or "").strip()
        if not name:
            continue
        lang = str(item.get("language") or "").lower()
        if lang.startswith("spa") or lang in {"es", "cast", "cat"}:
            es.append(name)
        elif lang.startswith("eng") or lang == "en":
            en.append(name)
        else:
            other.append(name)
    return {"es": dedupe_ci(es, 20), "en": dedupe_ci(en, 20), "otros": dedupe_ci(other, 10)}


async def synonyms(key: int, *, limit: int = 25) -> list[dict[str, Any]]:
    try:
        data = await get_http().get_json(
            f"{GBIF}/species/{key}/synonyms",
            params={"limit": limit},
            ttl=24 * 3600,
        )
    except SourceError:
        return []
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in data.get("results") or []:
        canonical = item.get("canonicalName") or item.get("scientificName")
        if not canonical:
            continue
        norm = normalize_text(canonical)
        if norm in seen:
            continue
        seen.add(norm)
        out.append(
            {
                "nombre": item.get("scientificName") or canonical,
                "nombre_canonico": canonical,
                "estado": item.get("taxonomicStatus"),
                "publicado_en": item.get("publishedIn"),
            }
        )
        if len(out) >= 12:
            break
    return out


async def distributions(key: int, *, limit: int = 200) -> dict[str, list[str]]:
    try:
        data = await get_http().get_json(
            f"{GBIF}/species/{key}/distributions",
            params={"limit": limit},
            ttl=24 * 3600,
        )
    except SourceError:
        return {"nativas": [], "introducidas": [], "otras": []}
    native: list[str] = []
    introduced: list[str] = []
    other: list[str] = []
    for item in data.get("results") or []:
        locality = (item.get("locality") or "").strip()
        if not locality:
            continue
        means = str(item.get("establishmentMeans") or "").upper()
        if "INTRODUCED" in means or "INVASIVE" in means:
            introduced.append(locality)
        elif item.get("source") == "Catalogue of Life":
            native.append(locality)
        elif not means and item.get("status") in (None, "PRESENT", "NATIVE"):
            other.append(locality)
    # Si Catalogue of Life no aportó localidades nativas, usa las otras fuentes sin estatus introducido.
    if not native:
        native = other
        other = []
    return {
        "nativas": dedupe_ci(native, 60),
        "introducidas": dedupe_ci(introduced, 20),
        "otras": dedupe_ci(other, 20)[:10],
    }


async def descriptions(key: int, *, limit: int = 20) -> list[dict[str, Any]]:
    try:
        data = await get_http().get_json(
            f"{GBIF}/species/{key}/descriptions",
            params={"limit": limit},
            ttl=24 * 3600,
        )
    except SourceError:
        return []
    collected: list[tuple[int, dict[str, Any]]] = []
    seen: set[str] = set()
    for item in data.get("results") or []:
        desc = (item.get("description") or "").strip()
        if len(desc) < 150:
            continue
        if desc.lower().startswith(("for more details", "see ", "cf.")):
            continue
        norm = normalize_text(desc[:120])
        if norm in seen:
            continue
        seen.add(norm)
        lang = str(item.get("language") or "").lower()
        if lang and not (lang.startswith("eng") or lang.startswith("spa") or lang in {"en", "es"}):
            continue
        source = item.get("source")
        desc_type = str(item.get("type") or "").lower()
        priority = 0 if desc_type in {"description", "diagnosis", "morphology"} else 1
        collected.append(
            (
                priority,
                {
                    "tipo": item.get("type"),
                    "idioma": lang or None,
                    "texto": truncate(desc, 700),
                    "fuente": source,
                },
            )
        )
    collected.sort(key=lambda pair: pair[0])
    return [entry for _, entry in collected[:3]]


async def full_profile(key: int) -> dict[str, Any]:
    import asyncio

    detail, vernacular, syns, dist, descs = await asyncio.gather(
        species_detail(key),
        vernacular_names(key),
        synonyms(key),
        distributions(key),
        descriptions(key),
        return_exceptions=True,
    )
    result: dict[str, Any] = {"gbif_key": key, "url": f"https://www.gbif.org/species/{key}"}
    if isinstance(detail, dict):
        result["taxonomia"] = detail
    if isinstance(vernacular, dict):
        result["nombres_vernaculos"] = vernacular
    if isinstance(syns, list):
        result["sinonimos"] = syns
    if isinstance(dist, dict):
        result["distribucion"] = dist
    if isinstance(descs, list):
        result["descripciones"] = descs
    return result
