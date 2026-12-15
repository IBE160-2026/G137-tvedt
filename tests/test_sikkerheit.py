"""Rettingar etter sikkerheitsgjennomgangen (story 6.2, testresultat/sikkerheit.md)."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock

import pytest
from fastapi.testclient import TestClient

from minmat import klokke
from minmat.config import hent_settings
from minmat.data.modellar import Brukar, Kvittering
from minmat.domene.feil import DomeneFeil
from minmat.domene.mengd import les_mengd
from minmat.main import lag_app
from tests.conftest import PASSORD


@pytest.mark.parametrize("passord", ["12345678", "password", "demo1234", "aaaaaaaa", "abababab"])
def test_sec1_svake_passord_blir_avviste(klient, passord):
    svar = klient.post("/registrer", data={"epost": "svak@test.no", "passord": passord})
    assert svar.status_code == 400 and "for vanleg" in svar.text


def test_sec1_demopassordet_er_ikkje_svakt():
    from minmat.tenester.brukarar import er_svakt
    from scripts import seed
    assert not er_svakt(seed.DEMO_PASSORD, seed.DEMO_EPOST)  # følgjer same regel som registreringa


def test_sec2_https_only_kan_slaast_paa(tmp_path):
    assert hent_settings(miljø={"HTTPS_ONLY": "true"}, env_fil=tmp_path / "x").https_only is True
    assert hent_settings(miljø={}, env_fil=tmp_path / "x").https_only is False


def test_sec3_post_fraa_framandt_opphav_blir_avvist(klient_a):
    svar = klient_a.post("/forbruk", data={"tekst": "brukte 1 egg"}, headers={"Origin": "http://vond.example"})
    assert svar.status_code == 403
    svar = klient_a.post("/logg-ut", headers={"Referer": "http://127.0.0.1:9999/side"})
    assert svar.status_code == 403


def test_sec3_post_fraa_same_opphav_er_lov(klient_a):
    svar = klient_a.post("/logg-ut", headers={"Origin": "http://testserver"}, follow_redirects=False)
    assert svar.status_code == 303


def test_sec6_store_tal_gir_ikkje_500(klient_a):
    assert klient_a.get("/vare/99999999999999999999999").status_code in (404, 422)
    with pytest.raises(DomeneFeil):
        les_mengd("9" * 5000)


def test_sec7_tryggleikshovud(klient):
    h = klient.get("/logg-inn").headers
    assert "frame-ancestors 'none'" in h["content-security-policy"]
    assert h["x-frame-options"] == "DENY" and h["x-content-type-options"] == "nosniff"


def test_sec9_gamle_ikkje_godkjende_bilete_blir_sletta(settings):
    app = lag_app(settings)
    fil = settings.uploads_dir / ("cd" * 16 + ".jpg")
    fil.write_bytes(b"\xff\xd8\xff")
    with app.state.oktfabrikk() as okt:
        b = Brukar(epost="g@test.no", passord_hash="x")
        okt.add(b)
        okt.flush()
        okt.add(Kvittering(brukar_id=b.id, status="til_godkjenning", bilde_sti=fil.name, sha256="1" * 64,
                           oppretta=datetime.now(timezone.utc) - timedelta(hours=25)))
        okt.commit()
    lag_app(settings)
    assert not fil.exists()


def test_sec10_smtp_utan_starttls_sender_ikkje(settings):
    from minmat.adapterar.epost_smtp import SmtpEpostSendar
    s = replace(settings, email_mode="smtp", smtp_host="smtp.test", smtp_port=587, smtp_user="u", smtp_password="p")
    with mock.patch("smtplib.SMTP") as smtp:
        tenar = smtp.return_value.__enter__.return_value
        tenar.has_extn.return_value = False
        with pytest.raises(RuntimeError, match="STARTTLS"):
            SmtpEpostSendar(s).send("a@test.no", "Emne", "Tekst")
        tenar.login.assert_not_called()


def test_sec11_for_stor_opplasting_blir_avvist_foer_lesing(klient_a):
    svar = klient_a.post("/skann", content=b"x", headers={"Content-Length": str(20 * 1024 * 1024),
                                                          "Content-Type": "multipart/form-data; boundary=x"})
    assert svar.status_code == 413



# --- Etter stadfestinga til sikkerheitsagenten ------------------------------------

@pytest.mark.parametrize("passord,epost", [("qwerty12", "x@test.no"), ("passord2026", "x@test.no"),
                                           ("sommar2025!", "x@test.no"), ("ingrid-hemmeleg", "ingrid@test.no")])
def test_sec1_fleire_svake_passord_blir_avviste(passord, epost):
    from minmat.tenester.brukarar import er_svakt
    assert er_svakt(passord, epost)


def test_sec1_sterke_passord_blir_godtekne():
    from minmat.tenester.brukarar import er_svakt
    assert not er_svakt("Grøn-ost-på-tur-7", "ingrid@test.no")


def test_sec7_hovud_ogsaa_paa_403_og_413(klient_a):
    svar = klient_a.post("/logg-ut", headers={"Origin": "http://vond.example"})
    assert svar.status_code == 403 and svar.headers["x-frame-options"] == "DENY"
    svar = klient_a.post("/skann", content=b"x", headers={"Content-Length": str(20 * 1024 * 1024),
                                                          "Content-Type": "multipart/form-data; boundary=x"})
    assert svar.status_code == 413 and "content-security-policy" in svar.headers
