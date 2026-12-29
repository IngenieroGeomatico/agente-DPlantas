"""Pruebas básicas de arranque del paquete y de las herramientas del servidor."""

import asyncio
import json

from plantas_mcp import server, taxonomy


def test_server_expone_las_herramientas():
    tools = asyncio.run(server.mcp.list_tools())
    names = {t.name for t in tools}
    assert {
        "resolver_planta",
        "ficha_planta",
        "plantnet_geo",
        "geocodificar_lugar",
        "clima_local",
        "buscar_literatura",
        "leer_fuente",
        "toxicidad_mascotas",
    } <= names


def test_herramientas_devuelven_json_ante_entrada_invalida():
    raw = asyncio.run(server.leer_fuente("file:///etc/passwd"))
    data = json.loads(raw)
    assert "error" in data


def test_toxicidad_sin_resolucion_no_asume_segura(monkeypatch):
    async def fake_lookup(*args, **kwargs):
        return {
            "encontrado": False,
            "nombre_cientifico_consultado": args[0],
            "aviso": "No se encontró ficha",
        }

    async def fake_core(nombre):
        return {"resuelto": False, "avisos": ["No resuelto"]}

    monkeypatch.setattr(taxonomy, "_resolve_core", fake_core)
    monkeypatch.setattr(server.aspca, "lookup_toxicity", fake_lookup)
    result = asyncio.run(server.toxicidad_mascotas_impl("planta inexistente"))
    assert result["encontrado"] is False
    assert "emergencia" in result
    assert "sugerencia_busqueda" in result
    assert "no asumas" in result["advertencia_importante"].lower()
