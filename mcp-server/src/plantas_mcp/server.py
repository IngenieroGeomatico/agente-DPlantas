"""Servidor MCP `plantas`: herramientas científicas para el cuidado de plantas.

Ejecución stdio: `plantas-mcp` (entrada declarada en pyproject.toml).
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from typing import Any

from mcp.server.mcpserver import MCPServer

from . import taxonomy
from .http import SourceError
from .sources import aspca, clima, gbif, literature, plantnet, web

logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("plantas_mcp")

INSTRUCTIONS = """Servidor MCP de botánica y cuidado de plantas (fuentes abiertas y científicas).
Flujo recomendado:
1. Antes de responder sobre una planta concreta, llama a `resolver_planta` con el nombre común o científico.
   Si la resolución es a nivel de género, es ambigua o hay un cultivar no resuelto, indícalo y pide confirmación/foto.
2. Usa `ficha_planta` para obtener taxonomía aceptada, sinónimos, rango nativo, descripciones botánicas, resúmenes
   y ficha de Pl@ntNet (nombres comunes, imágenes con licencia, observaciones y enlaces).
3. Para distribución geográfica, modelos de GeoPl@ntNet o fotos verificadas usa `plantnet_geo` (con `area` y,
   opcionalmente, `latitud`/`longitud` para ocurrencias cercanas). Sus modelos cubren sobre todo flora europea.
   Devuelve los enlaces a Pl@ntNet Identify, PlantUse y GeoPl@ntNet (`enlace_identify`, `enlace_plantuse`,
   `enlace_geo`), que también aparecen en `enlaces` de `resolver_planta`/`ficha_planta`.
4. Para adaptar riego, heladas, calor y estacionalidad a una localidad, usa `geocodificar_lugar` si necesitas
   coordenadas y `clima_local` con un lugar o latitud/longitud (previsión orientativa de Open-Meteo; no sustituye
   avisos oficiales).
5. Para cuidados, diagnóstico o propagación, busca evidencia en `buscar_literatura` (prefiere consultas en inglés
   con el nombre científico y términos técnicos) y lee documentación oficial con `leer_fuente`.
6. Para toxicidad de mascotas usa `toxicidad_mascotas` (ASPCA). Si no encuentra la especie, NO asumas que es no tóxica:
   indica la incertidumbre y sugiere consultar ASPCA o un veterinario.
7. Cita las fuentes (URL/DOI) y distingue la evidencia científica de la práctica hortícola extendida.
Nunca inventes citas, cifras ni nombres científicos."""

mcp = MCPServer("plantas", instructions=INSTRUCTIONS)


def _dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


@mcp.tool()
async def resolver_planta(nombre: str) -> str:
    """Resuelve un nombre común o científico de planta a su taxonomía aceptada.

    Combina iNaturalist (nombres comunes en español/inglés), GBIF Backbone Taxonomy y
    Catalogue of Life/WCVP-POWO. Devuelve el nombre científico aceptado, autoría, rango,
    familia, rango nativo, nombres comunes, enlaces (POWO, GBIF, iNaturalist, Pl@ntNet
    Identify, PlantUse y GeoPl@ntNet), candidatos alternativos y avisos (p. ej. cultivar
    no resuelto o coincidencia solo a nivel de género). Úsala SIEMPRE antes de dar pautas
    específicas de una planta.
    """
    try:
        return _dumps(await taxonomy.resolver_planta(nombre))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en resolver_planta(%r)", nombre)
        return _dumps({"error": f"No se pudo resolver la planta: {exc}", "consulta": nombre})


@mcp.tool()
async def ficha_planta(nombre: str) -> str:
    """Ficha botánica consolidada de una planta (nombre común o científico).

    Incluye taxonomía aceptada, sinónimos, nombres comunes, rango nativo (WCVP/POWO vía
    Catalogue of Life + localidades de GBIF), descripciones botánicas de GBIF, resúmenes
    de Wikipedia en español e inglés, datos de iNaturalist, ficha de Pl@ntNet (nombres
    comunes, sinónimos, imágenes por órgano con autor/licencia, observaciones, estado
    IUCN y enlaces a Identify/PlantUse/GeoPl@ntNet) y enlaces a las fuentes. Los enlaces
    a Pl@ntNet Identify y GeoPl@ntNet se incluyen siempre, aunque falle la verificación
    de la ficha. Para adaptar los cuidados al clima local usa `clima_local` o
    `geocodificar_lugar`.
    """
    try:
        return _dumps(await taxonomy.ficha_planta(nombre))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en ficha_planta(%r)", nombre)
        return _dumps({"error": f"No se pudo obtener la ficha: {exc}", "consulta": nombre})


@mcp.tool()
async def plantnet_geo(
    nombre: str,
    area: str = "france",
    latitud: float | None = None,
    longitud: float | None = None,
    limite: int = 5,
) -> str:
    """Consulta Pl@ntNet (ficha de especie, nombres, imágenes y enlaces) y GeoPl@ntNet.

    Devuelve la ficha de la especie en Pl@ntNet (nombres comunes, sinónimos, imágenes con
    autor/licencia, observaciones, estado IUCN y enlaces) junto con los enlaces a
    Pl@ntNet Identify (`enlace_identify`), PlantUse (`enlace_plantuse`) y GeoPl@ntNet
    (`enlace_geo`), y, si existe, los modelos de distribución de GeoPl@ntNet para un área
    (códigos como `france`, `spain`, `belgium`, `switzerland`). Con `latitud` y
    `longitud` añade las ocurrencias más cercanas del modelo por defecto. Es
    complementaria a `ficha_planta`; úsala para distribución geográfica, fotos
    verificadas o cuando interese contrastar con otro nomenclátor. Si no hay ficha o
    modelo, devuelve igualmente los enlaces de Identify y del explorador de GeoPl@ntNet.
    """
    try:
        return _dumps(await plantnet_geo_impl(nombre, area, latitud, longitud, limite))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en plantnet_geo(%r)", nombre)
        return _dumps({"error": f"No se pudo consultar Pl@ntNet: {exc}", "consulta": nombre})


async def plantnet_geo_impl(
    nombre: str,
    area: str = "france",
    latitud: float | None = None,
    longitud: float | None = None,
    limite: int = 5,
) -> dict[str, Any]:
    core = await taxonomy._resolve_core(nombre)  # noqa: SLF001
    result: dict[str, Any] = {"consulta": nombre, "area": (area or "france").strip().lower()}
    if not core.get("resuelto"):
        result.update(
            {
                "resuelto": False,
                "avisos": core.get("avisos") or [],
                "candidatos_alternativos": core.get("candidatos_alternativos") or [],
            }
        )
        return result

    result["resolucion"] = {
        "nombre_cientifico": core.get("nombre_cientifico"),
        "autoria": core.get("autoria"),
        "rango": core.get("rango"),
        "familia": core.get("familia"),
        "enlaces": core.get("enlaces") or {},
    }
    gbif_final = core.get("_gbif") or {}
    col_rec = core.get("_col") or {}
    pn = await plantnet.lookup_species(
        core.get("nombre_cientifico") or nombre,
        author=core.get("autoria"),
        aliases=[
            gbif_final.get("nombre_cientifico"),
            col_rec.get("etiqueta"),
            core.get("consulta"),
        ],
        lang="es",
    )
    if not pn:
        accepted_name = core.get("nombre_cientifico") or nombre
        fallback_url = plantnet.fallback_identify_url(accepted_name, core.get("autoria"))
        geo_explorer = plantnet.geo_explorer_url()
        result["plantnet"] = {
            "encontrado": False,
            "url_identify": fallback_url,
            "url_geo": geo_explorer,
        }
        result["enlace_identify"] = fallback_url
        result["enlace_plantuse"] = None
        result["enlace_geo"] = geo_explorer
        result["avisos"] = [
            "No se encontró una ficha exacta en Pl@ntNet para el nombre resuelto; "
            "puede ser un híbrido, cultivar o especie ausente de su nomenclátor. "
            "Prueba con el nombre científico completo con autoría o revisa el enlace de Identify."
        ]
        return result

    result["plantnet"] = pn
    result["enlace_identify"] = pn.get("url_identify")
    result["enlace_plantuse"] = pn.get("url_plantuse")
    area_code = result["area"]
    full_name = f"{pn.get('nombre_cientifico') or ''} {pn.get('autoria') or ''}".strip()
    models = await plantnet.geo_species_models(full_name, area_code)
    geo: dict[str, Any] = {"area": area_code, "modelos_disponibles": models}
    if not models:
        geo["aviso"] = (
            f"GeoPl@ntNet no tiene modelos de distribución para esta especie en «{area_code}». "
            "Puede no estar en el catálogo de esa área (los modelos cubren sobre todo flora europea) "
            "o el código de área no existir. Prueba con france, spain, belgium, switzerland, etc."
        )
        geo["enlace_mapa"] = pn.get("url_geo")
    else:
        chosen = next((m for m in models if m.get("por_defecto")), models[0])
        geo["modelo_por_defecto"] = chosen
        geo["enlace_mapa"] = plantnet.geo_map_url(area_code, chosen, lat=latitud, lon=longitud)
        if latitud is not None and longitud is not None and chosen.get("label") is not None:
            try:
                occurrences = await plantnet.geo_nearest_occurrences(
                    str(chosen["model_code"]),
                    chosen["label"],
                    float(longitud),
                    float(latitud),
                    limit=limite,
                )
                geo["ocurrencias_cercanas"] = {
                    "modelo": chosen["model_code"],
                    "coordenadas": {"latitud": latitud, "longitud": longitud},
                    "resultados": occurrences,
                }
            except Exception as exc:  # noqa: BLE001
                if "404" in str(exc):
                    geo["ocurrencias_cercanas"] = {
                        "modelo": chosen["model_code"],
                        "coordenadas": {"latitud": latitud, "longitud": longitud},
                        "resultados": [],
                        "aviso": (
                            "No se encontraron ocurrencias cercanas para esta especie en el "
                            "modelo seleccionado (puede no haber registros en esa zona o el "
                            "modelo no exponer ocurrencias)."
                        ),
                    }
                else:
                    geo["ocurrencias_cercanas"] = {"error": str(exc)}
        else:
            geo["nota"] = "Añade latitud y longitud para consultar las ocurrencias más cercanas."
    result["geoplantnet"] = geo
    result["enlace_geo"] = geo.get("enlace_mapa") or pn.get("url_geo")
    return result


@mcp.tool()
async def geocodificar_lugar(lugar: str, limite: int = 5) -> str:
    """Geocodifica un lugar (ciudad, región o país) con Open-Meteo Geocoding.

    Devuelve coordenadas, país, región, elevación, zona horaria y población de hasta
    `limite` coincidencias (máximo 10). Si no hay resultados devuelve `encontrado: false`.
    Úsala para obtener coordenadas o cuando `clima_local` necesite precisar la localidad.
    """
    try:
        return _dumps(await clima.geocode(lugar, limit=limite))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en geocodificar_lugar(%r)", lugar)
        return _dumps({"error": f"No se pudo geocodificar el lugar: {exc}", "consulta": lugar})


@mcp.tool()
async def clima_local(
    lugar: str | None = None,
    latitud: float | None = None,
    longitud: float | None = None,
    dias: int = 7,
) -> str:
    """Previsión meteorológica actual y diaria (Open-Meteo) para adaptar los cuidados.

    Acepta un `lugar` (se geocodifica) o `latitud`/`longitud`. Devuelve condiciones
    actuales, previsión diaria (temperaturas, lluvia, viento, UV, salida/puesta de sol)
    y avisos orientativos para heladas, frío o calor extremo. La previsión es orientativa
    y no sustituye los avisos meteorológicos oficiales.
    """
    try:
        return _dumps(
            await clima_local_impl(lugar=lugar, latitud=latitud, longitud=longitud, dias=dias)
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en clima_local(%r, %r, %r)", lugar, latitud, longitud)
        return _dumps(
            {
                "error": f"No se pudo consultar el clima: {exc}",
                "consulta": {"lugar": lugar, "latitud": latitud, "longitud": longitud},
            }
        )


async def clima_local_impl(
    lugar: str | None = None,
    latitud: float | None = None,
    longitud: float | None = None,
    dias: int = 7,
) -> dict[str, Any]:
    consulta: dict[str, Any] = {
        "lugar": lugar,
        "latitud": latitud,
        "longitud": longitud,
        "dias": dias,
    }
    if latitud is not None and longitud is not None:
        try:
            lat = float(latitud)
            lon = float(longitud)
        except (TypeError, ValueError) as exc:
            raise ValueError("Latitud y longitud deben ser números") from exc
        if not (-90.0 <= lat <= 90.0):
            raise ValueError("La latitud debe estar entre -90 y 90")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError("La longitud debe estar entre -180 y 180")
        clima_res = await clima.forecast(lat, lon, days=dias)
        ubicacion = {
            "nombre": lugar or f"{lat}, {lon}",
            "latitud": lat,
            "longitud": lon,
            "origen": "coordenadas",
        }
        return {
            "encontrado": True,
            "consulta": consulta,
            "ubicacion": ubicacion,
            "clima": clima_res,
            "fuentes": [clima_res["fuente"]],
        }

    if not lugar or not lugar.strip():
        return {
            "encontrado": False,
            "consulta": consulta,
            "aviso": (
                "Indica un lugar (ciudad, región o país) o proporciona latitud y longitud "
                "para consultar el clima."
            ),
        }

    geo = await clima.geocode(lugar, limit=5)
    if not geo.get("encontrado"):
        return {
            "encontrado": False,
            "consulta": consulta,
            "aviso": (
                f"No se encontró ninguna localidad para «{lugar}». Prueba con el nombre de una "
                "ciudad acompañado del país o aporta latitud y longitud."
            ),
            "fuentes": [geo.get("fuente")] if geo.get("fuente") else [],
        }

    resultados = geo.get("resultados") or []
    primera = resultados[0]
    try:
        lat = float(primera["latitud"])
        lon = float(primera["longitud"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SourceError(
            "La geocodificación devolvió una localidad sin coordenadas válidas"
        ) from exc
    clima_res = await clima.forecast(lat, lon, days=dias)
    ubicacion = {
        "nombre": primera.get("nombre"),
        "pais": primera.get("pais"),
        "codigo_pais": primera.get("codigo_pais"),
        "region": primera.get("region"),
        "subregion": primera.get("subregion"),
        "latitud": lat,
        "longitud": lon,
        "elevacion": primera.get("elevacion"),
        "zona_horaria": primera.get("zona_horaria"),
        "poblacion": primera.get("poblacion"),
        "origen": "geocodificacion",
    }
    fuentes = [geo["fuente"], clima_res["fuente"]]
    out: dict[str, Any] = {
        "encontrado": True,
        "consulta": consulta,
        "ubicacion": ubicacion,
        "clima": clima_res,
        "fuentes": fuentes,
    }
    if len(resultados) > 1:
        out["advertencia"] = (
            f"Se encontraron {len(resultados)} localidades para «{lugar}»; se usó la primera "
            f"({ubicacion.get('nombre')}, {ubicacion.get('pais') or 'país desconocido'}). "
            "Si no es la correcta, especifica ciudad y país o usa latitud y longitud."
        )
        out["coincidencias"] = [
            {
                "nombre": r.get("nombre"),
                "pais": r.get("pais"),
                "region": r.get("region"),
                "latitud": r.get("latitud"),
                "longitud": r.get("longitud"),
            }
            for r in resultados[:3]
        ]
    return out


@mcp.tool()
async def buscar_literatura(
    consulta: str,
    limite: int = 6,
    desde: int | None = None,
    solo_acceso_abierto: bool = False,
) -> str:
    """Busca artículos científicos en OpenAlex y Europe PMC (APIs abiertas, sin clave).

    Devuelve título, año, autores, revista, DOI/URL, acceso abierto, citas y resumen
    (cuando la API lo proporciona). Para mejores resultados usa inglés y el nombre
    científico (p. ej. "Syngonium podophyllum cutting propagation substrate" o
    "Monstera root rot Pythium recovery"). `desde` filtra por año mínimo.
    """
    try:
        result = await literature.search_literature(
            consulta,
            limit=limite,
            since=desde,
            open_access_only=solo_acceso_abierto,
        )
        return _dumps(result)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en buscar_literatura(%r)", consulta)
        return _dumps({"error": f"No se pudo buscar literatura: {exc}", "consulta": consulta})


@mcp.tool()
async def leer_fuente(url: str, max_caracteres: int = 12000, inicio: int = 0) -> str:
    """Lee una URL pública (HTML, PDF o texto) y devuelve su texto principal limpio.

    Útil para documentación de extensión universitaria, RHS, ASPCA, USDA, guías
    botánicas y artículos de acceso abierto. Extrae título, sitio, fecha y texto;
    permite paginar con `inicio` y `max_caracteres` (máx. 30000).
    """
    try:
        result = await web.read_url(url, max_chars=max_caracteres, offset=inicio)
        return _dumps(result)
    except SourceError as exc:
        return _dumps({"error": str(exc), "url": url})
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en leer_fuente(%r)", url)
        return _dumps({"error": f"No se pudo leer la fuente: {exc}", "url": url})


@mcp.tool()
async def toxicidad_mascotas(
    nombre: str,
    nombres_comunes: list[str] | None = None,
) -> str:
    """Consulta toxicidad para perros, gatos y caballos en ASPCA Animal Poison Control.

    Acepta nombre científico o común. Resuelve la planta, prueba fichas de ASPCA generadas
    a partir de nombres comunes/sinónimos y valida que el nombre científico de la ficha
    coincida. Devuelve toxicidad por especie, principios tóxicos, signos clínicos, fuente
    y aviso de emergencia. Si no encuentra ficha, devuelve `encontrado: false` (no implica
    que la planta sea segura).
    """
    try:
        return _dumps(await toxicidad_mascotas_impl(nombre, nombres_comunes))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en toxicidad_mascotas(%r)", nombre)
        return _dumps({"error": f"No se pudo consultar la toxicidad: {exc}", "consulta": nombre})


async def toxicidad_mascotas_impl(
    nombre: str, nombres_comunes: list[str] | None = None
) -> dict[str, Any]:
    extra_names = [n.strip() for n in (nombres_comunes or []) if n and n.strip()]
    core = await taxonomy._resolve_core(nombre)  # noqa: SLF001
    resolution_summary: dict[str, Any] = {"consulta": nombre}
    if core.get("resuelto"):
        accepted = core["nombre_cientifico"]
        resolution_summary.update(
            {
                "nombre_cientifico": accepted,
                "rango": core.get("rango"),
                "familia": core.get("familia"),
                "nombres_comunes": core.get("nombres_comunes"),
                "enlaces": core.get("enlaces"),
                "avisos": core.get("avisos") or [],
            }
        )
        ids = core.get("ids") or {}
        gbif_key = ids.get("gbif_key")
        common = core.get("nombres_comunes") or {}
        en_names = common.get("en") or []
        es_names = common.get("es") or []
        synonyms: list[str] = []
        if gbif_key:
            try:
                syns = await gbif.synonyms(int(gbif_key))
                synonyms = [s.get("nombre_canonico") or s.get("nombre") for s in syns if s.get("nombre")]
            except Exception:  # noqa: BLE001
                synonyms = []
        if core.get("sinonimo_coincidente"):
            synonyms.insert(0, core["sinonimo_coincidente"])
        all_names = extra_names + en_names + es_names
        result = await aspca.lookup_toxicity(accepted, common_names=all_names, synonyms=synonyms)
        # Enriquecer nombres usados en la resolución si hubo coincidencia parcial.
        if result.get("encontrado"):
            result["nombres_comunes_probados"] = all_names[:12]
        out = {"resolucion": resolution_summary, **result}
    else:
        # Sin resolución taxonómica: intentamos ASPCA directamente con lo aportado.
        result = await aspca.lookup_toxicity(nombre, common_names=extra_names)
        resolution_summary["avisos"] = core.get("avisos") or [
            "No se pudo resolver taxonómicamente el nombre; la consulta a ASPCA puede ser imprecisa."
        ]
        out = {"resolucion": resolution_summary, **result}

    out["emergencia"] = (
        "Si sospechas ingestión: contacta de inmediato con tu veterinario o un servicio de urgencias "
        "veterinarias. En EE. UU., ASPCA Animal Poison Control: (888) 426-4435 (puede aplicar tarifa). "
        "En España, Instituto Nacional de Toxicología (24 h): 91 562 04 20."
    )
    if not out.get("encontrado"):
        out["advertencia_importante"] = (
            "No asumas que la planta es no tóxica por no encontrar ficha en ASPCA: "
            "puede faltar información o requerir búsqueda adicional. Consulta con un veterinario."
        )
        sci = resolution_summary.get("nombre_cientifico") or nombre
        out["sugerencia_busqueda"] = f'site:aspca.org "{sci}" toxic plants'
        out["url_listado_aspca"] = aspca.BASE
    return out


def main() -> None:
    """Punto de entrada del servidor MCP (transporte stdio)."""
    mcp.run()


if __name__ == "__main__":
    main()
