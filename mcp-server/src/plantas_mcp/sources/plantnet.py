"""Pl@ntNet Identify, PlantUse y GeoPl@ntNet: fichas de especie, imágenes y modelos.

Endpoints públicos sin clave usados:
- `https://geo.plantnet.org/bff/species/{nombre completo}`: ficha de especie que
  alimenta las fichas y el buscador de GeoPl@ntNet (nombres comunes, sinónimos,
  imágenes con autor/licencia, observaciones, IUCN y enlaces a Identify, PlantUse,
  GBIF, POWO, EPPO e IPNI).
- `https://geo-api.plantnet.org/v2/...`: API de GeoPl@ntNet (modelos de distribución,
  ocurrencias cercanas y catálogo por área).

La web `identify.plantnet.org` puede mostrar una verificación anti-bots (Friendly Guard)
a clientes automatizados; por eso se consulta la ficha equivalente a través de GeoPl@ntNet
y se devuelve el enlace a Identify para abrirlo en el navegador. También se enlaza
PlantUse (`plantuse.plantnet.org`) y el explorador de GeoPl@ntNet (`/en`).
"""

from __future__ import annotations

from typing import Any
from urllib.parse import quote, urlencode

from ..http import SourceError, get_http
from ..normalize import dedupe_ci

IDENTIFY_BASE = "https://identify.plantnet.org"
GEO_BASE = "https://geo.plantnet.org"
BFF_BASE = f"{GEO_BASE}/bff"
GEO_API = "https://geo-api.plantnet.org/v2"

_ORGAN_ORDER = ("habit", "flower", "leaf", "fruit", "bark", "branch", "other")
_ORGAN_ES = {
    "habit": "porte",
    "flower": "flor",
    "leaf": "hoja",
    "fruit": "fruto",
    "bark": "corteza",
    "branch": "rama",
    "scan": "escaneo",
    "sheet": "pliego",
    "other": "otros",
}


def _spaced_hybrid(value: str) -> str:
    """Pl@ntNet exige un espacio tras «×» en los híbridos notoespecies."""
    text = " ".join((value or "").split())
    if text.startswith("×") and not text.startswith("× "):
        return f"× {text[1:].strip()}"
    return text


def candidate_names(
    name: str,
    *,
    author: str | None = None,
    aliases: list[str | None] | None = None,
) -> list[str]:
    """Variantes de nombre completo (nombre + autoría) que acepta Pl@ntNet.

    El endpoint BFF exige el nombre con su autoría tal como lo registra Pl@ntNet.
    Generamos variantes razonables: nombre + autoría, nombre con espacio tras «×»,
    sinónimos/etiquetas de otras fuentes y la consulta original.
    """
    raw: list[str] = []

    def add(value: str | None) -> None:
        text = " ".join(str(value or "").split())
        if text and text not in raw:
            raw.append(text)

    def add_with_variants(value: str | None) -> None:
        if not value:
            return
        spaced = _spaced_hybrid(value)
        add(spaced)
        if spaced != " ".join(str(value).split()):
            add(value)

    base = " ".join((name or "").split())
    if base:
        if author:
            add_with_variants(f"{base} {author}")
        add_with_variants(base)
    for alias in aliases or []:
        if alias:
            add_with_variants(alias)
    return raw


def fallback_identify_url(name: str, author: str | None = None, lang: str = "es") -> str | None:
    """Construye el enlace a Pl@ntNet Identify con el nombre aceptado como fallback."""
    base = " ".join((name or "").split())
    if not base:
        return None
    full = f"{base} {author or ''}".strip()
    return f"{IDENTIFY_BASE}/{lang}/k-world-flora/species/{quote(full, safe='')}/data"


def geo_explorer_url(lang: str = "en") -> str:
    """Explorador de GeoPl@ntNet (el idioma `/es` no existe; usar `/en`)."""
    return f"{GEO_BASE}/{lang}"


def _identify_url(links: list[str], name: str, author: str | None, lang: str) -> str | None:
    for link in links:
        if "identify.plantnet.org" in link and "/species/" in link:
            return link
    return fallback_identify_url(name, author, lang)


def summarize_species(data: dict[str, Any], *, lang: str = "es") -> dict[str, Any]:
    """Resume la respuesta de `/bff/species/{nombre}` en una ficha estable."""
    species = data.get("species") or {}
    name = (species.get("name") or "").strip()
    author = (species.get("author") or "").strip() or None
    links = [str(x) for x in (data.get("links") or []) if x]
    identify_url = _identify_url(links, name, author, lang)
    plantuse_url = next(
        (link for link in links if "plantuse.plantnet.org" in link),
        None,
    )

    images: list[dict[str, Any]] = []
    seen_images: set[str] = set()
    raw_images = data.get("images") or {}
    organs = [o for o in _ORGAN_ORDER if o in raw_images] + [
        o for o in raw_images if o not in _ORGAN_ORDER
    ]
    for organ in organs:
        items = raw_images.get(organ) or []
        if not isinstance(items, list):
            continue
        for img in items[:2]:
            if not isinstance(img, dict):
                continue
            url = img.get("m") or img.get("o") or img.get("s")
            if not url or url in seen_images:
                continue
            seen_images.add(url)
            images.append(
                {
                    "organo": organ,
                    "organo_es": _ORGAN_ES.get(organ, organ),
                    "url": url,
                    "url_original": img.get("o"),
                    "url_miniatura": img.get("s"),
                    "autor": img.get("author"),
                    "licencia": img.get("license"),
                    "licencia_url": img.get("licenseUrl"),
                    "observacion_id": img.get("observationId"),
                }
            )
            if len(images) >= 8:
                break
        if len(images) >= 8:
            break

    iucn_raw = data.get("iucn") or {}
    iucn_category = iucn_raw.get("category") if isinstance(iucn_raw, dict) else None
    iucn = None
    if isinstance(iucn_category, dict) and iucn_category.get("code"):
        iucn = {
            "categoria": iucn_category.get("code"),
            "url": iucn_raw.get("link"),
            "id": iucn_raw.get("id"),
        }

    gbif = data.get("gbif") or {}
    powo = data.get("powo") or {}
    ipni = data.get("ipni") or {}
    eppo = data.get("eppo") or {}
    taxref = data.get("taxref") or {}

    common = dedupe_ci([str(x) for x in (data.get("commonNames") or []) if x], 30)
    synonyms = dedupe_ci([str(x) for x in (data.get("synonyms") or []) if x], 15)
    projects = [str(x) for x in (data.get("projects") or []) if x]
    related = [
        link
        for link in links
        if "identify.plantnet.org" not in link
    ][:12]

    return {
        "encontrado": True,
        "nombre_cientifico": name or None,
        "autoria": author,
        "familia": (data.get("family") or {}).get("name"),
        "genero": (data.get("genus") or {}).get("name"),
        "nombres_comunes": common,
        "sinonimos": synonyms,
        "imagenes": images,
        "imagenes_total": data.get("imagesCount"),
        "imagenes_por_organo": data.get("imagesCountByOrgan") or {},
        "observaciones": data.get("observationsCount"),
        "estado_iucn": iucn,
        "proyectos": projects[:40],
        "proyectos_total": len(projects),
        "gbif_id": gbif.get("id") if isinstance(gbif, dict) else None,
        "powo_id": powo.get("id") if isinstance(powo, dict) else None,
        "ipni_id": ipni.get("id") if isinstance(ipni, dict) else None,
        "eppo_code": eppo.get("code") if isinstance(eppo, dict) else None,
        "taxref_id": taxref.get("id") if isinstance(taxref, dict) else None,
        "necesita_revision": bool(data.get("needRevision")),
        "url_identify": identify_url,
        "url_plantuse": plantuse_url,
        "url_geo": geo_explorer_url(),
        "enlaces_relacionados": related,
    }


async def lookup_species(
    name: str,
    *,
    author: str | None = None,
    aliases: list[str | None] | None = None,
    lang: str = "es",
) -> dict[str, Any] | None:
    """Busca la ficha de una especie en Pl@ntNet usando el nombre completo con autoría.

    Devuelve `None` si ninguna variante coincide (p. ej. híbridos o cultivares ausentes).
    """
    candidates = candidate_names(name, author=author, aliases=aliases)
    if not candidates:
        return None
    http = get_http()
    for candidate in candidates:
        url = f"{BFF_BASE}/species/{quote(candidate, safe='')}"
        try:
            data = await http.get_json(url, params={"lang": lang}, ttl=24 * 3600)
        except SourceError:
            continue
        if not isinstance(data, dict) or not data.get("species"):
            continue
        summary = summarize_species(data, lang=lang)
        if summary.get("nombre_cientifico"):
            summary["consulta_usada"] = candidate
            return summary
    return None


async def geo_species_models(species_full_name: str, area: str) -> list[dict[str, Any]]:
    """Modelos de distribución de GeoPl@ntNet disponibles para una especie en un área."""
    area = (area or "").strip().lower()
    if not area or not species_full_name:
        return []
    url = f"{GEO_API}/geoplantnet/{quote(area, safe='')}/species/model"
    try:
        data = await get_http().get_json(
            url,
            params={"species_name": species_full_name},
            ttl=12 * 3600,
        )
    except SourceError:
        return []
    models: list[dict[str, Any]] = []
    for item in data.get("models") or []:
        if not isinstance(item, dict) or not item.get("model_code"):
            continue
        models.append(
            {
                "model_code": item.get("model_code"),
                "label": item.get("label"),
                "model_id": item.get("model_id"),
                "por_defecto": bool(item.get("default_species")),
                "thresholding": item.get("thresholding"),
            }
        )
    return models


async def geo_nearest_occurrences(
    model_code: str,
    species_label: int | str,
    longitude: float,
    latitude: float,
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Ocurrencias de una especie en un modelo GeoPl@ntNet más cercanas a un punto."""
    limit = max(1, min(int(limit), 20))
    body = {
        "model_code": model_code,
        "coordinates": [float(longitude), float(latitude)],
        "species_label": species_label,
        "limit": limit,
    }
    data = await get_http().post_json(
        f"{GEO_API}/occurrences/nearest",
        body=body,
        ttl=6 * 3600,
    )
    out: list[dict[str, Any]] = []
    for occ in data.get("occurrences") or []:
        if not isinstance(occ, dict):
            continue
        species = occ.get("species") or {}
        distance = occ.get("distance_m")
        out.append(
            {
                "nombre_cientifico": species.get("name"),
                "autoria": species.get("author"),
                "fuente": occ.get("source"),
                "url": occ.get("url"),
                "anio": occ.get("year"),
                "mes": occ.get("month"),
                "dia": occ.get("day"),
                "longitud": occ.get("longitude"),
                "latitud": occ.get("latitude"),
                "distancia_m": round(float(distance), 1) if isinstance(distance, (int, float)) else None,
            }
        )
    return out


def geo_map_url(
    area: str,
    model: dict[str, Any],
    *,
    lat: float | None = None,
    lon: float | None = None,
    lang: str = "en",
) -> str:
    """Construye el enlace al visor de GeoPl@ntNet para la especie/modelo en un área."""
    params: dict[str, str] = {
        "service": "species",
        "layerId": str(model.get("label")),
    }
    if lat is not None and lon is not None:
        params.update({"lat": str(lat), "lng": str(lon), "zoom": "14"})
    query = urlencode(params)
    return f"{GEO_BASE}/{lang}/geoplantnet/{quote((area or '').strip().lower(), safe='')}?{query}"
