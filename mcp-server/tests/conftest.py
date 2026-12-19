"""Configuración común de pytest."""

import pytest


@pytest.fixture(autouse=True)
def _reset_http_singleton():
    """El cliente httpx global queda ligado al event loop que lo creó.

    pytest-asyncio usa un loop nuevo por función; reiniciamos el singleton para
    que cada prueba cree su propio cliente en su loop vigente.
    """
    import plantas_mcp.http as http_module

    http_module._http = None
    yield
    http_module._http = None
