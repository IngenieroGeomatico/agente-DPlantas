"""Resolución taxonómica de nombres comunes/científicos y ficha botánica consolidada."""

from __future__ import annotations

import asyncio
from typing import Any

from .normalize import (
    dedupe_ci,
    extract_cultivar_from_quotes,
    normalize_sci,
    normalize_text,
    rank_es,
    same_genus,
    same_species,
    tokens,
    truncate,
)
from .sources import col, gbif, inaturalist, plantnet, wikipedia

_FAMILY_OR_ABOVE = {
    "family",
    "subfamily",
    "tribe",
    "subtribe",
    "order",
    "suborder",
    "superorder",
    "infraorder",
    "class",
    "subclass",
    "infraclass",
    "phylum",
    "subphylum",
    "kingdom",
    "subkingdom",
    "superfamily",
    "genus_placeholder",
}
# Rangos que sí son útiles para identificar una planta concreta en cuidados.
_USEFUL_RANKS = {"species", "subspecies", "variety", "form", "genus", "complex", "hybrid"}


def _pick_inat(results: list[dict[str, Any]], query: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Elige el taxón vegetal más plausible de iNaturalist para la consulta."""
    plants = [r for r in results if r.get("nombre_cientifico")]
    if not plants:
        return None, []
    qn = normalize_text(query)
    lower = [r for r in plants if (r.get("rango") or "").lower() not in _FAMILY_OR_ABOVE]
    pool = lower or plants
    if (pool[0].get("rango") or "").lower() not in _USEFUL_RANKS:
        return None, []
    top = pool[0]
    # Si el primer resultado es un género y otro resultado es una especie cuyo
    # término coincidente es exactamente la consulta, preferimos la especie
    # (p. ej. "cuna de moisés" -> Spathiphyllum wallisii).
    if (top.get("rango") or "").lower() == "genus" and qn != normalize_text(top.get("nombre_cientifico") or ""):
        for r in pool[1:]:
            if (r.get("rango") or "").lower() == "species" and normalize_text(
                r.get("termino_coincidente") or ""
            ) == qn:
                top = r
                break
    return top, pool


def _with_hybrid_marker(canonical: str | None, scientific: str | None) -> str | None:
    """Conserva el marcador de híbrido «×» que GBIF quita del nombre canónico."""
    if canonical and not canonical.lstrip().startswith("×") and (scientific or "").lstrip().startswith("×"):
        return f"× {canonical.lstrip()}"
    return canonical


def _gbif_accepted_name(match: dict[str, Any] | None) -> str | None:
    if not match:
        return None
    accepted = match.get("aceptado")
    if isinstance(accepted, dict):
        canonical = accepted.get("nombre_canonico") or accepted.get("nombre_cientifico")
        return _with_hybrid_marker(canonical, accepted.get("nombre_cientifico"))
    canonical = match.get("nombre_canonico") or match.get("nombre_cientifico")
    return _with_hybrid_marker(canonical, match.get("nombre_cientifico"))


async def _attempt(query: str) -> dict[str, Any]:
    """Un intento de resolución para una consulta concreta."""
    gbif_res, inat_res, col_res = await asyncio.gather(
        gbif.match_name(query),
        inaturalist.search_taxa(query, locale="es", per_page=10),
        col.search_name(query, limit=6),
        return_exceptions=True,
    )
    gbif_m = gbif_res if isinstance(gbif_res, dict) else None
    inat_list = inat_res if isinstance(inat_res, list) else []
    col_list = col_res if isinstance(col_res, list) else []
    errors = []
    for label, res in (("GBIF", gbif_res), ("iNaturalist", inat_res), ("Catalogue of Life", col_res)):
        if isinstance(res, Exception):
            errors.append(f"{label}: {res}")

    qsci_tokens = normalize_sci(query).split()
    gbif_canon_tokens = normalize_sci(_gbif_accepted_name(gbif_m) or "").split() if gbif_m else []
    gbif_orig_tokens = normalize_sci((gbif_m or {}).get("nombre_canonico") or "").split()
    confidence = (gbif_m or {}).get("confianza") or 0
    match_type = (gbif_m or {}).get("tipo_coincidencia") or ""

    def _is_prefix(canon: list[str], query_tokens: list[str]) -> bool:
        # Acepta autorías añadidas por el usuario ("Monstera deliciosa Liebm.").
        return bool(canon) and len(query_tokens) >= len(canon) and query_tokens[: len(canon)] == canon

    gbif_exact_sci = (
        bool(gbif_m)
        and confidence >= 90
        and match_type == "EXACT"
        and (_is_prefix(gbif_orig_tokens, qsci_tokens) or _is_prefix(gbif_canon_tokens, qsci_tokens))
    )
    inat_top, inat_pool = _pick_inat(inat_list, query)

    if gbif_exact_sci:
        return {
            "method": "gbif",
            "gbif": gbif_m,
            "inat_top": inat_top,
            "inat_pool": inat_pool,
            "col_list": col_list,
            "errors": errors,
        }
    if inat_top is not None:
        # Si iNaturalist devuelve un taxón pero GBIF no tiene coincidencia exacta,
        # confiamos en la búsqueda por nombre común de iNaturalist.
        return {
            "method": "inat",
            "gbif": gbif_m if (gbif_m and confidence >= 90 and match_type == "EXACT") else None,
            "inat_top": inat_top,
            "inat_pool": inat_pool,
            "col_list": col_list,
            "errors": errors,
        }
    if gbif_m and confidence >= 85:
        return {
            "method": "gbif_fuzzy",
            "gbif": gbif_m,
            "inat_top": None,
            "inat_pool": [],
            "col_list": col_list,
            "errors": errors,
        }
    return {"method": "none", "gbif": None, "inat_top": None, "inat_pool": [], "col_list": col_list, "errors": errors}


async def _resolve_core(nombre: str) -> dict[str, Any]:
    original = (nombre or "").strip()
    if not original:
        return {"consulta": original, "resuelto": False, "avisos": ["La consulta está vacía."]}

    cultivar = None
    query, quoted_cultivar = extract_cultivar_from_quotes(original)
    if quoted_cultivar:
        cultivar = quoted_cultivar
    if not query:
        query = original

    dropped: list[str] = []
    attempt = await _attempt(query)
    used_query = query
    if attempt["method"] == "gbif_fuzzy" and attempt.get("gbif"):
        canon_tokens = set(tokens(_gbif_accepted_name(attempt["gbif"]) or ""))
        extra_tokens = [t for t in tokens(query) if t not in canon_tokens]
        if extra_tokens:
            dropped = extra_tokens
    if attempt["method"] == "none":
        q_tokens = tokens(query)
        # Probamos a quitar hasta 2 descriptores finales (p. ej. "singonio confetti").
        for _ in range(min(2, max(0, len(q_tokens) - 1))):
            dropped.insert(0, q_tokens.pop())
            if not q_tokens:
                break
            candidate_query = " ".join(q_tokens)
            attempt2 = await _attempt(candidate_query)
            if attempt2["method"] != "none":
                attempt = attempt2
                used_query = candidate_query
                break
            # Conservamos la lista de errores más reciente si todas fallaron.
            attempt["errors"] = attempt2["errors"]

    if attempt["method"] == "none":
        return {
            "consulta": original,
            "resuelto": False,
            "avisos": [
                "No se encontró una coincidencia taxonómica fiable. Prueba con el nombre científico "
                "o con una foto/descripción de la planta; evita asumir una especie concreta.",
                *(attempt.get("errors") or []),
            ],
            "candidatos": [],
        }

    # 1) Determinar nombre candidato y método.
    inat_top = attempt.get("inat_top")
    gbif_m = attempt.get("gbif")
    if attempt["method"] in {"gbif", "gbif_fuzzy"} and gbif_m:
        candidate_name = _gbif_accepted_name(gbif_m) or ""
        matched_synonym = None
        if str(gbif_m.get("estado") or "").upper() == "SYNONYM":
            matched_synonym = gbif_m.get("nombre_cientifico")
        source = "GBIF"
    else:
        candidate_name = (inat_top or {}).get("nombre_cientifico") or ""
        matched_synonym = None
        source = "iNaturalist"

    if not candidate_name:
        return {
            "consulta": original,
            "resuelto": False,
            "avisos": ["La fuente no devolvió un nombre científico utilizable."],
            "candidatos": [],
        }

    # 2) Validar con GBIF el nombre candidato (lleva sinónimos al nombre aceptado).
    gbif_final = await _safe(gbif.match_name(candidate_name))
    gbif_final = gbif_final if isinstance(gbif_final, dict) else None
    accepted_name = _gbif_accepted_name(gbif_final) or candidate_name
    if str((gbif_final or {}).get("estado") or "").upper() == "SYNONYM":
        matched_synonym = matched_synonym or (gbif_final or {}).get("nombre_cientifico")

    # 3) Catalogue of Life: nombre aceptado actual, rango nativo y enlace a POWO.
    col_records: list[dict[str, Any]] = []
    for name in dict.fromkeys([accepted_name, candidate_name]):
        try:
            recs = await col.search_name(name, limit=8)
        except Exception:
            recs = []
        if recs:
            col_records = recs
            wanted = normalize_sci(name)
            exact = next((r for r in recs if normalize_sci(r.get("nombre_cientifico") or "") == wanted), None)
            if exact:
                col_records = [exact] + [r for r in recs if r is not exact]
                break
    col_rec = None
    accepted_has_species = len(normalize_sci(accepted_name).split()) >= 2
    for r in col_records:
        if normalize_sci(r.get("nombre_cientifico") or "") == normalize_sci(accepted_name):
            col_rec = r
            break
    if col_rec is None and col_records:
        first = col_records[0]
        first_name = first.get("nombre_cientifico") or ""
        if same_species(first_name, accepted_name) or (
            not accepted_has_species and same_genus(first_name, accepted_name)
        ):
            col_rec = first
    if col_rec and col_rec.get("nombre_cientifico"):
        col_name = col_rec["nombre_cientifico"]
        # Solo adoptamos el nombre de COL si es la misma especie (o un rango
        # inferior); nunca degradamos una especie resuelta a un género de COL.
        if normalize_sci(col_name) == normalize_sci(accepted_name) or same_species(col_name, accepted_name):
            accepted_name = col_name

    # 4) Datos de iNaturalist para nombres comunes y observaciones.
    accepted_is_species = len(normalize_sci(accepted_name).split()) >= 2
    synonym_species = " ".join((matched_synonym or "").split()[:2]) if matched_synonym else None

    def _inat_matches(name: str) -> bool:
        if accepted_is_species:
            return same_species(name, accepted_name) or bool(
                synonym_species and same_species(name, synonym_species)
            )
        return same_genus(name, accepted_name)

    inat_id = None
    if inat_top and inat_top.get("inat_id") and _inat_matches(inat_top.get("nombre_cientifico") or ""):
        inat_id = inat_top["inat_id"]
    if inat_id is None:
        res = await _safe(inaturalist.search_taxa(accepted_name, locale="es", per_page=5))
        if isinstance(res, list):
            for cand in res:
                if _inat_matches(cand.get("nombre_cientifico") or ""):
                    inat_id = cand.get("inat_id")
                    inat_top = inat_top or cand
                    break

    gbif_key = (gbif_final or {}).get("gbif_key")
    vern_task = gbif.vernacular_names(int(gbif_key)) if gbif_key else _empty_vern()
    inat_en_task = inaturalist.get_taxon(int(inat_id), locale="en") if inat_id else _none()
    vern, inat_en = await asyncio.gather(vern_task, inat_en_task, return_exceptions=True)
    vern = vern if isinstance(vern, dict) else {"es": [], "en": [], "otros": []}
    inat_en = inat_en if isinstance(inat_en, dict) else {}

    es_names = list(vern.get("es") or [])
    en_names = list(vern.get("en") or [])
    if inat_top and inat_top.get("termino_coincidente"):
        es_names.insert(0, inat_top["termino_coincidente"])
    if inat_top and inat_top.get("nombre_comun"):
        es_names.insert(0, inat_top["nombre_comun"])
    if inat_en.get("nombre_comun"):
        en_names.insert(0, inat_en["nombre_comun"])
    common = {
        "es": dedupe_ci(es_names, 12),
        "en": dedupe_ci(en_names, 12),
    }

    chosen_rank = None
    if gbif_final:
        chosen_rank = gbif_final.get("rango")
    if (chosen_rank or "").lower() == "genus" or (not chosen_rank and inat_top and (inat_top.get("rango") or "").lower() == "genus"):
        # No forzamos especie si la consulta coincide con el nombre del género.
        pass

    # 5) Avisos y candidatos alternativos.
    warnings: list[str] = []
    cultivar_note = cultivar
    if dropped:
        extra = " ".join(dropped)
        cultivar_note = f"{cultivar_note} {extra}".strip() if cultivar_note else extra
    if cultivar_note:
        warnings.append(
            f"El término «{cultivar_note}» no forma parte del nombre taxonómico resuelto; "
            "probablemente es un cultivar, variedad hortícola o descriptor comercial. "
            f"Usa los cuidados de {accepted_name} y contrasta los rasgos propios del cultivar "
            "(p. ej. menor velocidad de crecimiento o mayor necesidad de luz si es variegado)."
        )
    if matched_synonym:
        warnings.append(
            f"«{matched_synonym}» se considera sinónimo; el nombre aceptado actual es «{accepted_name}»."
        )

    accepted_rank = (col_rec or {}).get("rango") or (gbif_final or {}).get("rango") or (inat_top or {}).get("rango")
    # El rango del registro de COL manda cuando existe.
    inat_pool = attempt.get("inat_pool") or []
    inat_candidates: list[dict[str, Any]] = []
    for cand in inat_pool:
        if normalize_sci(cand.get("nombre_cientifico") or "") == normalize_sci(accepted_name):
            continue
        if not (
            same_species(cand.get("nombre_cientifico") or "", accepted_name)
            or same_genus(cand.get("nombre_cientifico") or "", accepted_name)
        ):
            # Fuera del género resuelto: no es un candidato alternativo útil.
            continue
        inat_candidates.append(
            {
                "nombre_cientifico": cand.get("nombre_cientifico"),
                "rango": cand.get("rango"),
                "nombre_comun": cand.get("nombre_comun"),
                "observaciones": cand.get("observaciones"),
                "url": cand.get("url"),
            }
        )

    if str(accepted_rank or "").lower() == "genus":
        same_genus_species = [
            c for c in inat_candidates if (c.get("rango") or "").lower() in {"species", "variety", "subspecies"}
        ]
        if not same_genus_species:
            # Buscamos especies del género para orientar la desambiguación.
            extra = await _safe(inaturalist.search_taxa(accepted_name, locale="es", per_page=8))
            if isinstance(extra, list):
                for cand in extra:
                    if (cand.get("rango") or "").lower() == "species" and same_genus(
                        cand.get("nombre_cientifico") or "", accepted_name
                    ):
                        inat_candidates.append(
                            {
                                "nombre_cientifico": cand.get("nombre_cientifico"),
                                "rango": cand.get("rango"),
                                "nombre_comun": cand.get("nombre_comun"),
                                "observaciones": cand.get("observaciones"),
                                "url": cand.get("url"),
                            }
                        )
                same_genus_species = [
                    c for c in inat_candidates if (c.get("rango") or "").lower() in {"species", "variety", "subspecies"}
                ]
        species_suggestions = [c["nombre_cientifico"] for c in same_genus_species[:3]]
        if species_suggestions:
            warnings.append(
                f"La coincidencia es a nivel de género ({accepted_name}). "
                f"Especies frecuentes en iNaturalist: {', '.join(species_suggestions)}. "
                "Confirma la especie (foto/hojas) antes de dar pautas específicas."
            )
        else:
            warnings.append(
                f"La coincidencia es a nivel de género ({accepted_name}); confirma la especie para "
                "pautas específicas de cuidados."
            )
    candidates = inat_candidates[:4]
    if len([c for c in candidates if (c.get("rango") or "").lower() == "species"]) >= 2:
        # Aviso suave solo si iNaturalist devolvía varias especies próximas en observaciones.
        obs = [int(c.get("observaciones") or 0) for c in candidates if (c.get("rango") or "").lower() == "species"]
        if len(obs) >= 2 and obs[0] > 0 and obs[1] / max(obs[0], 1) >= 0.4:
            warnings.append(
                "Hay varias especies con nombres o rasgos parecidos; si el usuario no dio el nombre "
                "científico, pide una foto o descripción para desambiguar."
            )
    if attempt.get("errors"):
        warnings.extend(f"No se pudo consultar {e}" for e in attempt["errors"])

    powo_url = (col_rec or {}).get("powo_url")
    gbif_url = (gbif_final or {}).get("url") or (f"https://www.gbif.org/species/{gbif_key}" if gbif_key else None)
    links = {
        "powo": powo_url,
        "gbif": gbif_url,
        "inaturalist": f"https://www.inaturalist.org/taxa/{inat_id}" if inat_id else None,
    }
    links = {k: v for k, v in links.items() if v}

    return {
        "consulta": original,
        "resuelto": True,
        "nombre_cientifico": accepted_name,
        "nombre_aceptado": (col_rec or {}).get("nombre_cientifico") or accepted_name,
        "autoria": (col_rec or {}).get("autoria") or (gbif_final or {}).get("autoria"),
        "rango": rank_es(accepted_rank),
        "rango_codigo": str(accepted_rank or "").lower() or None,
        "estado_nomenclatural": "aceptado" if gbif_final or col_rec else None,
        "familia": (col_rec or {}).get("clasificacion", {}).get("familia") or (gbif_final or {}).get("familia"),
        "genero": (col_rec or {}).get("clasificacion", {}).get("genero") or (gbif_final or {}).get("genero"),
        "orden": (col_rec or {}).get("clasificacion", {}).get("orden"),
        "clase": (col_rec or {}).get("clasificacion", {}).get("clase"),
        "rango_nativo": (col_rec or {}).get("rango_nativo"),
        "nombres_comunes": common,
        "sinonimo_coincidente": matched_synonym,
        "cultivar_o_descriptor_no_resuelto": cultivar_note,
        "metodo_resolucion": source,
        "consulta_taxonomica_usada": used_query,
        "ids": {
            "gbif_key": gbif_key,
            "col_id": (col_rec or {}).get("col_id"),
            "inat_id": inat_id,
        },
        "enlaces": links,
        "candidatos_alternativos": candidates,
        "avisos": warnings,
        "_gbif": gbif_final,
        "_col": col_rec,
        "_inat_es": inat_top,
        "_inat_en": inat_en,
    }


async def _empty_vern() -> dict[str, list[str]]:
    return {"es": [], "en": [], "otros": []}


async def _none() -> None:
    return None


async def _safe(coro: Any) -> Any:
    try:
        return await coro
    except Exception as exc:
        return exc


async def resolver_planta(nombre: str) -> dict[str, Any]:
    """Resuelve un nombre común o científico a taxonomía aceptada con fuentes abiertas."""
    result = await _resolve_core(nombre)
    if result.get("resuelto"):
        accepted_name = result.get("nombre_cientifico") or nombre
        autoria = result.get("autoria")
        gbif_final = result.get("_gbif") or {}
        col_rec = result.get("_col") or {}
        pn: Any = None
        try:
            pn = await _safe(
                plantnet.lookup_species(
                    accepted_name,
                    author=autoria,
                    aliases=[
                        gbif_final.get("nombre_cientifico"),
                        col_rec.get("etiqueta"),
                        result.get("consulta") or nombre,
                    ],
                    lang="es",
                )
            )
        except Exception:  # noqa: BLE001
            pn = None
        if not (isinstance(pn, dict) and pn.get("encontrado") is not False and pn.get("nombre_cientifico")):
            pn = None

        links = dict(result.get("enlaces") or {})
        identify_url = plantnet.fallback_identify_url(accepted_name, autoria)
        geo_url = plantnet.geo_explorer_url()
        if pn:
            identify_url = pn.get("url_identify") or identify_url
            geo_url = pn.get("url_geo") or geo_url
            if pn.get("url_plantuse"):
                links["plantuse"] = pn["url_plantuse"]
            result["plantnet_encontrado"] = True
        else:
            result["plantnet_encontrado"] = False
            warnings = list(result.get("avisos") or [])
            warnings.append(
                "No se pudo verificar la ficha de Pl@ntNet para el nombre aceptado; "
                "el enlace a Pl@ntNet Identify se construyó con el nombre aceptado "
                "y puede requerir autoría o variantes del nombre."
            )
            result["avisos"] = warnings
        if identify_url:
            links["plantnet_identify"] = identify_url
        links["plantnet_geo"] = geo_url
        result["enlaces"] = links
    # Retiramos claves internas antes de devolver.
    return {k: v for k, v in result.items() if not k.startswith("_")}


async def ficha_planta(nombre: str) -> dict[str, Any]:
    """Ficha botánica consolidada: taxonomía, sinónimos, distribución nativa, descripciones y Wikipedia."""
    core = await _resolve_core(nombre)
    if not core.get("resuelto"):
        return core
    gbif_final = core.get("_gbif")
    col_rec = core.get("_col")
    inat_es = core.get("_inat_es")
    inat_en = core.get("_inat_en")
    accepted_name = core["nombre_cientifico"]
    ids = core.get("ids") or {}
    gbif_key = ids.get("gbif_key")
    inat_id = ids.get("inat_id")
    common_es = (core.get("nombres_comunes") or {}).get("es") or []

    profile_task = gbif.full_profile(int(gbif_key)) if gbif_key else _none()
    wiki_task = wikipedia.summaries(accepted_name, common_name_es=common_es[0] if common_es else None)
    inat_task = inaturalist.get_taxon(int(inat_id), locale="es") if inat_id else _none()
    plantnet_aliases = [
        (gbif_final or {}).get("nombre_cientifico"),
        (col_rec or {}).get("etiqueta"),
        core.get("consulta"),
    ]
    plantnet_task = plantnet.lookup_species(
        accepted_name,
        author=core.get("autoria"),
        aliases=plantnet_aliases,
        lang="es",
    )
    profile, wiki, inat_detail, plantnet_detail = await asyncio.gather(
        profile_task, wiki_task, inat_task, plantnet_task, return_exceptions=True
    )

    warnings: list[str] = list(core.get("avisos") or [])
    if isinstance(profile, Exception):
        warnings.append(f"No se pudo completar el perfil de GBIF: {profile}")
        profile = {}
    if isinstance(wiki, Exception):
        warnings.append(f"No se pudo consultar Wikipedia: {wiki}")
        wiki = {}
    if isinstance(inat_detail, Exception):
        inat_detail = None
    if isinstance(plantnet_detail, Exception):
        warnings.append(f"No se pudo consultar Pl@ntNet: {plantnet_detail}")
        plantnet_detail = None

    profile = profile or {}
    wiki = wiki if isinstance(wiki, dict) else {}
    plantnet_detail = plantnet_detail if isinstance(plantnet_detail, dict) else None
    gbif_tax = profile.get("taxonomia") or gbif_final or {}
    col_class = (col_rec or {}).get("clasificacion") or {}

    taxonomia = {
        "nombre_aceptado": accepted_name,
        "autoria": core.get("autoria"),
        "rango": core.get("rango"),
        "familia": core.get("familia"),
        "genero": core.get("genero"),
        "orden": core.get("orden"),
        "clase": core.get("clase"),
        "publicado_en": gbif_tax.get("publicado_en"),
        "estado_gbif": gbif_tax.get("estado"),
        "sinonimos": profile.get("sinonimos") or [],
    }
    if core.get("sinonimo_coincidente"):
        taxonomia["sinonimo_coincidente"] = core.get("sinonimo_coincidente")

    distribucion = profile.get("distribucion") or {}
    rango_nativo = {
        "resumen_wcvp_powo": (col_rec or {}).get("rango_nativo"),
        "localidades_nativas_gbif": (distribucion.get("nativas") or [])[:40],
        "localidades_introducidas_gbif": (distribucion.get("introducidas") or [])[:15],
    }

    common = dict(core.get("nombres_comunes") or {"es": [], "en": []})
    if plantnet_detail:
        common["es"] = dedupe_ci(
            list(common.get("es") or []) + list(plantnet_detail.get("nombres_comunes") or []),
            20,
        )

    enlaces = {
        **(core.get("enlaces") or {}),
        **({"wikipedia_es": wiki["es"]["url"]} if isinstance(wiki.get("es"), dict) else {}),
        **({"wikipedia_en": wiki["en"]["url"]} if isinstance(wiki.get("en"), dict) else {}),
    }
    identify_url = (plantnet_detail or {}).get("url_identify") or plantnet.fallback_identify_url(
        accepted_name, core.get("autoria")
    )
    geo_url = (plantnet_detail or {}).get("url_geo") or plantnet.geo_explorer_url()
    plantuse_url = (plantnet_detail or {}).get("url_plantuse")
    if identify_url:
        enlaces["plantnet_identify"] = identify_url
    if plantuse_url:
        enlaces["plantuse"] = plantuse_url
    enlaces["plantnet_geo"] = geo_url

    fuentes: list[dict[str, Any]] = [
        {
            "nombre": "Catalogue of Life / WCVP-POWO",
            "url": (col_rec or {}).get("powo_url") or "https://www.catalogueoflife.org/",
        },
        {
            "nombre": "GBIF Backbone Taxonomy",
            "url": (profile or {}).get("url") or (core.get("enlaces") or {}).get("gbif"),
        },
        {
            "nombre": "iNaturalist",
            "url": (core.get("enlaces") or {}).get("inaturalist"),
        },
        {
            "nombre": "Wikipedia",
            "url": ((wiki.get("es") or {}).get("url") or (wiki.get("en") or {}).get("url")),
        },
    ]

    def _add_fuente(nombre_fuente: str, url: str | None) -> None:
        if not url:
            return
        if any(f.get("url") == url for f in fuentes):
            return
        fuentes.append({"nombre": nombre_fuente, "url": url})

    _add_fuente("Pl@ntNet Identify", identify_url)
    _add_fuente("PlantUse", plantuse_url)
    _add_fuente("GeoPl@ntNet", geo_url)

    plantnet_data: dict[str, Any] = (
        plantnet_detail
        if plantnet_detail
        else {
            "encontrado": False,
            "url_identify": identify_url,
            "url_geo": geo_url,
        }
    )

    result: dict[str, Any] = {
        "consulta": core.get("consulta"),
        "resuelto": True,
        "taxonomia": taxonomia,
        "nombres_comunes": common,
        "rango_nativo": rango_nativo,
        "descripcion_botanica_gbif": profile.get("descripciones") or [],
        "resumenes_wikipedia": wiki,
        "inaturalist": {
            "observaciones": (inat_detail or {}).get("observaciones") or (inat_es or {}).get("observaciones"),
            "estado_conservacion": (inat_detail or {}).get("estado_conservacion"),
            "nombre_comun_en": (inat_en or {}).get("nombre_comun"),
            "url": (core.get("enlaces") or {}).get("inaturalist"),
        },
        "plantnet": plantnet_data,
        "cultivar_o_descriptor_no_resuelto": core.get("cultivar_o_descriptor_no_resuelto"),
        "candidatos_alternativos": core.get("candidatos_alternativos") or [],
        "enlaces": enlaces,
        "fuentes": [f for f in fuentes if f.get("url")],
        "metodo_resolucion": core.get("metodo_resolucion"),
        "ids": ids,
    }
    if warnings:
        result["avisos"] = warnings
    return result
