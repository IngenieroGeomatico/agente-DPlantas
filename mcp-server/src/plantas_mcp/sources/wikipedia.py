"""Wikipedia (API REST y MediaWiki): resúmenes enciclopédicos en español e inglés."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from ..http import SourceError, get_http
from ..normalize import truncate


async def _summary_by_title(title: str, lang: str) -> dict[str, Any] | None:
    try:
        data = await get_http().get_json(
            f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{quote(title.replace(' ', '_'), safe='')}",
            ttl=24 * 3600,
            headers={"Accept": "application/json"},
            retries=1,
        )
    except SourceError:
        return None
    if not data or data.get("type") not in {"standard", None}:
        return None
    extract = truncate(data.get("extract"), 1200)
    if not extract:
        return None
    return {
        "titulo": data.get("title"),
        "descripcion": data.get("description"),
        "extracto": extract,
        "url": (data.get("content_urls") or {}).get("desktop", {}).get("page")
        or f"https://{lang}.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}",
    }


async def _search_title(query: str, lang: str) -> str | None:
    try:
        data = await get_http().get_json(
            f"https://{lang}.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": 1,
                "format": "json",
            },
            ttl=24 * 3600,
            headers={"Accept": "application/json"},
            retries=1,
        )
    except SourceError:
        return None
    hits = ((data.get("query") or {}).get("search") or []) if isinstance(data, dict) else []
    return hits[0].get("title") if hits else None


async def summary(scientific_name: str, lang: str = "es", fallback_query: str | None = None) -> dict[str, Any] | None:
    result = await _summary_by_title(scientific_name, lang)
    if result:
        return result
    title = await _search_title(fallback_query or f'"{scientific_name}"', lang)
    if title and title.lower() != scientific_name.lower():
        return await _summary_by_title(title, lang)
    return None


async def summaries(scientific_name: str, *, common_name_es: str | None = None) -> dict[str, Any]:
    import asyncio

    es_query = f'"{scientific_name}" planta'
    if common_name_es:
        es_query = f'"{scientific_name}" {common_name_es}'
    es, en = await asyncio.gather(
        summary(scientific_name, "es", fallback_query=es_query),
        summary(scientific_name, "en"),
        return_exceptions=True,
    )
    out: dict[str, Any] = {}
    if isinstance(es, dict):
        out["es"] = es
    if isinstance(en, dict):
        out["en"] = en
    return out
