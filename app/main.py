"""Servicio Torznab de hispamula.org."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse, Response

from . import config
from .cache import TTLCache
from .hispamula import (
    Ed2kFile,
    MOVIE_TYPES,
    TV_TYPES,
    HispamulaSession,
    detail,
    looks_like_tv,
    novedades,
    search,
    torznab_subcategories,
)
from .torznab import capabilities, feed

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hispamula-indexer")

app = FastAPI(title="hispamula-indexer")

_session: HispamulaSession | None = None

# Caché de búsquedas y fichas para evitar el re-raspado N+1 (título +
# enlaces ed2k por cada resultado), que hacía que el RSS sync de los *arr
# superase su timeout.
_search_cache = TTLCache(config.CACHE_TTL)
_detail_cache = TTLCache(config.CACHE_TTL)


def get_session() -> HispamulaSession:
    global _session
    if _session is None:
        _session = HispamulaSession(
            base_url=config.BASE_URL,
            username=config.USERNAME,
            password=config.PASSWORD,
            request_delay=config.REQUEST_DELAY,
            timeout=config.TIMEOUT,
            user_agent=config.USER_AGENT,
        )
    return _session


def _filter_type(typ: str, mode: str) -> bool:
    if mode == "movie":
        return typ in MOVIE_TYPES
    if mode == "tv":
        return typ in TV_TYPES
    return True


def _get_detail(session: HispamulaSession, title_id: int):
    det = _detail_cache.get(title_id)
    if det is not None:
        return det
    try:
        det = detail(session, title_id)
    except Exception as exc:  # noqa: BLE001
        logger.warning("error detalle %s: %s", title_id, exc)
        return None
    _detail_cache.set(title_id, det)
    return det


def _detail_files(det) -> list[tuple[Ed2kFile, list[int]]]:
    for f in det.files:
        f.year = det.year
    return [
        (f, torznab_subcategories(det.type, f"{f.name} {f.group_label}"))
        for f in det.files
    ]


def _search_files(query: str, mode: str, limit: int) -> list[tuple[Ed2kFile, list[int]]]:
    session = get_session()
    results = _search_cache.get(query)
    if results is None:
        results = search(session, query)
        _search_cache.set(query, results)
    files: list[tuple[Ed2kFile, list[int]]] = []
    for result in results[:limit]:
        if not _filter_type(result.type, mode):
            continue
        det = _get_detail(session, result.title_id)
        if det is None:
            continue
        files.extend(_detail_files(det))
    return files


def _recent_files(mode: str) -> list[tuple[Ed2kFile, list[int]]]:
    """Feed reciente desde atom.xml, con la fecha real de publicación.

    Se recorren las novedades en su orden (más nueva primero) y se raspa el
    detalle hasta reunir ``RSS_MAX_RESULTS`` títulos del tipo pedido. En TV
    se prefiltra por la pista del título para no raspar películas.
    """
    session = get_session()
    try:
        entradas = novedades(session)
    except Exception as exc:  # noqa: BLE001
        logger.warning("error atom.xml, fallback a portada: %s", exc)
        return _search_files("", mode, config.RSS_MAX_RESULTS)
    if not entradas:
        return _search_files("", mode, config.RSS_MAX_RESULTS)

    files: list[tuple[Ed2kFile, list[int]]] = []
    titulos = 0
    for novedad in entradas:
        if titulos >= config.RSS_MAX_RESULTS:
            break
        if mode == "tv" and not looks_like_tv(novedad.title):
            continue
        if mode == "movie" and looks_like_tv(novedad.title):
            continue
        det = _get_detail(session, novedad.title_id)
        if det is None or not _filter_type(det.type, mode):
            continue
        titulos += 1
        for f in det.files:
            f.year = det.year
            f.published = novedad.published
        files.extend(_detail_files(det))
    return files


def _do_search(query: str, mode: str) -> list[tuple[Ed2kFile, list[int]]]:
    if not query.strip():
        return _recent_files(mode)
    return _search_files(query, mode, config.MAX_RESULTS)


@app.get("/")
@app.get("/api")
@app.get("/api/api")
def api(request: Request) -> Response:
    t = request.query_params.get("t", "search")
    if t == "caps":
        return PlainTextResponse(capabilities(), media_type="application/xml")
    query = request.query_params.get("q", "")
    if t == "rss":
        files = _do_search("", "all")
        return PlainTextResponse(feed(files, ""), media_type="application/xml")
    if t in ("search", "movie", "tvsearch"):
        mode = "movie" if t == "movie" else ("tv" if t == "tvsearch" else "all")
        files = _do_search(query, mode)
        return PlainTextResponse(feed(files, query), media_type="application/xml")
    return PlainTextResponse(feed([], ""), media_type="application/xml")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/status")
def status() -> dict:
    """Observabilidad: ¿está la caché caliente para el RSS sync de *arr?

    ``caliente`` compara las novedades del atom.xml con ``_detail_cache``.
    Cuesta 1 petición a hispamula (solo el feed).
    """
    ids = [n.title_id for n in novedades(get_session())]
    en_cache = sum(1 for tid in ids if _detail_cache.get(tid) is not None)
    return {
        "search_cache": _search_cache.size(),
        "detail_cache": _detail_cache.size(),
        "novedades_total": len(ids),
        "novedades_en_cache": en_cache,
        "caliente": bool(ids) and en_cache == len(ids),
    }
