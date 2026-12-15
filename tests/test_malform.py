"""Story 6.6: velje målform (nynorsk/bokmål). Valet ligg i sesjonen, standard er nynorsk."""
from __future__ import annotations

import pytest

from minmat import omsetjing, tekstar
from minmat.domene.forbruk_tolking import tolk_med_reglar
from tests.test_forbruk import beholdning, lag_vare


def byt(klient, malform: str, neste: str = "/lager"):
    return klient.post("/malform", data={"malform": malform, "neste": neste}, follow_redirects=False)


def test_6_6_standard_er_nynorsk(klient, klient_a):
    side = klient.get("/logg-inn").text
    assert '<html lang="nn">' in side
    assert "Har du ikkje konto?" in side
    assert '<strong>Nynorsk</strong>' in side
    lager = klient_a.get("/lager").text
    assert "Lageret er tomt. Skann ei kvittering eller legg til ei vare." in lager


def test_6_6_bokmal_paa_logg_inn_og_lager(klient, klient_a):
    svar = byt(klient, "nb", "/logg-inn")
    assert svar.status_code == 303 and svar.headers["location"] == "/logg-inn"
    side = klient.get("/logg-inn").text
    assert '<html lang="nb">' in side
    assert "Har du ikke konto?" in side and "Opprett konto" in side
    assert '<strong>Bokmål</strong>' in side

    byt(klient_a, "nb")
    lager = klient_a.get("/lager").text
    assert "Lageret er tomt. Skann en kvittering eller legg til en vare." in lager
    assert "Skann ei kvittering" not in lager


def test_6_6_byte_tilbake_til_nynorsk(klient_a):
    byt(klient_a, "nb")
    assert "Skann en kvittering" in klient_a.get("/lager").text
    byt(klient_a, "nn")
    side = klient_a.get("/lager").text
    assert "Skann ei kvittering" in side and "Skann en kvittering" not in side


def test_6_6_ukjend_malform_blir_ignorert(klient_a):
    byt(klient_a, "sv")
    assert "Skann ei kvittering" in klient_a.get("/lager").text


@pytest.mark.parametrize(
    "neste", ["https://vond.example/", "//vond.example/", "/\\vond.example", "vond.example", "", "/lager\r\nX: y"]
)
def test_6_6_ekstern_redirect_blir_avvist(klient_a, neste):
    svar = byt(klient_a, "nb", neste)
    assert svar.status_code == 303
    assert svar.headers["location"] == "/lager"


def test_6_6_intern_redirect_med_query_blir_halden(klient_a):
    svar = byt(klient_a, "nb", "/lager?q=egg")
    assert svar.headers["location"] == "/lager?q=egg"


def test_6_6_brytaren_er_post_ikkje_get(klient_a):
    assert klient_a.get("/malform?malform=nb", follow_redirects=False).status_code == 405
    assert "Skann ei kvittering" in klient_a.get("/lager").text
    side = klient_a.get("/lager").text
    assert '<form class="malform" method="post" action="/malform"' in side


def test_6_6_flash_fraa_tekstar_blir_omsett(klient_a, okt):
    byt(klient_a, "nb")
    vare_id = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    side = klient_a.post("/forbruk", data={"tekst": "jeg brukte 2 egg"}).text
    assert beholdning(okt, vare_id) == 4000
    assert "Egg: 6 → 4 stk" in side
    side = klient_a.post("/forbruk", data={"tekst": "blah blah"}).text
    assert "Vi forstod ikke meldingen." in side


def test_6_6_bokmal_forbruk_uansett_malform(klient_a, okt):
    vare_id = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    klient_a.post("/forbruk", data={"tekst": "jeg brukte 2 egg"})
    assert beholdning(okt, vare_id) == 4000


@pytest.mark.parametrize(
    "tekst, namn, null",
    [
        ("jeg brukte 2 egg", "egg", False),
        ("spiste opp egget", "egget", True),
        ("brukte 3 dl melk", "melk", False),
        ("drakk opp melka", "melka", True),
        ("melka er tomt", "melka", True),
        ("jeg er tom for melk", "melk", True),
        ("melka gikk tom", "melka", True),
    ],
)
def test_6_6_bokmalsord_i_tolkinga(tekst, namn, null):
    forslag = tolk_med_reglar(tekst, [])
    assert forslag is not None
    assert forslag.varenamn == namn
    assert forslag.sett_til_null is null


def test_6_6_omsetjing_av_formaterte_meldingar():
    melding = tekstar.FORBRUK_LITA.format(namn="Mjølk", mengd="0,5 l")
    assert omsetjing.t(melding, "nb") == "Mjølk er lav: 0,5 l igjen."
    assert omsetjing.t(melding, "nn") == melding
    assert omsetjing.t("Ein tekst som ikkje finst", "nb") == "Ein tekst som ikkje finst"


def test_6_6_alle_tekstar_har_bokmal():
    for namn in dir(tekstar):
        verdi = getattr(tekstar, namn)
        if namn.isupper() and isinstance(verdi, str) and namn not in ("VARSEL_EMNE", "VARSEL_TEKST"):
            assert verdi in omsetjing.ORDBOK, namn



def test_malform_overlever_innlogging(klient):
    """Retting etter samanslåing: valet blir verande etter at sesjonen er tømd ved innlogging."""
    from tests.conftest import PASSORD
    klient.post("/registrer", data={"epost": "m@test.no", "passord": PASSORD})
    klient.post("/logg-ut")
    klient.post("/malform", data={"malform": "nb"})
    klient.post("/logg-inn", data={"epost": "m@test.no", "passord": PASSORD})
    assert 'lang="nb"' in klient.get("/lager").text
