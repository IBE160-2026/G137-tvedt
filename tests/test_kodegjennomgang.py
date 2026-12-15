"""Rettingar etter den samla kodegjennomgangen (testresultat/kodegjennomgang.md, K1–K18)."""
from __future__ import annotations

import os
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock

import pytest

from minmat.config import KonfigFeil, hent_settings
from minmat.data.modellar import Brukar, Epost, Kvittering, Vare
from minmat.domene.forbruk_tolking import tolk_med_reglar
from minmat.main import lag_app
from minmat.porter import ForbrukForslag
from minmat.tenester import forbruk, lager
from tests.conftest import lag_innlogga_klient


def _a(okt) -> int:
    return okt.query(Brukar).filter_by(epost="a@test.no").one().id


def _vare(okt, namn, eining, beholdning, grense=0) -> Vare:
    v = lager.finn_eller_opprett(okt, _a(okt), namn=namn, eining=eining)
    lager.juster(okt, v, sett_til_milli=beholdning)
    lager.set_grense(okt, v, grense)
    okt.commit()
    return v


@pytest.mark.parametrize("melding", ["brukte ein bit ost", "brukte ei skive brød", "åt to skiver brød", "brukte 2 skiver brød"])
def test_k1_maaleord_gir_vag_mengd(melding):
    f = tolk_med_reglar(melding, ["Ost", "Brød"])
    assert f is not None and f.mengd_milli is None and f.varenamn in ("ost", "brød")


def test_k1_ein_bit_ost_trekkjer_ikkje_stille(klient_a, okt):
    ost = _vare(okt, "Ost", "kg", 1000)
    html = klient_a.post("/forbruk", data={"tekst": "brukte ein bit ost"}).text
    assert "Stadfest" in html
    okt.refresh(ost)
    assert ost.beholdning_milli == 1000


class _TeljandeKi:
    def __init__(self, svar=None):
        self.kall = 0
        self.svar = svar

    def les_kvittering(self, bilde):  # pragma: no cover
        return []

    def tolk_forbruk(self, tekst, varer):
        self.kall += 1
        return self.svar


def test_k2_reglar_foer_ki_og_tomt_lager_foer_ki(klient_a, okt):
    ki = _TeljandeKi()
    with pytest.raises(Exception):
        forbruk.registrer(okt, _a(okt), "brukte 2 egg", ki, None)  # tomt lager
    assert ki.kall == 0
    _vare(okt, "Egg", "stk", 6000)
    forbruk.registrer(okt, _a(okt), "brukte 2 egg", ki, None)
    assert ki.kall == 0  # regelmønster utan KI (FR-15)
    ki.svar = ForbrukForslag("egg", 1000)
    forbruk.registrer(okt, _a(okt), "fortæra eit egg til frukost", ki, None)
    assert ki.kall == 1  # KI berre når reglane ikkje forstår


def test_k3_usikkert_forslag_blir_rekna_om_til_eininga_til_vara(klient_a, okt):
    _vare(okt, "Ost", "kg", 1000)
    ki = _TeljandeKi(ForbrukForslag("ost", 200_000, "g", sikkerheit=0.4))
    kort = forbruk.registrer(okt, _a(okt), "fortæra ost til kvelds", ki, None)
    assert kort.mengd == "0,2"


def test_k4_eigne_varenamn_med_aeoeaa_blir_ikkje_duplikat(klient_a, okt):
    a = _a(okt)
    assert lager.finn_eller_opprett(okt, a, namn="Ørret", eining="kg").id == lager.finn_eller_opprett(okt, a, namn="ørret", eining="kg").id
    assert lager.finn_eller_opprett(okt, a, namn="ÆRTER", eining="kg").id == lager.finn_eller_opprett(okt, a, namn="ærter", eining="kg").id


def test_k5_ingen_falsk_varsel_naar_grense_og_beholdning_endrast_saman(klient_a, okt):
    v = _vare(okt, "Ris", "kg", 2000, grense=1000)
    # Beholdning 0,8 er lita under gammal grense (1), men ikkje under ny grense (0,5)
    klient_a.post(f"/vare/{v.id}", data={"beholdning": "0,8", "grense": "0,5"})
    assert okt.query(Epost).count() == 0


def test_k6_foreldrelause_filer_eldre_enn_24t_blir_sletta(settings):
    lag_app(settings)
    gammal = settings.uploads_dir / ("ef" * 16 + ".png")
    ny = settings.uploads_dir / ("12" * 16 + ".png")
    for f in (gammal, ny):
        f.write_bytes(b"\x89PNG")
    t = time.time() - 25 * 3600
    os.utime(gammal, (t, t))
    lag_app(settings)
    assert not gammal.exists() and ny.exists()


def test_k7_opplasting_tvingar_ikkje_kamera(klient_a):
    assert "capture=" not in klient_a.get("/skann").text


def test_k9_stadfest_utan_vare_viser_kortet(klient_a, okt):
    _vare(okt, "Lettmjølk", "l", 2000)
    svar = klient_a.post("/forbruk/stadfest", data={"tekst": "brukte 1 l mjølk", "vare_id": "", "mengd": "1"})
    assert svar.status_code == 400 and "Vel ei vare" in svar.text and '"detail":' not in svar.text


@pytest.mark.parametrize("verdi,venta", [(" yes ", True), ("ON", True), ("off", False), ("", False)])
def test_k12_https_only_tolking(tmp_path, verdi, venta):
    assert hent_settings(miljø={"HTTPS_ONLY": verdi}, env_fil=tmp_path / "x").https_only is venta


def test_k12_ukjend_verdi_stoppar_oppstarten(tmp_path):
    with pytest.raises(KonfigFeil):
        hent_settings(miljø={"HTTPS_ONLY": "kanskje"}, env_fil=tmp_path / "x")


def test_k13_siste_fleirpakning_vinn():
    from minmat.domene.kopling import les_storleik
    assert les_storleik("2X MAX 3X100G") == (300, "kg")


def test_k17_inaktiv_knapp_viser_kor_mange_som_treng_svar():
    from pathlib import Path
    mal = Path("minmat/web/templates/kvittering.html").read_text(encoding="utf-8")
    assert '"linje" if n == 1 else "linjer"' in mal and "treng svar</button>" in mal


# --- K18: testhol frå Verification Gap ---------------------------------------

def test_k18_sec2_sesjonskapsel_er_secure_med_https_only(settings):
    for https_only, venta in ((True, True), (False, False)):
        app = lag_app(replace(settings, https_only=https_only))
        from fastapi.testclient import TestClient
        svar = TestClient(app).post("/registrer", data={"epost": f"h{https_only}@test.no", "passord": "Hemmeleg-1234"}, follow_redirects=False)
        assert ("secure" in svar.headers["set-cookie"].lower()) is venta


def test_k18_sec9_nye_ikkje_godkjende_bilete_overlever(settings):
    app = lag_app(settings)
    fil = settings.uploads_dir / ("ab" * 16 + ".jpg")
    fil.write_bytes(b"\xff\xd8\xff")
    with app.state.oktfabrikk() as okt:
        b = Brukar(epost="n@test.no", passord_hash="x")
        okt.add(b)
        okt.flush()
        okt.add(Kvittering(brukar_id=b.id, status="til_godkjenning", bilde_sti=fil.name, sha256="2" * 64,
                           oppretta=datetime.now(timezone.utc) - timedelta(hours=1)))
        okt.commit()
    lag_app(settings)
    assert fil.exists()


def test_k18_sec10_port_465_brukar_smtp_ssl(settings):
    from minmat.adapterar.epost_smtp import SmtpEpostSendar
    s = replace(settings, email_mode="smtp", smtp_host="smtp.test", smtp_port=465, smtp_user="u", smtp_password="p")
    with mock.patch("smtplib.SMTP_SSL") as ssl_smtp, mock.patch("smtplib.SMTP") as vanleg:
        tenar = ssl_smtp.return_value.__enter__.return_value
        SmtpEpostSendar(s).send("a@test.no", "Emne", "Tekst")
    assert "context" in ssl_smtp.call_args.kwargs
    tenar.starttls.assert_not_called()
    tenar.login.assert_called_once()
    tenar.send_message.assert_called_once()
    vanleg.assert_not_called()


# --- Einingsregelen (B2/T2, 2026-12-15) ---------------------------------------------

def test_einingsregel_vektvarer_er_kg_i_katalogen():
    import csv
    rader = {r["id"]: r for r in csv.DictReader(open("data/varekatalog.csv", encoding="utf-8"))}
    for vid in ("grovbrod", "potetgull", "banan", "kaviar", "tacokrydder"):
        assert rader[vid]["eining"] == "kg", vid
    for vid in ("egg", "boller", "sitron", "avokado", "tortilla"):
        assert rader[vid]["eining"] != "kg", vid


def test_einingsregel_aat_1_banan_trekkjer_ikkje_1_kg(klient_a, okt):
    from minmat.data.modellar import Katalogvare
    a = _a(okt)
    if okt.get(Katalogvare, "banan") is None:  # testappen lastar den ekte katalogen
        okt.add(Katalogvare(id="banan", namn="Banan", kategori="Frukt og grønt", eining="kg", pakning_milli=180, alias="BANAN|BANANER"))
        okt.commit()
    v = lager.finn_eller_opprett(okt, a, katalogvare_id="banan")
    lager.juster(okt, v, sett_til_milli=1000)
    okt.commit()
    kort = forbruk.registrer(okt, a, "åt 1 banan", _TeljandeKi(), None)
    assert isinstance(kort, forbruk.Stadfesting) and kort.mengd == "0,18"
    okt.refresh(v)
    assert v.beholdning_milli == 1000  # ingenting trekt før stadfesting



# --- Design 2026-12-15: ikon ----------------------------------------------------------

def test_design_ikon_per_vare_og_kategori():
    from types import SimpleNamespace
    from minmat.web.ikon import STANDARD, ikon, kategori_ikon
    assert ikon(SimpleNamespace(katalogvare_id="egg", kategori="Meieri")) == "🥚"
    assert ikon(SimpleNamespace(katalogvare_id=None, id=7, kategori="Meieri")) == "🥛"  # eiga vare: kategori
    assert ikon("banan") == "🍌" and ikon("finst-ikkje") == STANDARD
    assert kategori_ikon("Snacks og godteri") == "🍿"


def test_design_ikon_paa_lagersida(klient_a, okt):
    _vare(okt, "Ost", "kg", 1000)
    html = klient_a.get("/lager").text
    assert 'class="ikon"' in html and 'aria-hidden="true"' in html



def test_design_sok_i_vareveljaren(klient_a):
    """Søkjefelt i vareveljaren (progressiv forbetring): attributt på select og skriptet lasta."""
    html = klient_a.get("/lager/ny").text
    assert "data-sok=" in html and "/static/js/vareveljar.js" in html
    assert klient_a.get("/static/js/vareveljar.js").status_code == 200
