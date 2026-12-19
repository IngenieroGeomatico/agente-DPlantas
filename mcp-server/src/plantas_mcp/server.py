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
from .sources import aspca, gbif, literature, web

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
2. Usa `ficha_planta` para obtener taxonomía aceptada, sinónimos, rango nativo, descripciones botánicas y resúmenes.
3. Para cuidados, diagnóstico o propagación, busca evidencia en `buscar_literatura` (prefiere consultas en inglés
   con el nombre científico y términos técnicos) y lee documentación oficial con `leer_fuente`.
4. Para toxicidad de mascotas usa `toxicidad_mascotas` (ASPCA). Si no encuentra la especie, NO asumas que es no tóxica:
   indica la incertidumbre y sugiere consultar ASPCA o un veterinario.
5. Cita las fuentes (URL/DOI) y distingue la evidencia científica de la práctica hortícola extendida.
Nunca inventes citas, cifras ni nombres científicos."""

mcp = MCPServer("plantas", instructions=INSTRUCTIONS)


def _dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


@mcp.tool()
async def resolver_planta(nombre: str) -> str:
    """Resuelve un nombre común o científico de planta a su taxonomía aceptada.

    Combina iNaturalist (nombres comunes en español/inglés), GBIF Backbone Taxonomy y
    Catalogue of Life/WCVP-POWO. Devuelve el nombre científico aceptado, autoría, rango,
    familia, rango nativo, nombres comunes, enlaces (POWO, GBIF, iNaturalist), candidatos
    alternativos y avisos (p. ej. cultivar no resuelto o coincidencia solo a nivel de género).
    Úsala SIEMPRE antes de dar pautas específicas de una planta.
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
    de Wikipedia en español e inglés, datos de iNaturalist y enlaces a las fuentes.
    """
    try:
        return _dumps(await taxonomy.ficha_planta(nombre))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Fallo en ficha_planta(%r)", nombre)
        return _dumps({"error": f"No se pudo obtener la ficha: {exc}", "consulta": nombre})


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
