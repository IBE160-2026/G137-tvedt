"""Epic 4: varsling, testinnboks og SMTP (story 4.1–4.3)."""
from __future__ import annotations

import logging
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from minmat.adapterar import epost_smtp
from minmat.adapterar.epost_log import LoggEpostSendar
from minmat.adapterar.epost_smtp import SmtpEpostSendar
from minmat.avhengigheiter import hent_sendar
from minmat.config import Settings
from minmat.data.modellar import Epost, Vare
from minmat.tenester import lager, varsling
from tests.conftest import forvent_isolert
from tests.test_forbruk import beholdning, brukar_id, lag_vare, send


def epostar(okt) -> list[Epost]:
    okt.expire_all()
    return list(okt.scalars(select(Epost).order_by(Epost.id)))


def vare(okt, vare_id: int) -> Vare:
    okt.expire_all()
    return okt.get(Vare, vare_id)


class Feilande:
    def send(self, til, emne, tekst):
        raise ConnectionError("SMTP er nede")


class Opptakar:
    def __init__(self):
        self.sendt = []

    def send(self, til, emne, tekst):
        self.sendt.append((til, emne, tekst))


# --- Story 4.1 ------------------------------------------------------------------

def test_f4_eitt_varsel_naar_vara_blir_lita(klient_a, okt):
    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    send(klient_a, "brukte 1 l lettmjølk")
    [e] = epostar(okt)
    assert e.til == "a@test.no" and "Lettmjølk" in e.emne
    assert "Lettmjølk" in e.tekst and "0,5 l att" in e.tekst and "http://127.0.0.1:8000/lager" in e.tekst
    assert vare(okt, mjolk).varsel_sendt is True
    assert "Lettmjølk er lita: 0,5 l att. Varsel er sendt." in klient_a.get("/forbruk").text


def test_f5_ingen_ny_epost_naar_vara_alt_er_varsla(klient_a, okt):
    lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    send(klient_a, "brukte 1 l lettmjølk")
    send(klient_a, "brukte 2 dl lettmjølk")
    assert len(epostar(okt)) == 1


def test_fr20_nytt_varsel_etter_paafylling(klient_a, okt):
    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    send(klient_a, "brukte 1 l lettmjølk")
    v = vare(okt, mjolk)
    lager.juster(okt, v, delta_milli=2000, sendar=LoggEpostSendar(okt))
    okt.commit()
    assert vare(okt, mjolk).varsel_sendt is False
    send(klient_a, "brukte 2 l lettmjølk")
    assert len(epostar(okt)) == 2


def test_fr18_angring_over_grensa_nullstiller_varselet(klient_a, okt):
    from minmat.data.modellar import Forbrukshending

    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    send(klient_a, "brukte 1 l lettmjølk")
    hending = okt.scalar(select(Forbrukshending))
    klient_a.post(f"/forbruk/angre/{hending.id}")
    assert vare(okt, mjolk).varsel_sendt is False


def test_b5_lik_grensa_er_lita(klient_a, okt):
    lag_vare(okt, "a@test.no", "Egg", "stk", 6000, grense_milli=4000)
    send(klient_a, "brukte 2 egg")
    assert len(epostar(okt)) == 1


def test_b5_grense_0_varslar_naar_vara_blir_0(klient_a, okt):
    lag_vare(okt, "a@test.no", "Egg", "stk", 2000, grense_milli=0)
    send(klient_a, "brukte 1 egg")
    assert epostar(okt) == []
    send(klient_a, "brukte 1 egg")
    assert len(epostar(okt)) == 1


def test_ad2_endra_grense_gir_same_varsel(okt, klient_a):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 3000)
    lager.set_grense(okt, vare(okt, egg), 3000, sendar=LoggEpostSendar(okt))
    okt.commit()
    assert len(epostar(okt)) == 1 and vare(okt, egg).varsel_sendt is True


def test_ad3_utan_sendar_blir_varsel_sendt_verande_false(okt, klient_a):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 3000)
    lager.juster(okt, vare(okt, egg), sett_til_milli=0, sendar=None)
    assert vare(okt, egg).varsel_sendt is False


def test_s7_linjeskift_blir_fjerna_fraa_emnet(okt, klient_a):
    egg = lag_vare(okt, "a@test.no", "Egg\r\nBcc: angripar@x.no", "stk", 3000)
    opptakar = Opptakar()
    lager.juster(okt, vare(okt, egg), sett_til_milli=0, sendar=opptakar)
    [(_, emne, _)] = opptakar.sendt
    assert "\r" not in emne and "\n" not in emne
    melding = SmtpEpostSendar(Settings(smtp_host="smtp.test")).lag_melding("a@test.no", "Hei\r\nBcc: x@y.no", "tekst")
    assert melding["Subject"] == "Hei Bcc: x@y.no" and melding["Bcc"] is None


def test_ad6_epostsendar_vald_ut_fraa_email_mode(okt):
    def req(s):
        return SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=s)))

    assert isinstance(hent_sendar(req(Settings()), okt), LoggEpostSendar)
    assert isinstance(hent_sendar(req(Settings(email_mode="smtp", smtp_host="x")), okt), SmtpEpostSendar)


# --- Story 4.2: testinnboks --------------------------------------------------------

def test_fr23_innboks_viser_mottakar_emne_tekst_og_tid(klient_a, okt, caplog):
    lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    with caplog.at_level(logging.INFO):
        send(klient_a, "brukte 1 l lettmjølk")
    assert any("[e-post:log]" in r.getMessage() and r.levelno == logging.INFO for r in caplog.records)
    html = klient_a.get("/innboks").text
    assert "a@test.no" in html and "MinMat: Lettmjølk er lita" in html and "0,5 l att" in html
    assert " kl. " in html  # tidspunkt


def test_ux_dr11_tom_innboks(klient_a):
    assert "Ingen varsel enno." in klient_a.get("/innboks").text


def test_f8_innboks_viser_berre_eigne_epostar(klient_a, klient_b, okt):
    lag_vare(okt, "b@test.no", "Hemmelegmjølk", "l", 1500, grense_milli=500)
    send(klient_b, "brukte 1 l hemmelegmjølk")
    [e] = epostar(okt)
    assert "Hemmelegmjølk" not in klient_a.get("/innboks").text
    forvent_isolert(klient_a, "GET", f"/innboks/{e.id}")
    svar = klient_b.get(f"/innboks/{e.id}")
    assert svar.status_code == 200 and "Hemmelegmjølk" in svar.text


def test_4_2_innboks_krev_innlogging(klient):
    svar = klient.get("/innboks", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/logg-inn"


# --- Story 4.3: SMTP og feil ved sending ---------------------------------------------

class FalskSmtp:
    oppretta: list["FalskSmtp"] = []

    def __init__(self, host, port, timeout=None):
        self.host, self.port, self.timeout = host, port, timeout
        self.meldingar, self.tls, self.innlogga = [], False, None
        FalskSmtp.oppretta.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def ehlo(self):
        pass

    def has_extn(self, namn):
        return namn == "starttls"

    def starttls(self, context=None):
        self.tls = True

    def login(self, brukar, passord):
        self.innlogga = (brukar, passord)

    def send_message(self, melding):
        self.meldingar.append(melding)


def test_4_3_smtp_sender_med_smtplib(monkeypatch):
    FalskSmtp.oppretta = []
    monkeypatch.setattr(epost_smtp.smtplib, "SMTP", FalskSmtp)
    s = Settings(email_mode="smtp", smtp_host="smtp.test", smtp_port=2525, smtp_user="u", smtp_password="p", smtp_from="minmat@test.no")
    SmtpEpostSendar(s).send("a@test.no", "MinMat: Egg er lita", "Egg er lita: 0 stk att.")
    [smtp] = FalskSmtp.oppretta
    assert (smtp.host, smtp.port) == ("smtp.test", 2525) and smtp.tls and smtp.innlogga == ("u", "p")
    [m] = smtp.meldingar
    assert m["To"] == "a@test.no" and m["From"] == "minmat@test.no" and m["Subject"] == "MinMat: Egg er lita"
    assert "Egg er lita: 0 stk att." in m.get_content()


def test_4_3_smtp_lenkje_brukar_base_url(monkeypatch, okt, klient_a):
    FalskSmtp.oppretta = []
    monkeypatch.setattr(epost_smtp.smtplib, "SMTP", FalskSmtp)
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 3000)
    s = Settings(email_mode="smtp", smtp_host="smtp.test", base_url="https://minmat.test/")
    lager.juster(okt, vare(okt, egg), sett_til_milli=0, sendar=SmtpEpostSendar(s))
    [m] = FalskSmtp.oppretta[0].meldingar
    assert "https://minmat.test/lager" in m.get_content()


def test_fr21_feil_ved_sending_stoppar_ikkje_endringa(app, klient_a, okt, caplog):
    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500, grense_milli=500)
    app.dependency_overrides[hent_sendar] = lambda: Feilande()
    try:
        with caplog.at_level(logging.ERROR):
            svar = send(klient_a, "brukte 1 l lettmjølk")
    finally:
        app.dependency_overrides.clear()
    assert svar.status_code == 303
    assert beholdning(okt, mjolk) == 500
    v = vare(okt, mjolk)
    assert v.varsel_sendt is False and v.beholdning_milli <= v.grense_milli  # markert lita
    assert any("Klarte ikkje å sende varsel" in r.getMessage() for r in caplog.records)
    assert epostar(okt) == []


def test_fr21_smtp_feil_blir_logga(monkeypatch, okt, klient_a, caplog):
    class NedeSmtp(FalskSmtp):
        def send_message(self, melding):
            raise OSError("tilkoplinga feila")

    monkeypatch.setattr(epost_smtp.smtplib, "SMTP", NedeSmtp)
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 3000)
    with caplog.at_level(logging.ERROR):
        lager.juster(okt, vare(okt, egg), sett_til_milli=0, sendar=SmtpEpostSendar(Settings(smtp_host="smtp.test")))
    okt.commit()
    v = vare(okt, egg)
    assert v.beholdning_milli == 0 and v.varsel_sendt is False
    assert any("Klarte ikkje å sende varsel" in r.getMessage() for r in caplog.records)


def test_ad3_lag_varsel_har_namn_mengd_og_lenkje(okt, klient_a):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 2000)
    emne, tekst = varsling.lag_varsel(vare(okt, egg), "http://x/lager")
    assert emne == "MinMat: Egg er lita" and "Egg er lita: 2 stk att." in tekst and "http://x/lager" in tekst
    assert brukar_id(okt, "a@test.no") is not None
