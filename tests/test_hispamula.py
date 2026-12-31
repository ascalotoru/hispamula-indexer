from datetime import datetime, timezone

from app.hispamula import looks_like_tv, novedades

from tests.conftest import FakeSession


def test_novedades_extrae_entradas(read_fixture):
    session = FakeSession(page=read_fixture("atom.xml"))
    entradas = novedades(session)
    assert [n.title_id for n in entradas] == [40645, 40899, 40896, 41511, 5444]
    assert entradas[0].title == "Tierra de mafiosos (Serie de TV) (2025)"
    assert entradas[0].published == datetime(
        2026, 10, 12, 17, 57, 55, tzinfo=timezone.utc
    )


def test_looks_like_tv():
    assert looks_like_tv("El show de los Teleñecos (Serie de TV) (1976)")
    assert looks_like_tv("Jujutsu Kaisen (Temporada 1, 2 y 3) (2020)")
    assert looks_like_tv("Outlander (Collection) (Serie de TV) (2014)")
    assert not looks_like_tv("The Carpenter's Son (2025)")
