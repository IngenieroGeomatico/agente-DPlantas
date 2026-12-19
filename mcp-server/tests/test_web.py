"""Pruebas unitarias de validación SSRF y lectura de URLs."""

import pytest

from plantas_mcp.http import SourceError
from plantas_mcp.sources import web


@pytest.mark.asyncio
async def test_rechaza_esquemas_no_http():
    for url in ("file:///etc/passwd", "ftp://example.com/x", "javascript:alert(1)"):
        with pytest.raises(SourceError):
            await web.validate_public_url(url)


@pytest.mark.asyncio
async def test_rechaza_localhost_y_privadas():
    for url in (
        "http://localhost/admin",
        "http://127.0.0.1:80/",
        "http://[::1]/",
        "http://192.168.1.1/",
        "http://10.0.0.5/",
        "http://169.254.169.254/latest/meta-data/",
        "http://mi-servidor.local/",
        "http://user:pass@example.com/",
    ):
        with pytest.raises(SourceError):
            await web.validate_public_url(url)


@pytest.mark.asyncio
async def test_rechaza_puertos_no_permitidos():
    with pytest.raises(SourceError):
        await web.validate_public_url("http://example.com:8080/")
    with pytest.raises(SourceError):
        await web.validate_public_url("https://example.com:8443/")


@pytest.mark.asyncio
async def test_acepta_ip_publica_literal():
    assert await web.validate_public_url("https://93.184.216.34/") == "https://93.184.216.34/"


@pytest.mark.asyncio
async def test_rechaza_dominio_que_resuelve_a_privada(monkeypatch):
    async def fake_resolve(*args, **kwargs):
        # validate_public_url usa run_in_executor con socket.getaddrinfo
        return [(2, 1, 6, "", ("127.0.0.1", 80))]

    class FakeLoop:
        async def run_in_executor(self, executor, func):
            return func()

    monkeypatch.setattr(web.socket, "getaddrinfo", lambda *a, **k: [(2, 1, 6, "", ("127.0.0.1", 80))])
    monkeypatch.setattr(web.asyncio, "get_running_loop", lambda: FakeLoop())
    with pytest.raises(SourceError):
        await web.validate_public_url("https://dominio-que-resuelve-local.example/")


def test_fallback_html_extrae_texto_principal():
    html = "<html><head><title>Hola</title></head><body><nav>menú</nav><main><h1>Título</h1><p>Contenido útil de la planta.</p></main></body></html>"
    title, text = web._fallback_html_text(html)
    assert title == "Hola"
    assert "Contenido útil" in text
    assert "menú" not in text
