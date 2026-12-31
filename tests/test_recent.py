from datetime import datetime, timezone
from email.utils import formatdate

from fastapi.testclient import TestClient

from app import main
from app.hispamula import Ed2kFile, Novedad, SearchResult, TitleDetail
from app.main import app

from tests.conftest import FakeSession

client = TestClient(app)


def _file(hash_: str, name: str) -> Ed2kFile:
    return Ed2kFile(
        url=f"ed2k://|file|{name}|10|{hash_}|/",
        name=name,
        size=10,
        hash=hash_,
        group_id=1,
        group_label="1080p: mkv",
    )


def _setup(monkeypatch, novedades, detalles, calls=None):
    session = FakeSession()
    monkeypatch.setattr(main, "get_session", lambda: session)
    monkeypatch.setattr(main, "novedades", lambda s: novedades)
    if calls is not None:
        def fake_detail(s, tid):
            calls.append(tid)
            return detalles[tid]
    else:
        def fake_detail(s, tid):
            return detalles[tid]
    monkeypatch.setattr(main, "detail", fake_detail)
    main._search_cache.clear()
    main._detail_cache.clear()
    return session


def test_t_rss_sirve_novedades_con_fecha_real(monkeypatch):
    published = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    novs = [Novedad(1, "Peli (2020)", published)]
    det = TitleDetail(
        title_id=1,
        title="Peli (2020)",
        year=2020,
        type="Película",
        files=[_file("A" * 32, "Peli.mkv")],
    )
    _setup(monkeypatch, novs, {1: det})

    response = client.get("/api", params={"t": "rss"})

    assert response.status_code == 200
    assert "<item>" in response.text
    expected = formatdate(published.timestamp(), usegmt=True)
    assert f"<pubDate>{expected}</pubDate>" in response.text


def test_recent_movie_omite_series_sin_raspar_detalle(monkeypatch):
    novs = [
        Novedad(1, "Serie (Serie de TV) (2021)", datetime(2026, 1, 2, tzinfo=timezone.utc)),
        Novedad(2, "Peli (2020)", datetime(2026, 1, 1, tzinfo=timezone.utc)),
    ]
    detalles = {
        1: TitleDetail(1, "Serie", 2021, "Serie", [_file("B" * 32, "Serie.mkv")]),
        2: TitleDetail(2, "Peli", 2020, "Película", [_file("A" * 32, "Peli.mkv")]),
    }
    calls: list[int] = []
    _setup(monkeypatch, novs, detalles, calls)

    files = main._do_search("", "movie")

    assert calls == [2]
    assert [f.name for f, _ in files] == ["Peli.mkv"]


def test_recent_tv_prefiltra_por_pista(monkeypatch):
    novs = [
        Novedad(1, "Peli (2020)", datetime(2026, 1, 2, tzinfo=timezone.utc)),
        Novedad(2, "Serie (Temporada 1) (2021)", datetime(2026, 1, 1, tzinfo=timezone.utc)),
    ]
    detalles = {
        1: TitleDetail(1, "Peli", 2020, "Película", [_file("A" * 32, "Peli.mkv")]),
        2: TitleDetail(2, "Serie", 2021, "Serie", [_file("B" * 32, "Serie 1x01.mkv")]),
    }
    calls: list[int] = []
    _setup(monkeypatch, novs, detalles, calls)

    files = main._do_search("", "tv")

    assert calls == [2]
    assert [f.name for f, _ in files] == ["Serie 1x01.mkv"]


def test_recent_limita_titulos(monkeypatch):
    novs = [
        Novedad(i, f"Peli {i} (2020)", datetime(2026, 1, i, tzinfo=timezone.utc))
        for i in range(1, 4)
    ]
    detalles = {
        i: TitleDetail(
            i, f"Peli {i}", 2020, "Película", [_file(str(i) * 32, f"Peli{i}.mkv")]
        )
        for i in range(1, 4)
    }
    calls: list[int] = []
    _setup(monkeypatch, novs, detalles, calls)
    monkeypatch.setattr(main.config, "RSS_MAX_RESULTS", 2, raising=False)

    files = main._do_search("", "movie")

    assert calls == [1, 2]
    assert len(files) == 2


def test_recent_confirma_tipo_con_detalle(monkeypatch):
    """Una serie sin pista en el título no entra en el feed de películas."""
    novs = [
        Novedad(1, "Jujutsu Kaisen (2020)", datetime(2026, 1, 2, tzinfo=timezone.utc)),
        Novedad(2, "Peli (2020)", datetime(2026, 1, 1, tzinfo=timezone.utc)),
    ]
    detalles = {
        1: TitleDetail(1, "Jujutsu", 2020, "Serie", [_file("B" * 32, "Serie.mkv")]),
        2: TitleDetail(2, "Peli", 2020, "Película", [_file("A" * 32, "Peli.mkv")]),
    }
    calls: list[int] = []
    _setup(monkeypatch, novs, detalles, calls)

    files = main._do_search("", "movie")

    assert calls == [1, 2]
    assert [f.name for f, _ in files] == ["Peli.mkv"]


def test_recent_fallback_a_portada_si_falla_atom(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(main, "get_session", lambda: session)

    def fake_novedades(s):
        raise RuntimeError("boom")

    monkeypatch.setattr(main, "novedades", fake_novedades)
    search_calls: list[str] = []

    def fake_search(s, q):
        search_calls.append(q)
        return [SearchResult(title_id=1, title="Peli", year=2020, type="Película")]

    monkeypatch.setattr(main, "search", fake_search)
    monkeypatch.setattr(
        main,
        "detail",
        lambda s, tid: TitleDetail(
            tid, "Peli", 2020, "Película", [_file("A" * 32, "Peli.mkv")]
        ),
    )
    main._search_cache.clear()
    main._detail_cache.clear()

    files = main._do_search("", "movie")

    assert [f.name for f, _ in files] == ["Peli.mkv"]
    assert search_calls == [""]
