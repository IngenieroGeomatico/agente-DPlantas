"""iNaturalist API: resolución de nombres comunes en español y datos de observación."""

from __future__ import annotations

from typing import Any

from ..http import SourceError, get_http
from ..normalize import PLANTAE_ICONIC_ID, truncate

INAT = "https://api.inaturalist.org/v1"


def _is_plant(taxon: dict[str, Any]) -> bool:
    if taxon.get("iconic_taxon_id") == PLANTAE_ICONIC_ID:
        return True
    return PLANTAE_ICONIC_ID in (taxon.get("ancestor_ids") or [])


async def search_taxa(q: str, *, locale: str = "es", per_page: int = 10) -> list[dict[str, Any]]:
    """Busca taxones vegetales. No lanza error si la consulta es vacía."""
    q = q.strip()
    if not q:
        return []
    data = await get_http().get_json(
        f"{INAT}/taxa",
        params={"q": q, "per_page": max(1, min(per_page, 30)), "locale": locale},
        ttl=12 * 3600,
    )
    results: list[dict[str, Any]] = []
    for taxon in data.get("results") or []:
        if not _is_plant(taxon):
            continue
        results.append(
            {
                "inat_id": taxon.get("id"),
                "nombre_cientifico": taxon.get("name"),
                "rango": taxon.get("rank"),
                "nombre_comun": taxon.get("preferred_common_name"),
                "termino_coincidente": taxon.get("matched_term"),
                "observaciones": taxon.get("observations_count") or 0,
                "url": f"https://www.inaturalist.org/taxa/{taxon.get('id')}",
            }
        )
    return results


async def get_taxon(inat_id: int, *, locale: str = "es") -> dict[str, Any] | None:
    try:
        data = await get_http().get_json(
            f"{INAT}/taxa/{inat_id}",
            params={"locale": locale},
            ttl=12 * 3600,
        )
    except SourceError:
        return None
    results = data.get("results") or []
    if not results:
        return None
    taxon = results[0]
    if not _is_plant(taxon):
        return None
    status = taxon.get("conservation_status") or {}
    return {
        "inat_id": taxon.get("id"),
        "nombre_cientifico": taxon.get("name"),
        "rango": taxon.get("rank"),
        "nombre_comun": taxon.get("preferred_common_name"),
        "observaciones": taxon.get("observations_count"),
        "estado_conservacion": status.get("status_name") if isinstance(status, dict) else None,
        "url_wikipedia": taxon.get("wikipedia_url"),
        "resumen_wikipedia": truncate(taxon.get("wikipedia_summary"), 500),
        "url": f"https://www.inaturalist.org/taxa/{taxon.get('id')}",
    }
