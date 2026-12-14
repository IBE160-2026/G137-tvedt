"""Skøytene mellom agent A, B og grunnmuren (integrasjonsrettingane R2–R4 og FR-19)."""
from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from minmat.data.modellar import Brukar, Epost, Vare
from minmat.main import lag_app
from minmat.tenester import lager
from tests.conftest import lag_innlogga_klient


def _brukar(okt, epost="a@test.no") -> Brukar:
    return okt.query(Brukar).filter_by(epost=epost).one()


def _lag_vare(okt, namn, eining, beholdning, grense=0) -> Vare:
    v = lager.finn_eller_opprett(okt, _brukar(okt).id, namn=namn, eining=eining)
    lager.juster(okt, v, sett_til_milli=beholdning)
    lager.set_grense(okt, v, grense)
    okt.commit()
    return v


def test_fr19_grense_endra_paa_varesida_gir_eitt_varsel_i_innboks(klient_a, okt):
    """Vare-sida (agent A) → varsling (agent B) → innboks (agent B)."""
    v = _lag_vare(okt, "Ris", "kg", 500)
    svar = klient_a.post(f"/vare/{v.id}", data={"beholdning": "0,5", "grense": "1"}, follow_redirects=False)
    assert svar.status_code == 303
    assert okt.query(Epost).count() == 1
    innboks = klient_a.get("/innboks").text
    assert "Ris" in innboks
    klient_a.post(f"/vare/{v.id}", data={"beholdning": "0,4", "grense": "1"})
    assert okt.query(Epost).count() == 1  # F5 også via Vare-sida


def test_fr19_manuell_endring_paa_varesida_gir_varsel(klient_a, okt):
    v = _lag_vare(okt, "Pasta", "kg", 2000, grense=500)
    klient_a.post(f"/vare/{v.id}", data={"beholdning": "0,5", "grense": "0,5"})
    assert okt.query(Epost).count() == 1


def test_ad2_namn_med_jokerteikn_lagar_ny_vare(klient_a, okt):
    a = _brukar(okt).id
    ris = lager.finn_eller_opprett(okt, a, namn="Ris", eining="kg")
    rar = lager.finn_eller_opprett(okt, a, namn="R_s", eining="kg")
    prosent = lager.finn_eller_opprett(okt, a, namn="%", eining="kg")
    assert len({ris.id, rar.id, prosent.id}) == 3


def test_r4_varsellenkja_folgjer_base_url(settings):
    app = lag_app(replace(settings, base_url="http://minmat.test:9000"))
    klient = lag_innlogga_klient(app, "a@test.no")
    with app.state.oktfabrikk() as okt:
        _lag_vare(okt, "Lettmjølk", "l", 1500, grense=500)
    klient.post("/forbruk", data={"tekst": "brukte 1 l lettmjølk"})
    with app.state.oktfabrikk() as okt:
        [e] = okt.query(Epost).all()
    assert "http://minmat.test:9000/lager" in e.tekst


def test_ux_dr8_siste_forbruk_paa_lagersida(klient_a, okt):
    _lag_vare(okt, "Egg", "stk", 6000)
    klient_a.post("/forbruk", data={"tekst": "brukte 2 egg"})
    html = klient_a.get("/lager").text
    assert "Siste forbruk" in html and "brukte 2 egg" in html
