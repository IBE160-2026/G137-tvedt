"""Story 1.1–1.3: køyrbar app, innlogging, tom lagerside og isolasjon."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from itsdangerous import TimestampSigner
from fastapi.testclient import TestClient

from minmat import klokke
from minmat.config import KonfigFeil, hent_settings
from minmat.domene.feil import DomeneFeil
from minmat.domene.mengd import formater_mengd, les_mengd
from minmat.tenester import lager
from tests.conftest import PASSORD


# --- Story 1.1 ---------------------------------------------------------------

def test_fr22_standard_er_testmodus(tmp_path):
    s = hent_settings(miljø={}, env_fil=tmp_path / "finst-ikkje")
    assert (s.ai_mode, s.email_mode, s.database_url) == ("mock", "log", "sqlite:///minmat.db")


def test_ad11_live_utan_nokkel_stoppar_oppstarten(tmp_path):
    with pytest.raises(KonfigFeil, match="GEMINI_API_KEY"):
        hent_settings(miljø={"AI_MODE": "live"}, env_fil=tmp_path / "x")


def test_s1_ingen_fast_standardnokkel(tmp_path):
    a = hent_settings(miljø={}, env_fil=tmp_path / "x")
    b = hent_settings(miljø={}, env_fil=tmp_path / "x")
    assert a.secret_key != b.secret_key and len(a.secret_key) >= 40


def test_s1_kapsel_signert_med_anna_nokkel_blir_avvist(app):
    import base64, json
    data = base64.b64encode(json.dumps({"brukar_id": 1}).encode())
    falsk = TimestampSigner("ein-kjend-nokkel").sign(data).decode()
    k = TestClient(app, cookies={"minmat_sesjon": falsk})
    svar = k.get("/lager", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/logg-inn"


def test_1_1_grunnmal_har_meny_for_mobil_og_pc(klient_a):
    html = klient_a.get("/lager").text
    assert 'class="botnmeny"' in html and 'class="toppmeny"' in html
    for namn in ("Lager", "Skann", "Forbruk", "Innboks"):
        assert namn in html


def test_ad10_fargar_berre_i_tokens_css():
    import re
    from pathlib import Path
    css = Path("minmat/web/static/css/app.css").read_text(encoding="utf-8")
    assert not re.search(r"#[0-9a-fA-F]{3,6}\b", css)
    assert not re.search(r"\b(rgba?|hsla?)\(", css), "fargar skal liggje i tokens.css (AD-10)"


def test_m7_uploads_blir_oppretta(settings, app):
    assert settings.uploads_dir.is_dir()


def test_s9_sqlite_wal_og_busy_timeout(app):
    with app.state.motor.connect() as tilkopling:
        assert tilkopling.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"
        assert tilkopling.exec_driver_sql("PRAGMA busy_timeout").scalar() >= 5000


def test_1_1_plasshaldar_for_sider_som_ikkje_finst(app, klient_a):
    # Epic 2–5 byter ut alle plasshaldarane, så testen lagar si eiga rute (endra av agent C).
    from fastapi import Depends

    from minmat.avhengigheiter import krev_brukar
    from minmat.web.felles import plasshaldar

    def _plass(request, brukar=Depends(krev_brukar)):
        return plasshaldar(request, brukar, "lager")

    from fastapi import Request

    _plass.__annotations__ = {"request": Request}
    app.get("/test-plasshaldar")(_plass)

    svar = klient_a.get("/test-plasshaldar")
    assert svar.status_code == 200 and "Denne delen kjem snart." in svar.text


# --- Story 1.2 ---------------------------------------------------------------

def test_fr1_registrering_hashar_passord_og_loggar_inn(klient, okt):
    svar = klient.post("/registrer", data={"epost": "ingrid@test.no", "passord": PASSORD}, follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/lager"
    from minmat.data.modellar import Brukar
    brukar = okt.query(Brukar).one()
    assert brukar.passord_hash != PASSORD and brukar.passord_hash.startswith("$2")
    assert "Velkomen" in klient.get("/lager").text


def test_fr1_duplikat_og_kort_passord_blir_avvist(klient):
    klient.post("/registrer", data={"epost": "x@test.no", "passord": PASSORD})
    k2 = TestClient(klient.app)
    svar = k2.post("/registrer", data={"epost": "x@test.no", "passord": PASSORD})
    assert svar.status_code == 400 and "alt ein konto" in svar.text and 'value="x@test.no"' in svar.text
    svar = k2.post("/registrer", data={"epost": "y@test.no", "passord": "kort"})
    assert svar.status_code == 400 and "minst 8 teikn" in svar.text


def test_b12_epost_blir_normalisert(klient):
    klient.post("/registrer", data={"epost": " Ingrid@X.no ", "passord": PASSORD})
    k2 = TestClient(klient.app)
    svar = k2.post("/registrer", data={"epost": "ingrid@x.no", "passord": PASSORD})
    assert svar.status_code == 400
    svar = k2.post("/logg-inn", data={"epost": "INGRID@x.NO", "passord": PASSORD}, follow_redirects=False)
    assert svar.status_code == 303


def test_fr1_feil_passord_gir_generell_melding(klient):
    klient.post("/registrer", data={"epost": "z@test.no", "passord": PASSORD})
    k2 = TestClient(klient.app)
    for epost in ("z@test.no", "finst.ikkje@test.no"):
        svar = k2.post("/logg-inn", data={"epost": epost, "passord": "feilfeilfeil"})
        assert svar.status_code == 400 and "Feil e-post eller passord." in svar.text


def test_s2_sperre_etter_5_feil_innan_5_minutt(klient):
    klient.post("/registrer", data={"epost": "s@test.no", "passord": PASSORD})
    k2 = TestClient(klient.app)
    start = datetime(2026, 12, 15, 1, 0, tzinfo=timezone.utc)
    klokke.set_tid(start)
    for _ in range(5):
        k2.post("/logg-inn", data={"epost": "s@test.no", "passord": "feilfeilfeil"})
    svar = k2.post("/logg-inn", data={"epost": "s@test.no", "passord": PASSORD})
    assert "For mange forsøk" in svar.text
    klokke.set_tid(start + timedelta(minutes=5, seconds=1))
    svar = k2.post("/logg-inn", data={"epost": "s@test.no", "passord": PASSORD}, follow_redirects=False)
    assert svar.status_code == 303


def test_s8_passord_over_72_byte_gir_melding_ikkje_500(klient):
    svar = klient.post("/registrer", data={"epost": "l@test.no", "passord": "æ" * 37})  # 74 byte
    assert svar.status_code == 400 and "for langt" in svar.text
    svar = klient.post("/logg-inn", data={"epost": "l@test.no", "passord": "a" * 73})
    assert svar.status_code == 400


def test_1_2_logg_ut_er_post_og_tommer_sesjonen(klient_a):
    assert klient_a.get("/logg-ut").status_code == 405  # S3: ingen GET som endrar
    klient_a.post("/logg-ut")
    assert klient_a.get("/lager", follow_redirects=False).headers["location"] == "/logg-inn"


def test_ad9_sesjonskapsel_samesite_lax(klient):
    svar = klient.post("/registrer", data={"epost": "c@test.no", "passord": PASSORD}, follow_redirects=False)
    assert "samesite=lax" in svar.headers["set-cookie"].lower()


# --- Story 1.3 ---------------------------------------------------------------

def test_1_3_tomt_lager(klient_a):
    assert "Lageret er tomt. Skann ei kvittering eller legg til ei vare." in klient_a.get("/lager").text


def test_1_3_lager_krev_innlogging(klient):
    svar = klient.get("/lager", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/logg-inn"


def test_f8_lager_viser_berre_eigne_varer(app, klient_a, klient_b, okt):
    from minmat.data.modellar import Brukar
    b = okt.query(Brukar).filter_by(epost="b@test.no").one()
    vare = lager.finn_eller_opprett(okt, b.id, namn="Hemmeleg ost", eining="kg")
    lager.juster(okt, vare, sett_til_milli=1000)
    okt.commit()
    assert "Hemmeleg ost" not in klient_a.get("/lager").text
    assert "Hemmeleg ost" in klient_b.get("/lager").text


# --- Grunnmur: mengd og lager.juster (AD-2, AD-4) ------------------------------

@pytest.mark.parametrize("tekst,venta", [("0,5", 500), ("0.5", 500), ("2", 2000), ("1,25", 1250), ("0,632", 632)])
def test_b1_mengd_godtek_komma_og_punktum(tekst, venta):
    assert les_mengd(tekst) == venta


@pytest.mark.parametrize("tekst", ["-1", "1,2345", "abc", "", "100001"])
def test_b1_b2_ugyldige_mengder_blir_avviste(tekst):
    with pytest.raises(DomeneFeil):
        les_mengd(tekst)


def test_ad4_formatering():
    assert formater_mengd(1500, "l") == "1,5 l" and formater_mengd(12000, "stk") == "12 stk"


def test_ad2_juster_klemmer_til_null_og_returnerer_faktisk_endring(okt, klient_a):
    from minmat.data.modellar import Brukar
    a = okt.query(Brukar).one()
    egg = lager.finn_eller_opprett(okt, a.id, namn="Egg", eining="stk")
    lager.juster(okt, egg, sett_til_milli=4000)
    assert lager.juster(okt, egg, delta_milli=-10000) == -4000
    assert egg.beholdning_milli == 0


def test_ad2_finn_eller_opprett_lagar_ikkje_duplikat(okt, klient_a):
    from minmat.data.modellar import Brukar
    a = okt.query(Brukar).one()
    v1 = lager.finn_eller_opprett(okt, a.id, namn="Ost", eining="kg")
    v2 = lager.finn_eller_opprett(okt, a.id, namn="ost", eining="kg")
    assert v1.id == v2.id
