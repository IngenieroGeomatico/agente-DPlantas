"""Catalogue of Life (COL) API: taxonomía aceptada, rango nativo y enlace a POWO.

API abierta: https://api.checklistbank.org
El dataset 3LR es el proyecto vivo de Catalogue of Life, que integra WCVP/POWO
para plantas vasculares.
"""

from __future__ import annotations

from typing import Any

from ..http import get_http
from ..normalize import normalize_sci

COL_BASE = "https://api.checklistbank.org/dataset/3LR"


def _summarize(item: dict[str, Any]) -> dict[str, Any] | None:
    classification = item.get("classification") or []
    by_rank = {str(c.get("rank", "")).lower(): c.get("name") for c in classification}
    if by_rank.get("kingdom") != "Plantae":
        return None
    usage = item.get("usage") or {}
    name = usage.get("name") or {}
    accepted = usage.get("accepted") or {}
    return {
        "col_id": item.get("id") or usage.get("id") or name.get("id"),
        "nombre_cientifico": name.get("scientificName"),
        "autoria": name.get("authorship"),
        "rango": str(name.get("rank") or "").lower() or None,
        "estado": usage.get("status"),
        "rango_nativo": usage.get("remarks"),
        "powo_url": usage.get("link") or name.get("link"),
        "aceptado_label": accepted.get("label") if isinstance(accepted, dict) else None,
        "clasificacion": {
            "reino": by_rank.get("kingdom"),
            "filo": by_rank.get("phylum"),
            "clase": by_rank.get("class"),
            "orden": by_rank.get("order"),
            "familia": by_rank.get("family"),
            "genero": by_rank.get("genus"),
            "especie": by_rank.get("species"),
        },
        "etiqueta": item.get("label") or usage.get("label"),
    }


async def search_name(query: str, *, limit: int = 5, status: str | None = "accepted") -> list[dict[str, Any]]:
    """Busca nombres en Catalogue of Life y devuelve solo registros del reino Plantae."""
    params: dict[str, Any] = {"q": query, "limit": max(1, min(limit, 25))}
    if status:
        params["status"] = status
    data = await get_http().get_json(
        f"{COL_BASE}/nameusage/search",
        params=params,
        ttl=6 * 3600,
    )
    results: list[dict[str, Any]] = []
    for item in data.get("result") or []:
        summary = _summarize(item)
        if summary and summary.get("nombre_cientifico"):
            results.append(summary)
    return results


async def find_exact(query: str, *, status: str | None = "accepted") -> dict[str, Any] | None:
    """Busca una coincidencia exacta de nombre normalizado entre resultados de COL."""
    wanted = normalize_sci(query)
    results = await search_name(query, limit=10, status=status)
    for rec in results:
        if normalize_sci(rec.get("nombre_cientifico") or "") == wanted:
            return rec
    return results[0] if results else None
