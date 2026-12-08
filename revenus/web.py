"""Outils web maison : recherche et lecture de pages, sans dépendance supplémentaire.

`httpx` est déjà une dépendance du SDK. `web_fetch` refuse les adresses
privées, boucle et lien-local (protection SSRF), ne lit que du texte et
retourne au plus 120 000 caractères.
"""

from __future__ import annotations

import html
import ipaddress
import re
import socket
from typing import Annotated
from urllib.parse import parse_qs, unquote, urlparse

import httpx
from pydantic import Field

from mistralai import agents

MAX_CONTENT_CHARS = 120_000
REQUEST_TIMEOUT = 20.0
USER_AGENT = "Mozilla/5.0 (compatible; money-maker-agents/0.1)"
BLOCKED_NETWORKS = [
    ipaddress.ip_network(net)
    for net in (
        "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8",
        "169.254.0.0/16", "172.16.0.0/12", "192.168.0.0/16",
        "::1/128", "fc00::/7", "fe80::/10",
    )
]


def _check_public_host(host: str) -> None:
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except socket.gaierror as error:
        raise agents.ToolError(f"Hôte introuvable : {host}") from error
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if any(ip in network for network in BLOCKED_NETWORKS):
            raise agents.ToolError(f"Adresse privée refusée : {host}")


def _strip_html(body: str) -> str:
    text = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", body)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _ddg_result_urls(body: str) -> list[str]:
    links = re.findall(r'href="(/l/\?uddg=[^"]+|https?://[^"]+)"', body)
    urls = []
    for link in links:
        if link.startswith("/l/?uddg="):
            params = parse_qs(urlparse(html.unescape(link)).query)
            link = params.get("uddg", [""])[0]
        link = unquote(link)
        if link.startswith("http") and "duckduckgo.com" not in urlparse(link).netloc:
            urls.append(link)
    return urls


@agents.tool
async def web_search(
    query: Annotated[str, Field(description="Requête de recherche web.")],
    limit: int = 8,
) -> list[dict[str, str]]:
    """Recherche sur le web et retourne titre, URL et extrait pour chaque résultat."""
    limit = max(1, min(limit, 20))
    try:
        response = await httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT, follow_redirects=True, headers={"User-Agent": USER_AGENT}
        ).get("https://html.duckduckgo.com/html/", params={"q": query})
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise agents.ToolError(f"La recherche a échoué, réessaie plus tard : {error}") from error

    body = response.text
    results: list[dict[str, str]] = []
    for url in _ddg_result_urls(body):
        if any(item["url"] == url for item in results):
            continue
        title_match = re.search(rf"<a[^>]+href=\"[^\"]*{re.escape(urlparse(url).netloc)}[^\"]*\"[^>]*>(.*?)</a>", body)
        title = _strip_html(title_match.group(1)) if title_match else url
        results.append({"title": title[:200], "url": url})
        if len(results) >= limit:
            break
    if not results:
        raise agents.ToolError("Aucun résultat pour cette requête. Essaie d'autres mots-clés.")
    return results


@agents.tool
async def web_fetch(
    url: Annotated[str, Field(description="URL http(s) de la page à lire.")],
) -> str:
    """Lit une page web et retourne son contenu texte (markdown simplifié), 120 000 caractères max."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise agents.ToolError("URL invalide : indique une URL http(s) complète.")
    _check_public_host(parsed.hostname or "")
    try:
        response = await httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        ).get(url)
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise agents.ToolError(f"La lecture de {url} a échoué : {error}") from error

    content_type = response.headers.get("content-type", "")
    if not content_type.startswith(("text/", "application/json", "application/xml")):
        raise agents.ToolError(
            f"Type de contenu non supporté ({content_type or 'inconnu'}) : texte seul."
        )
    text = _strip_html(response.text) if "html" in content_type else response.text
    if not text:
        raise agents.ToolError("La page est vide ou illisible.")
    return text[:MAX_CONTENT_CHARS]
