"""Pruebas de integración: APIs reales y servidor MCP por stdio.

Ejecutar con: `uv run pytest -m integration`
"""

import asyncio
import json
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration


def _parse_jsonrpc_lines(stdout: str) -> list[dict]:
    messages = []
    for line in stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                messages.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return messages


async def _mcp_exchange(requests: list[dict], timeout: float = 90.0) -> list[dict]:
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "plantas_mcp.server",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    assert proc.stdin and proc.stdout and proc.stderr
    expected_ids = {req["id"] for req in requests if "id" in req}
    responses: list[dict] = []
    try:
        for req in requests:
            proc.stdin.write((json.dumps(req) + "\n").encode("utf-8"))
            await proc.stdin.drain()
            if "id" in req:
                # Esperamos la respuesta de cada petición antes de enviar la siguiente.
                while True:
                    line = await asyncio.wait_for(proc.stdout.readline(), timeout=timeout)
                    if not line:
                        raise AssertionError("El servidor MCP cerró stdout antes de responder")
                    msg = _parse_jsonrpc_lines(line.decode("utf-8", errors="replace"))
                    if not msg:
                        continue
                    responses.extend(msg)
                    if msg[0].get("id") == req["id"]:
                        break
        assert {r.get("id") for r in responses if "id" in r} >= expected_ids
        return responses
    finally:
        if proc.stdin:
            proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=5)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()


@pytest.mark.asyncio
async def test_mcp_stdio_lista_herramientas_y_resuelve_planta():
    requests = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "pytest", "version": "0.1"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "resolver_planta", "arguments": {"nombre": "singonio confetti"}},
        },
    ]
    responses = await _mcp_exchange(requests, timeout=120)
    by_id = {r.get("id"): r for r in responses}
    assert 1 in by_id and "result" in by_id[1]
    tool_names = {t["name"] for t in by_id[2]["result"]["tools"]}
    assert {
        "resolver_planta",
        "plantnet_geo",
        "toxicidad_mascotas",
        "geocodificar_lugar",
        "clima_local",
    } <= tool_names
    content = by_id[3]["result"]["content"][0]["text"]
    payload = json.loads(content)
    assert payload["resuelto"] is True
    assert payload["nombre_cientifico"] == "Syngonium podophyllum"


@pytest.mark.asyncio
async def test_resolver_y_toxicidad_en_vivo():
    from plantas_mcp import taxonomy

    r = await taxonomy.resolver_planta("lengua de suegra")
    assert r["resuelto"] is True
    assert r["nombre_cientifico"] == "Dracaena trifasciata"

    r2 = await taxonomy.resolver_planta("Monstera deliciosa")
    assert r2["nombre_cientifico"] == "Monstera deliciosa"
    assert "Araceae" in (r2.get("familia") or "")

    from plantas_mcp import server

    tox = await server.toxicidad_mascotas_impl("Monstera deliciosa")
    assert tox["encontrado"] is True
    assert tox["toxicidad"]["perros"] is True
    assert tox["toxicidad"]["gatos"] is True


@pytest.mark.asyncio
async def test_literatura_y_leer_fuente_en_vivo():
    from plantas_mcp import server

    lit = json.loads(await server.buscar_literatura("Syngonium podophyllum propagation", limite=3))
    assert lit.get("resultados"), lit
    w = json.loads(
        await server.leer_fuente("https://plants.ces.ncsu.edu/plants/monstera-deliciosa/", max_caracteres=800)
    )
    assert "texto" in w and len(w["texto"]) > 100


@pytest.mark.asyncio
async def test_plantnet_ficha_y_geo_en_vivo():
    from plantas_mcp import server, taxonomy

    ficha = await taxonomy.ficha_planta("× Amarcrinum memoria-corsii (Ragion.) H.E.Moore")
    assert ficha["taxonomia"]["rango"] == "especie"
    assert ficha["taxonomia"]["nombre_aceptado"].startswith("× Amarcrinum")
    pn = ficha.get("plantnet")
    assert pn and pn.get("encontrado") is True, ficha.get("avisos")
    assert pn["nombre_cientifico"] == "× Amarcrinum memoria-corsii"
    assert "identify.plantnet.org" in ficha["enlaces"]["plantnet_identify"]
    assert "plantuse.plantnet.org" in ficha["enlaces"]["plantuse"]
    assert "geo.plantnet.org" in ficha["enlaces"]["plantnet_geo"]

    monstera = await taxonomy.ficha_planta("Monstera deliciosa")
    assert monstera["plantnet"]["observaciones"] > 0
    assert len(monstera["plantnet"]["nombres_comunes"]) > 5

    resuelta = await taxonomy.resolver_planta("Monstera deliciosa")
    assert "identify.plantnet.org" in resuelta["enlaces"]["plantnet_identify"]
    assert "geo.plantnet.org" in resuelta["enlaces"]["plantnet_geo"]

    geo = await server.plantnet_geo_impl(
        "Urtica dioica", area="france", latitud=48.8566, longitud=2.3522, limite=2
    )
    assert geo["plantnet"]["nombre_cientifico"] == "Urtica dioica"
    assert geo["geoplantnet"]["modelos_disponibles"]
    assert geo["geoplantnet"]["modelo_por_defecto"]["model_code"] in {"cubes-eu-1", "sat-eu-1"}
    assert geo["geoplantnet"]["ocurrencias_cercanas"]["resultados"]


@pytest.mark.asyncio
async def test_geocodificacion_y_clima_madrid_en_vivo():
    from plantas_mcp import server

    geocode = await server.clima.geocode("Madrid")
    assert geocode["encontrado"] is True
    assert geocode["resultados"]
    assert geocode["resultados"][0]["nombre"] == "Madrid"

    clima = await server.clima_local_impl(lugar="Madrid", dias=3)
    assert clima["encontrado"] is True
    assert clima["ubicacion"]["nombre"]
    assert len(clima["clima"]["dias"]) == 3
    assert clima["clima"]["dias"][0]["fecha"]
