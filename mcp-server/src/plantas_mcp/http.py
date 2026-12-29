"""Cliente HTTP compartido: caché TTL en memoria, reintentos y errores amigables."""

from __future__ import annotations

import asyncio
import time
from typing import Any
from urllib.parse import urlencode

import httpx

USER_AGENT = (
    "agente-DPlantas/0.1 (servidor MCP de botanica; uso local e investigacion; "
    "https://github.com/agente-DPlantas)"
)

# Cabeceras compatibles con APIs y sitios que rechazan clientes por defecto.
DEFAULT_HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    "Accept": "application/json, text/html, application/xhtml+xml, */*;q=0.8",
}


class SourceError(Exception):
    """Error de una fuente externa con mensaje apto para el usuario."""


class Http:
    """Pequeño envoltorio sobre httpx.AsyncClient con caché TTL."""

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None
        self._cache: dict[str, tuple[float, Any]] = {}
        self._lock = asyncio.Lock()

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(25.0, connect=8.0),
                follow_redirects=True,
                headers=DEFAULT_HEADERS,
                limits=httpx.Limits(max_connections=16, max_keepalive_connections=8),
            )
        return self._client

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    @staticmethod
    def _cache_key(
        url: str,
        params: dict[str, Any] | None,
        headers: dict[str, str] | None,
        body: Any = None,
    ) -> str:
        parts = [url]
        if params:
            parts.append(urlencode(sorted((str(k), str(v)) for k, v in params.items())))
        if headers:
            # Solo distinguimos por cabeceras relevantes para no cachear de más.
            relevant = tuple(sorted((k.lower(), v) for k, v in headers.items()))
            parts.append(repr(relevant))
        if body is not None:
            parts.append(repr(body))
        return "|".join(parts)

    async def _cache_get(self, key: str) -> Any | None:
        async with self._lock:
            item = self._cache.get(key)
            if item and item[0] > time.monotonic():
                return item[1]
            if item:
                self._cache.pop(key, None)
        return None

    async def _cache_set(self, key: str, value: Any, ttl: float) -> None:
        if ttl <= 0:
            return
        async with self._lock:
            if len(self._cache) > 512:
                # Poda simple: elimina entradas caducadas o la mitad más antigua.
                now = time.monotonic()
                self._cache = {k: v for k, v in self._cache.items() if v[0] > now}
                if len(self._cache) > 512:
                    for k in list(self._cache)[:256]:
                        self._cache.pop(k, None)
            self._cache[key] = (time.monotonic() + ttl, value)

    async def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        json_body: Any = None,
        retries: int = 2,
        timeout: float | None = None,
    ) -> httpx.Response:
        client = self._get_client()
        last_error: Exception | None = None
        for attempt in range(retries + 1):
            try:
                resp = await client.request(
                    method,
                    url,
                    params=params,
                    headers=headers,
                    json=json_body,
                    timeout=timeout if timeout is not None else 25.0,
                )
            except httpx.TimeoutException as exc:
                last_error = SourceError(f"Tiempo de espera agotado al conectar con {url}")
                if attempt < retries:
                    await asyncio.sleep(0.6 * (2**attempt))
                    continue
                raise last_error from exc
            except httpx.HTTPError as exc:
                last_error = SourceError(f"No se pudo conectar con {url}: {exc}")
                if attempt < retries:
                    await asyncio.sleep(0.6 * (2**attempt))
                    continue
                raise last_error from exc

            if resp.status_code == 429 or resp.status_code >= 500:
                if attempt < retries:
                    retry_after = resp.headers.get("Retry-After")
                    try:
                        delay = float(retry_after) if retry_after else 0.8 * (2**attempt)
                    except ValueError:
                        delay = 0.8 * (2**attempt)
                    await asyncio.sleep(min(delay, 4.0))
                    continue
                raise SourceError(
                    f"La fuente {url} respondió con error HTTP {resp.status_code} tras varios intentos"
                )
            if resp.status_code >= 400:
                raise SourceError(f"La fuente {url} respondió con error HTTP {resp.status_code}")
            return resp
        raise last_error or SourceError(f"Fallo desconocido al consultar {url}")

    async def get_json(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        ttl: float = 6 * 3600,
        retries: int = 2,
        timeout: float | None = None,
    ) -> Any:
        key = self._cache_key(url, params, headers)
        cached = await self._cache_get(key)
        if cached is not None:
            return cached
        resp = await self._request(
            "GET", url, params=params, headers=headers, retries=retries, timeout=timeout
        )
        try:
            data = resp.json()
        except ValueError as exc:
            raise SourceError(f"La fuente {url} no devolvió JSON válido") from exc
        await self._cache_set(key, data, ttl)
        return data

    async def post_json(
        self,
        url: str,
        *,
        body: Any = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        ttl: float = 0.0,
        retries: int = 2,
        timeout: float | None = None,
    ) -> Any:
        """Envía un POST JSON y devuelve la respuesta JSON (sin caché por defecto)."""
        key = self._cache_key(url, params, headers, body)
        if ttl > 0:
            cached = await self._cache_get(key)
            if cached is not None:
                return cached
        resp = await self._request(
            "POST",
            url,
            params=params,
            headers=headers,
            json_body=body,
            retries=retries,
            timeout=timeout,
        )
        try:
            data = resp.json()
        except ValueError as exc:
            raise SourceError(f"La fuente {url} no devolvió JSON válido") from exc
        if ttl > 0:
            await self._cache_set(key, data, ttl)
        return data

    async def get_bytes(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        ttl: float = 3600,
        retries: int = 2,
        timeout: float | None = None,
        max_bytes: int = 8_000_000,
    ) -> tuple[bytes, str, str, str]:
        """Devuelve (contenido, content_type, url_final, texto_encoding)."""
        key = self._cache_key(url, params, headers)
        cached = await self._cache_get(key)
        if cached is not None:
            return cached
        resp = await self._request(
            "GET", url, params=params, headers=headers, retries=retries, timeout=timeout
        )
        content_length = resp.headers.get("content-length")
        if content_length and content_length.isdigit() and int(content_length) > max_bytes:
            raise SourceError(
                f"El recurso {url} es demasiado grande ({int(content_length)} bytes; máximo {max_bytes})"
            )
        content = resp.content
        if len(content) > max_bytes:
            raise SourceError(
                f"El recurso {url} supera el tamaño máximo permitido ({max_bytes} bytes)"
            )
        result = (
            content,
            resp.headers.get("content-type", ""),
            str(resp.url),
            resp.encoding or "utf-8",
        )
        await self._cache_set(key, result, ttl)
        return result


_http: Http | None = None


def get_http() -> Http:
    global _http
    if _http is None:
        _http = Http()
    return _http
