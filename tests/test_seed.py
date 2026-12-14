"""Story 2.5: demobrukar for sensor (FR-24, B15)."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from minmat.config import Settings
from minmat.data.db import lag_motor, lag_oktfabrikk
from minmat.data.modellar import Brukar, Epost, Forbrukshending, Vare
from minmat.domene.reglar import er_lita
from minmat.main import lag_app
from minmat.tenester import brukarar, lager
from scripts import seed

# Berre nokre av katalog-id-ane finst. Resten skal falle tilbake til eigne varer.
KATALOG = """id,namn,kategori,eining,pakning,alias
lettmjolk,Lettmjølk,Meieri,l,1,LETTMELK
egg,Egg,Meieri,stk,12,EGG
ris,Ris,Tørrvarer,kg,1,RIS
"""


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    katalog = tmp_path / "varekatalog.csv"
    katalog.write_text(KATALOG, encoding="utf-8")
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'seed.db'}",
        secret_key="test-nokkel-som-berre-finst-i-testane",
        secret_key_generert=False,
        uploads_dir=tmp_path / "uploads",
        katalog_fil=katalog,
    )


@pytest.fixture
def okt_fabrikk(settings):
    motor = lag_motor(settings.database_url)
    yield lag_oktfabrikk(motor)
    motor.dispose()


def _demovarer(okt) -> list[Vare]:
    demo = okt.query(Brukar).filter_by(epost=seed.DEMO_EPOST).one()
    return okt.query(Vare).filter_by(brukar_id=demo.id).order_by(Vare.namn).all()


def _tilstand(okt) -> list[tuple]:
    return [(v.namn, v.kategori, v.eining, v.katalogvare_id, v.beholdning_milli, v.grense_milli) for v in _demovarer(okt)]


def test_fr24_demobrukar_med_minst_10_varer(settings, okt_fabrikk):
    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        varer = _demovarer(okt)
        assert len(varer) >= 10
        assert any(not er_lita(v.beholdning_milli, v.grense_milli) and v.beholdning_milli - v.grense_milli <= 500
                   and v.grense_milli > 0 for v in varer), "minst éi vare skal vere like over grensa"
        assert any(er_lita(v.beholdning_milli, v.grense_milli) for v in varer)
        brukarar.logg_inn(okt, seed.DEMO_EPOST, seed.DEMO_PASSORD)


def test_fr24_brukar_katalogvarer_og_fell_tilbake_til_eigne(settings, okt_fabrikk):
    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        etter_namn = {v.namn: v for v in _demovarer(okt)}
        assert etter_namn["Lettmjølk"].katalogvare_id == "lettmjolk"
        assert etter_namn["Egg"].katalogvare_id == "egg"
        pasta = etter_namn["Pasta"]
        assert pasta.katalogvare_id is None and pasta.eining == "kg" and pasta.kategori == "Tørrvarer"


def test_fr24_demobrukaren_kan_logge_inn_og_ser_lageret(settings):
    seed.kjoyr(settings)
    brukarar.nullstill_sperrer()
    k = TestClient(lag_app(settings))
    svar = k.post("/logg-inn", data={"epost": seed.DEMO_EPOST, "passord": seed.DEMO_PASSORD}, follow_redirects=False)
    assert svar.status_code == 303
    html = k.get("/lager").text
    assert "Lettmjølk" in html and "Lite no" in html


def test_b15_ny_koyring_gir_same_tilstand_utan_duplikat(settings, okt_fabrikk):
    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        forste = _tilstand(okt)
        demo = okt.query(Brukar).filter_by(epost=seed.DEMO_EPOST).one()
        demo_id = demo.id
        # Demobrukaren endrar lageret, legg til ei vare og byter passord.
        egg = next(v for v in _demovarer(okt) if v.namn == "Egg")
        lager.juster(okt, egg, sett_til_milli=0)
        okt.add(Forbrukshending(brukar_id=demo_id, vare_id=egg.id, tekst="brukte egg", trekt_milli=3000))
        okt.add(Epost(brukar_id=demo_id, til=seed.DEMO_EPOST, emne="Egg er lita", tekst="..."))
        ekstra = lager.finn_eller_opprett(okt, demo_id, namn="Ekstra", eining="stk")
        lager.juster(okt, ekstra, sett_til_milli=1000)
        demo.passord_hash = "endra"
        okt.commit()

    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        assert _tilstand(okt) == forste
        assert okt.query(Brukar).filter_by(epost=seed.DEMO_EPOST).count() == 1
        assert okt.query(Brukar).filter_by(epost=seed.DEMO_EPOST).one().id == demo_id  # sesjonar peikar rett
        assert okt.query(Forbrukshending).count() == 0 and okt.query(Epost).count() == 0
        brukarar.logg_inn(okt, seed.DEMO_EPOST, seed.DEMO_PASSORD)


def test_b15_rorer_ikkje_andre_brukarar(settings, okt_fabrikk):
    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        andre = brukarar.registrer(okt, "ingrid@test.no", "hemmeleg123")
        egg = lager.finn_eller_opprett(okt, andre.id, katalogvare_id="egg")
        lager.juster(okt, egg, sett_til_milli=7000)
        okt.add(Forbrukshending(brukar_id=andre.id, vare_id=egg.id, tekst="brukte 1 egg", trekt_milli=1000))
        okt.commit()
        andre_id = andre.id
    seed.kjoyr(settings)
    with okt_fabrikk() as okt:
        [vare] = okt.query(Vare).filter_by(brukar_id=andre_id).all()
        assert vare.beholdning_milli == 7000
        assert okt.query(Forbrukshending).filter_by(brukar_id=andre_id).count() == 1
        brukarar.logg_inn(okt, "ingrid@test.no", "hemmeleg123")


def test_fr24_seed_fungerer_utan_katalogfil(settings, tmp_path, okt_fabrikk):
    utan = Settings(**{**settings.__dict__, "katalog_fil": tmp_path / "finst-ikkje.csv"})
    seed.kjoyr(utan)
    with okt_fabrikk() as okt:
        varer = _demovarer(okt)
        assert len(varer) >= 10 and all(v.katalogvare_id is None for v in varer)
