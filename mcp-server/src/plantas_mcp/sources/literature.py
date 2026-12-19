"""Búsqueda de literatura científica en OpenAlex y Europe PMC (ambas APIs abiertas)."""

from __future__ import annotations

import asyncio
import os
from datetime import datetime
from typing import Any

from ..http import get_http
from ..normalize import (
    clean_html_text,
    dedupe_ci,
    normalize_text,
    reconstruct_abstract,
    truncate,
)


def _clean_doi(doi: str | None) -> str | None:
    if not doi:
        return None
    doi = doi.strip()
    doi = doi.replace("https://doi.org/", "").replace("http://doi.org/", "")
    return doi or None


async def search_openalex(
    query: str,
    *,
    limit: int = 6,
    since: int | None = None,
    open_access_only: bool = False,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    if since:
        filters.append(f"from_publication_date:{int(since)}-01-01")
    if open_access_only:
        filters.append("is_oa:true")
    params: dict[str, Any] = {
        "search": query,
        "per-page": max(1, min(limit, 20)),
        "select": (
            "id,doi,title,publication_year,primary_location,authorships,"
            "cited_by_count,open_access,abstract_inverted_index,type"
        ),
    }
    if filters:
        params["filter"] = ",".join(filters)
    mailto = os.getenv("OPENALEX_MAILTO")
    if mailto:
        params["mailto"] = mailto
    api_key = os.getenv("OPENALEX_API_KEY")
    if api_key:
        params["api_key"] = api_key
    data = await get_http().get_json(
        "https://api.openalex.org/works",
        params=params,
        ttl=6 * 3600,
    )
    out: list[dict[str, Any]] = []
    for work in data.get("results") or []:
        title = clean_html_text(work.get("title"))
        if not title:
            continue
        authors: list[str] = []
        for authorship in work.get("authorships") or []:
            display = ((authorship or {}).get("author") or {}).get("display_name")
            if display:
                authors.append(display)
        location = work.get("primary_location") or {}
        source = location.get("source") or {}
        oa = work.get("open_access") or {}
        doi = _clean_doi(work.get("doi"))
        abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
        out.append(
            {
                "titulo": clean_html_text(title),
                "anio": work.get("publication_year"),
                "autores": authors[:3] + (["et al."] if len(authors) > 3 else []),
                "revista": source.get("display_name"),
                "tipo": work.get("type"),
                "doi": doi,
                "url": (f"https://doi.org/{doi}" if doi else work.get("id")),
                "url_texto_completo": oa.get("oa_url"),
                "acceso_abierto": bool(oa.get("is_oa")),
                "citas": work.get("cited_by_count"),
                "resumen": truncate(abstract, 900),
                "fuente": "OpenAlex",
            }
        )
    return out


async def search_europepmc(
    query: str,
    *,
    limit: int = 6,
    since: int | None = None,
    open_access_only: bool = False,
) -> list[dict[str, Any]]:
    epmc_query = query
    if since:
        year = datetime.now().year
        epmc_query = f"({epmc_query}) AND (FIRST_PDATE:[{int(since)}-01-01 TO {year}-12-31])"
    if open_access_only:
        epmc_query = f"({epmc_query}) AND (OPEN_ACCESS:y)"
    params: dict[str, Any] = {
        "query": epmc_query,
        "format": "json",
        "pageSize": max(1, min(limit, 20)),
        "resultType": "core",
    }
    data = await get_http().get_json(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        params=params,
        ttl=6 * 3600,
    )
    out: list[dict[str, Any]] = []
    for item in (data.get("resultList") or {}).get("result") or []:
        title = clean_html_text(item.get("title"))
        if not title:
            continue
        doi = _clean_doi(item.get("doi"))
        pmcid = item.get("pmcid")
        pmid = item.get("pmid")
        if pmcid:
            url = f"https://europepmc.org/article/PMC/{pmcid}"
        elif doi:
            url = f"https://doi.org/{doi}"
        elif pmid:
            url = f"https://europepmc.org/article/MED/{pmid}"
        else:
            url = f"https://europepmc.org/article/{item.get('source', 'MED')}/{item.get('id')}"
        journal = item.get("journalTitle")
        if not journal:
            journal = ((item.get("journalInfo") or {}).get("journal") or {}).get("title")
        full_urls = (item.get("fullTextUrlList") or {}).get("fullTextUrl") or []
        oa_url = None
        for ft in full_urls:
            url_ft = ft.get("url") if isinstance(ft, dict) else None
            if url_ft and str(ft.get("availabilityCode") or "").upper() in {"OA", "F"}:
                oa_url = url_ft
                break
        if not oa_url and full_urls and isinstance(full_urls[0], dict):
            oa_url = full_urls[0].get("url")
        author_string = item.get("authorString") or ""
        authors = [a.strip() for a in author_string.split(",") if a.strip()][:3]
        if len([a for a in author_string.split(",") if a.strip()]) > 3:
            authors.append("et al.")
        out.append(
            {
                "titulo": title,
                "anio": int(item["pubYear"]) if str(item.get("pubYear") or "").isdigit() else item.get("pubYear"),
                "autores": authors,
                "revista": journal,
                "tipo": item.get("pubType"),
                "doi": doi,
                "url": url,
                "url_texto_completo": oa_url,
                "acceso_abierto": str(item.get("isOpenAccess") or "").upper() == "Y",
                "citas": item.get("citedByCount"),
                "resumen": truncate(clean_html_text(item.get("abstractText")), 900),
                "fuente": "Europe PMC",
            }
        )
    return out


def _dedupe_key(item: dict[str, Any]) -> str:
    if item.get("doi"):
        return "doi:" + str(item["doi"]).lower()
    return "titulo:" + normalize_text(item.get("titulo") or "")[:120]


async def search_literature(
    query: str,
    *,
    limit: int = 6,
    since: int | None = None,
    open_access_only: bool = False,
) -> dict[str, Any]:
    query = query.strip()
    if not query:
        return {"consulta": query, "resultados": [], "avisos": ["La consulta está vacía."]}
    limit = max(1, min(int(limit), 15))
    openalex_task = search_openalex(
        query, limit=limit, since=since, open_access_only=open_access_only
    )
    epmc_task = search_europepmc(
        query, limit=limit, since=since, open_access_only=open_access_only
    )
    oa_res, epmc_res = await asyncio.gather(openalex_task, epmc_task, return_exceptions=True)
    warnings: list[str] = []
    oa_items: list[dict[str, Any]] = []
    epmc_items: list[dict[str, Any]] = []
    if isinstance(oa_res, Exception):
        warnings.append(f"OpenAlex no respondió correctamente: {oa_res}")
    else:
        oa_items = oa_res
    if isinstance(epmc_res, Exception):
        warnings.append(f"Europe PMC no respondió correctamente: {epmc_res}")
    else:
        epmc_items = epmc_res

    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    # Intercalamos ambas fuentes para no sesgar hacia una sola base bibliográfica.
    for i in range(max(len(oa_items), len(epmc_items))):
        for source_items in (oa_items, epmc_items):
            if i < len(source_items):
                item = source_items[i]
                key = _dedupe_key(item)
                if key in seen:
                    continue
                seen.add(key)
                merged.append(item)
                if len(merged) >= limit:
                    break
        if len(merged) >= limit:
            break
    result: dict[str, Any] = {
        "consulta": query,
        "total_devuelto": len(merged),
        "resultados": merged,
        "nota": (
            "Los resúmenes proceden de las APIs (pueden estar ausentes). "
            "Verifica el artículo completo antes de citar cifras concretas."
        ),
    }
    if warnings:
        result["avisos"] = warnings
    if not merged and not warnings:
        result["aviso"] = (
            "Sin resultados. Prueba con una consulta más amplia en inglés, "
            "incluyendo el nombre científico o términos botánicos (p. ej. 'rooting cuttings substrate')."
        )
    return result
