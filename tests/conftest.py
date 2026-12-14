"""Felles testoppsett: ny SQLite-fil per test, testmodus, to brukarar (F8-fixture)."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from minmat import klokke
from minmat.config import Settings
from minmat.main import lag_app
from minmat.tenester import brukarar

PASSORD = "hemmeleg123"


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        secret_key="test-nokkel-som-berre-finst-i-testane",
        secret_key_generert=False,
        uploads_dir=tmp_path / "uploads",
    )


@pytest.fixture
def app(settings):
    brukarar.nullstill_sperrer()
    klokke.set_tid(None)
    yield lag_app(settings)
    klokke.set_tid(None)


@pytest.fixture
def klient(app) -> TestClient:
    return TestClient(app)


@pytest.fixture
def okt(app):
    with app.state.oktfabrikk() as o:
        yield o


def lag_innlogga_klient(app, epost: str) -> TestClient:
    k = TestClient(app)
    svar = k.post("/registrer", data={"epost": epost, "passord": PASSORD}, follow_redirects=False)
    assert svar.status_code == 303, svar.text
    return k


@pytest.fixture
def klient_a(app) -> TestClient:
    return lag_innlogga_klient(app, "a@test.no")


@pytest.fixture
def klient_b(app) -> TestClient:
    return lag_innlogga_klient(app, "b@test.no")


def forvent_isolert(klient_a: TestClient, metode: str, url: str, **kwargs) -> None:
    """F8/AD-5: brukar A prøver data som høyrer til B, og skal få 404.

    Obligatorisk for alle nye ruter med brukardata (sjå tests/README.md).
    """
    svar = klient_a.request(metode, url, follow_redirects=False, **kwargs)
    assert svar.status_code == 404, f"{metode} {url} gav {svar.status_code}, venta 404 (F8)"
