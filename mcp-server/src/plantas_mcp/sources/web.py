"""Lectura y extracción de texto limpio de páginas web, PDFs y texto plano."""

from __future__ import annotations

import asyncio
import io
import ipaddress
import re
import socket
from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from ..http import SourceError, get_http

WEB_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0 Safari/537.36 agente-DPlantas/0.1"
    ),
    "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,text/plain;q=0.8,*/*;q=0.5",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}


def _is_public_ip(ip: ipaddress._BaseAddress) -> bool:
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


async def validate_public_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise SourceError("Solo se admiten URLs http o https.")
    if not parsed.hostname:
        raise SourceError("La URL no tiene un dominio válido.")
    if parsed.username or parsed.password:
        raise SourceError("No se admiten URLs con credenciales incrustadas.")
    if parsed.port and parsed.port not in {80, 443}:
        raise SourceError("Solo se permiten los puertos 80 y 443.")
    host = parsed.hostname
    if host.lower() in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
        raise SourceError("No se permiten dominios locales o privados.")
    try:
        literal = ipaddress.ip_address(host)
        if not _is_public_ip(literal):
            raise SourceError("No se permiten direcciones IP privadas o reservadas.")
        return url
    except ValueError:
        pass
    try:
        infos = await asyncio.get_running_loop().run_in_executor(
            None, lambda: socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        )
    except OSError as exc:
        raise SourceError(f"No se pudo resolver el dominio {host}") from exc
    if not infos:
        raise SourceError(f"No se pudo resolver el dominio {host}")
    for info in infos:
        sockaddr = info[4]
        ip = ipaddress.ip_address(sockaddr[0])
        if not _is_public_ip(ip):
            raise SourceError("El dominio resuelve a una dirección privada o reservada; no se permite.")
    return url


def _decode_bytes(content: bytes, content_type: str, encoding: str | None) -> str:
    charset = None
    match = re.search(r"charset=([\w\-]+)", content_type or "", re.I)
    if match:
        charset = match.group(1)
    for enc in [charset, encoding, "utf-8", "latin-1"]:
        if not enc:
            continue
        try:
            return content.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return content.decode("utf-8", errors="replace")


def _fallback_html_text(html_text: str) -> tuple[str, str]:
    soup = BeautifulSoup(html_text, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    for tag in soup(["script", "style", "noscript", "nav", "footer", "header", "aside", "form", "svg"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    text = main.get_text("\n", strip=True)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return title, text


def _extract_pdf(content: bytes) -> dict[str, str]:
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(content))
    except Exception as exc:  # pypdf lanza varios tipos de error
        raise SourceError(f"No se pudo leer el PDF: {exc}") from exc
    pages: list[str] = []
    for idx, page in enumerate(reader.pages[:60]):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        if text.strip():
            pages.append(f"\n--- Página {idx + 1} ---\n{text.strip()}")
    text = "\n".join(pages).strip()
    meta = reader.metadata or {}
    title = ""
    try:
        title = str(meta.get("/Title") or meta.get("title") or "")
    except Exception:
        title = ""
    author = ""
    try:
        author = str(meta.get("/Author") or meta.get("author") or "")
    except Exception:
        author = ""
    return {"title": title.strip(), "text": text, "author": author.strip()}


def _extract_html(content: bytes, content_type: str, encoding: str | None) -> dict[str, str]:
    html_text = _decode_bytes(content, content_type, encoding)
    title = ""
    text = ""
    author = ""
    date = ""
    sitename = ""
    try:
        import trafilatura

        raw = trafilatura.extract(
            content,
            output_format="json",
            with_metadata=True,
            include_comments=False,
            include_tables=True,
            favor_recall=True,
        )
        if raw:
            import json

            parsed = json.loads(raw)
            text = (parsed.get("text") or "").strip()
            title = (parsed.get("title") or "").strip()
            author = (parsed.get("author") or "").strip()
            date = (parsed.get("date") or "").strip()
            sitename = (parsed.get("sitename") or "").strip()
    except Exception:
        text = ""
    if len(text) < 150:
        fb_title, fb_text = _fallback_html_text(html_text)
        if len(fb_text) > len(text):
            text = fb_text
            title = title or fb_title
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return {
        "title": title,
        "text": text,
        "author": author,
        "date": date,
        "sitename": sitename,
    }


async def read_url(url: str, *, max_chars: int = 12000, offset: int = 0) -> dict[str, Any]:
    url = await validate_public_url(url)
    max_chars = max(500, min(int(max_chars), 30000))
    offset = max(0, int(offset))
    content, content_type, final_url, encoding = await get_http().get_bytes(
        url,
        headers=WEB_HEADERS,
        ttl=1800,
        retries=1,
        timeout=35.0,
        max_bytes=8_000_000,
    )
    ctype = (content_type or "").lower()
    is_pdf = "pdf" in ctype or content[:5] == b"%PDF-" or urlparse(final_url).path.lower().endswith(".pdf")

    meta: dict[str, str]
    if is_pdf:
        meta = _extract_pdf(content)
        kind = "pdf"
    elif "html" in ctype or b"<html" in content[:2000].lower() or b"<!doctype html" in content[:2000].lower():
        meta = _extract_html(content, content_type, encoding)
        kind = "html"
    elif "text/" in ctype or "json" in ctype:
        meta = {"title": "", "text": _decode_bytes(content, content_type, encoding)}
        kind = "texto"
    else:
        raise SourceError(
            f"Tipo de contenido no soportado ({content_type or 'desconocido'}). "
            "Solo se leen páginas HTML, PDF y texto plano."
        )

    full_text = meta.get("text") or ""
    if not full_text.strip():
        raise SourceError(
            "No se pudo extraer texto de la página (puede requerir JavaScript, estar protegida o vacía). "
            "Prueba con otra URL o con la herramienta de lectura web del cliente."
        )
    total = len(full_text)
    excerpt = full_text[offset : offset + max_chars]
    host = urlparse(final_url).hostname or ""
    result: dict[str, Any] = {
        "url": url,
        "url_final": final_url,
        "sitio": meta.get("sitename") or host,
        "titulo": meta.get("title") or "",
        "fecha": meta.get("date") or None,
        "autores": meta.get("author") or None,
        "tipo_contenido": kind,
        "texto": excerpt,
        "total_caracteres": total,
        "inicio": offset,
        "fin": offset + len(excerpt),
        "truncado": offset + len(excerpt) < total,
    }
    if total < 400:
        result["aviso"] = (
            "Se extrajo muy poco texto; la página puede depender de JavaScript o estar limitada. "
            "Contrasta con otra fuente."
        )
    return result

