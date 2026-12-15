"""Epic 3: forbruk med vanlege ord (story 3.1–3.4)."""
from __future__ import annotations

import pytest
from sqlalchemy import select

from minmat.data.modellar import Brukar, Epost, Forbrukshending, Vare
from minmat.domene.feil import DomeneFeil
from minmat.domene.forbruk_tolking import finn_kandidatar, til_basiseining, tolk_med_reglar
from minmat.porter import ForbrukForslag
from minmat.tenester import forbruk, lager
from tests.conftest import forvent_isolert


# --- Hjelparar ------------------------------------------------------------------

def brukar_id(okt, epost: str) -> int:
    return okt.scalar(select(Brukar.id).where(Brukar.epost == epost))


def lag_vare(okt, epost, namn, eining, mengd_milli, *, grense_milli=0, kategori="Anna", varsel_sendt=None) -> int:
    vare = lager.finn_eller_opprett(okt, brukar_id(okt, epost), namn=namn, eining=eining)
    vare.kategori = kategori
    lager.juster(okt, vare, sett_til_milli=mengd_milli)
    lager.set_grense(okt, vare, grense_milli)
    if varsel_sendt is not None:
        vare.varsel_sendt = varsel_sendt  # testoppsett: vara er alt varsla
    okt.commit()
    return vare.id


def beholdning(okt, vare_id: int) -> int:
    okt.expire_all()
    return okt.get(Vare, vare_id).beholdning_milli


def hendingar(okt, vare_id: int | None = None) -> list[Forbrukshending]:
    okt.expire_all()
    q = select(Forbrukshending)
    if vare_id is not None:
        q = q.where(Forbrukshending.vare_id == vare_id)
    return list(okt.scalars(q.order_by(Forbrukshending.id)))


def send(klient, tekst: str):
    return klient.post("/forbruk", data={"tekst": tekst}, follow_redirects=False)


# --- Story 3.1: tolking (rein funksjon) -------------------------------------------

@pytest.mark.parametrize(
    "tekst, namn, milli, eining",
    [
        ("brukte 2 egg", "egg", 2000, None),
        ("Åt 3 egg.", "egg", 3000, None),
        ("brukte 0,5 l lettmjølk", "lettmjølk", 500, "l"),
        ("brukte 200 g ost", "ost", 200_000, "g"),
        ("brukte 200g ost", "ost", 200_000, "g"),
        ("brukte 3 dl mjølk", "mjølk", 3000, "dl"),
        ("åt eitt egg", "egg", 1000, None),
    ],
)
def test_fr15_monster_brukte_og_aat_blir_tolka_med_reglar(tekst, namn, milli, eining):
    forslag = tolk_med_reglar(tekst, [])
    assert forslag == ForbrukForslag(varenamn=namn, mengd_milli=milli, eining=eining)


@pytest.mark.parametrize("tekst", ["brukte -2 egg", "", "   ", "x" * 501, "hei på deg", "brukte"])
def test_b3_b13_ugyldige_meldingar_gir_ingen_tolking(tekst):
    assert tolk_med_reglar(tekst, ["Egg"]) is None


def test_b6_einingar_blir_rekna_om():
    assert til_basiseining(200_000, "g", "kg") == 200
    assert til_basiseining(3000, "dl", "l") == 300
    assert til_basiseining(250_000, "ml", "l") == 250
    assert til_basiseining(2000, None, "stk") == 2000
    assert til_basiseining(2000, "l", "stk") is None  # «brukte 2 l egg» går til stadfesting
    assert til_basiseining(2000, "kg", "l") is None


@pytest.mark.parametrize(
    "namn, venta",
    [
        ("mjølka", [1, 2]),
        ("melk", [1, 2]),
        ("lettmjølk", [1]),
        ("lettmelk", [1]),
        ("egga", [3]),
        ("egg", [3]),
        ("smøret", [4]),
        ("pastaen", [5]),
        ("banan", []),
    ],
)
def test_fr15_kopling_eintal_fleirtal_bokmaal_og_nynorsk(namn, venta):
    varer = [(1, ["Lettmjølk"]), (2, ["Heilmjølk"]), (3, ["Egg"]), (4, ["Smør"]), (5, ["Pasta"])]
    assert finn_kandidatar(namn, varer) == venta


# --- Story 3.1: registrering ----------------------------------------------------

def test_f1_brukte_2_egg_gir_4_og_kvittering(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, "brukte 2 egg")
    assert svar.status_code == 303 and svar.headers["location"] == "/forbruk"
    assert beholdning(okt, egg) == 4000
    assert "Egg: 6 → 4 stk" in klient_a.get("/forbruk").text


def test_f3_forbruk_over_beholdning_gir_0_og_melding(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 4000)
    send(klient_a, "brukte 10 egg")
    assert beholdning(okt, egg) == 0
    html = klient_a.get("/forbruk").text
    assert "Du hadde berre 4 egg. Egg er sett til 0." in html


def test_ad2_hending_lagrar_faktisk_trekt_mengd(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 4000)
    send(klient_a, "brukte 10 egg")
    [hending] = hendingar(okt, egg)
    assert hending.trekt_milli == 4000 and hending.tekst == "brukte 10 egg"
    assert hending.brukar_id == brukar_id(okt, "a@test.no")


@pytest.mark.parametrize("tekst", ["brukte -2 egg", "brukte 0 egg", "", "x" * 501, "brukte " + "egg " * 130])
def test_b3_b13_ugyldig_melding_endrar_ingenting(klient_a, okt, tekst):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, tekst)
    assert svar.status_code == 400
    assert beholdning(okt, egg) == 6000 and hendingar(okt) == []
    assert 'class="feltfeil"' in svar.text


def test_b3_forbruk_kan_aldri_auke_beholdninga(okt, klient_a):
    """Sjølv om tolkaren skulle gi ei negativ mengd, blir lageret ikkje auka."""
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)

    class NegativKi:
        def tolk_forbruk(self, tekst, varer):
            return ForbrukForslag(varenamn="egg", mengd_milli=-5000)

    with pytest.raises(DomeneFeil):
        # K2: KI blir berre spurd når reglane ikkje forstår, så meldinga må vere utanfor mønstra
        forbruk.registrer(okt, brukar_id(okt, "a@test.no"), "fortæra to egg", NegativKi(), None)
    assert beholdning(okt, egg) == 6000
    with pytest.raises(DomeneFeil):
        forbruk.stadfest(okt, brukar_id(okt, "a@test.no"), "brukte 2 egg", egg, "-2", False, None)
    assert beholdning(okt, egg) == 6000


def test_b4_vare_som_alt_er_0_blir_verande_0_utan_ny_epost(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 0, varsel_sendt=True)
    svar = send(klient_a, "brukte 1 egg")
    assert svar.status_code == 303
    assert beholdning(okt, egg) == 0
    assert "Egg var alt 0 stk. Ingenting er endra." in klient_a.get("/forbruk").text
    assert okt.scalars(select(Epost)).all() == []  # F5


def test_b6_gram_blir_trekt_fraa_kg(klient_a, okt):
    ost = lag_vare(okt, "a@test.no", "Ost", "kg", 1000)
    send(klient_a, "brukte 200 g ost")
    assert beholdning(okt, ost) == 800


def test_b6_dl_blir_trekt_fraa_liter(klient_a, okt):
    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1000)
    send(klient_a, "brukte 3 dl lettmjølk")
    assert beholdning(okt, mjolk) == 700


def test_b6_eining_som_ikkje_passar_gaar_til_stadfesting(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, "brukte 2 l egg")
    assert svar.status_code == 200 and "Stadfest" in svar.text and "Eininga passar ikkje" in svar.text
    assert beholdning(okt, egg) == 6000


def test_fr15_kopling_berre_mot_varer_brukaren_har(klient_a, klient_b, okt):
    egg_b = lag_vare(okt, "b@test.no", "Egg", "stk", 6000)
    lag_vare(okt, "a@test.no", "Ost", "kg", 1000)
    svar = send(klient_a, "brukte 2 egg")
    assert svar.status_code == 200 and "Fann ikkje «egg» i lageret" in svar.text
    assert f'value="{egg_b}"' not in svar.text
    assert beholdning(okt, egg_b) == 6000


def test_ad6_tolking_gaar_via_ki_porten(okt, klient_a):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    kall = []

    class SpionKi:
        def tolk_forbruk(self, tekst, varer):
            kall.append((tekst, varer))
            return tolk_med_reglar(tekst, varer)

    # K2 / FR-15: regelmønster utan KI. KI-porten blir brukt når reglane ikkje forstår.
    forbruk.registrer(okt, brukar_id(okt, "a@test.no"), "brukte 2 egg", SpionKi(), None)
    assert kall == [] and beholdning(okt, egg) == 4000
    try:
        forbruk.registrer(okt, brukar_id(okt, "a@test.no"), "fortæra to egg", SpionKi(), None)
    except Exception:
        pass
    assert kall == [("fortæra to egg", ["Egg"])]


def test_ad6_fr22_mock_ki_er_vald_i_testmodus(app):
    from types import SimpleNamespace

    from minmat.adapterar.ki_mock import MockKiTolkar
    from minmat.avhengigheiter import hent_ki

    ki = hent_ki(SimpleNamespace(app=app))
    assert isinstance(ki, MockKiTolkar)
    assert ki.tolk_forbruk("brukte 2 egg", ["Egg"]) == ForbrukForslag(varenamn="egg", mengd_milli=2000)


def test_f8_stadfest_med_vare_til_b_gir_404(klient_a, klient_b, okt):
    egg_b = lag_vare(okt, "b@test.no", "Egg", "stk", 6000)
    lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    forvent_isolert(klient_a, "POST", "/forbruk/stadfest", data={"tekst": "brukte 2 egg", "vare_id": egg_b, "mengd": "2"})
    assert beholdning(okt, egg_b) == 6000


def test_f8_forbruk_side_viser_berre_eigne_hendingar(klient_a, klient_b, okt):
    lag_vare(okt, "b@test.no", "Hemmelegost", "kg", 1000)
    send(klient_b, "brukte 200 g hemmelegost")
    html = klient_a.get("/forbruk").text
    assert "Hemmelegost" not in html and "Ingen forbruk enno." in html


# --- Story 3.2: «opp», «tom» og «ferdig» -------------------------------------------

def test_f2_drakk_opp_mjolka_gir_0(klient_a, okt):
    mjolk = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500)
    lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, "drakk opp mjølka")
    assert svar.status_code == 303
    assert beholdning(okt, mjolk) == 0
    [hending] = hendingar(okt, mjolk)
    assert hending.trekt_milli == 1500


@pytest.mark.parametrize(
    "tekst, namn, eining",
    [("egga er tom", "Egg", "stk"), ("ferdig med smøret", "Smør", "pakke"), ("brukte opp osten", "Ost", "kg")],
)
def test_3_2_opp_tom_ferdig_set_til_0(klient_a, okt, tekst, namn, eining):
    vare = lag_vare(okt, "a@test.no", namn, eining, 3000)
    assert send(klient_a, tekst).status_code == 303
    assert beholdning(okt, vare) == 0


# --- Story 3.3: stadfesting -----------------------------------------------------

def test_fr17_litt_ost_gir_stadfestingskort_utan_endring(klient_a, okt):
    ost = lag_vare(okt, "a@test.no", "Ost", "kg", 1000)
    svar = send(klient_a, "brukte litt ost")
    assert svar.status_code == 200
    assert "Stadfest" in svar.text and 'value="0,1"' in svar.text and f'value="{ost}" selected' in svar.text
    assert beholdning(okt, ost) == 1000 and hendingar(okt) == []

    svar = klient_a.post(
        "/forbruk/stadfest", data={"tekst": "brukte litt ost", "vare_id": ost, "mengd": "0,1"}, follow_redirects=False
    )
    assert svar.status_code == 303
    assert beholdning(okt, ost) == 900


def test_fr17_fleirtydig_mjolk_maa_veljast(klient_a, okt):
    lett = lag_vare(okt, "a@test.no", "Lettmjølk", "l", 1500)
    heil = lag_vare(okt, "a@test.no", "Heilmjølk", "l", 1500)
    svar = send(klient_a, "brukte 1 l mjølk")
    assert svar.status_code == 200 and "Fleire varer passar. Vel rett vare." in svar.text
    assert f'value="{lett}"' in svar.text and f'value="{heil}"' in svar.text
    assert beholdning(okt, lett) == 1500 and beholdning(okt, heil) == 1500

    klient_a.post("/forbruk/stadfest", data={"tekst": "brukte 1 l mjølk", "vare_id": heil, "mengd": "1"})
    assert beholdning(okt, heil) == 500 and beholdning(okt, lett) == 1500


def test_fr17_stadfest_med_ugyldig_mengd_endrar_ingenting(klient_a, okt):
    ost = lag_vare(okt, "a@test.no", "Ost", "kg", 1000)
    svar = klient_a.post("/forbruk/stadfest", data={"tekst": "brukte litt ost", "vare_id": ost, "mengd": "0"})
    assert svar.status_code == 400 and "Mengda må vere større enn 0." in svar.text
    assert beholdning(okt, ost) == 1000


def test_ux_dr11_melding_som_ikkje_kan_tolkast_beheld_teksten(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, "kva skal vi ha til middag")
    assert svar.status_code == 400
    assert "Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg»." in svar.text
    assert 'value="kva skal vi ha til middag"' in svar.text
    assert beholdning(okt, egg) == 6000


# --- Story 3.4: angre og siste forbruk ---------------------------------------------

def test_fr18_angre_legg_tilbake_faktisk_trekt(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 4000)
    send(klient_a, "brukte 10 egg")
    [hending] = hendingar(okt, egg)
    svar = klient_a.post(f"/forbruk/angre/{hending.id}", follow_redirects=False)
    assert svar.status_code == 303
    assert beholdning(okt, egg) == 4000  # ikkje 10
    assert hendingar(okt) == []
    assert "Angra. Egg er 4 stk igjen." in klient_a.get("/forbruk").text


def test_b10_angre_to_gonger_gir_melding_ikkje_krasj(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    send(klient_a, "brukte 2 egg")
    [hending] = hendingar(okt, egg)
    klient_a.post(f"/forbruk/angre/{hending.id}")
    svar = klient_a.post(f"/forbruk/angre/{hending.id}", follow_redirects=False)
    assert svar.status_code == 404 and "Fann ikkje forbruket" in svar.text
    assert beholdning(okt, egg) == 6000


def test_b10_berre_siste_hending_kan_angrast(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    send(klient_a, "brukte 1 egg")
    send(klient_a, "brukte 2 egg")
    gammal, ny = hendingar(okt, egg)
    svar = klient_a.post(f"/forbruk/angre/{gammal.id}", follow_redirects=False)
    assert svar.status_code == 303
    assert beholdning(okt, egg) == 3000 and len(hendingar(okt)) == 2
    assert "Berre det siste forbruket kan angrast." in klient_a.get("/forbruk").text


def test_b10_angre_utan_hendingar_og_med_sletta_vare(klient_a, okt):
    assert klient_a.post("/forbruk/angre/999", follow_redirects=False).status_code == 404
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    send(klient_a, "brukte 2 egg")
    [hending] = hendingar(okt, egg)
    okt.delete(okt.get(Vare, egg))
    okt.commit()
    svar = klient_a.post(f"/forbruk/angre/{hending.id}", follow_redirects=False)
    assert svar.status_code == 404 and "Fann ikkje forbruket" in svar.text


def test_s3_angre_er_berre_post(klient_a, okt):
    egg = lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    send(klient_a, "brukte 2 egg")
    [hending] = hendingar(okt, egg)
    assert klient_a.get(f"/forbruk/angre/{hending.id}").status_code == 405
    assert beholdning(okt, egg) == 4000


def test_f8_angre_hending_til_b_gir_404(klient_a, klient_b, okt):
    egg_b = lag_vare(okt, "b@test.no", "Egg", "stk", 6000)
    send(klient_b, "brukte 2 egg")
    [hending] = hendingar(okt, egg_b)
    forvent_isolert(klient_a, "POST", f"/forbruk/angre/{hending.id}")
    assert beholdning(okt, egg_b) == 4000 and len(hendingar(okt)) == 1


def test_3_4_siste_forbruk_viser_5_siste_og_doeme_er_lukka(klient_a, okt):
    lag_vare(okt, "a@test.no", "Egg", "stk", 20_000)
    for n in range(1, 7):
        send(klient_a, f"brukte {n} egg")
    html = klient_a.get("/forbruk").text
    assert "Siste forbruk (5)" in html
    for n in range(2, 7):
        assert f"«brukte {n} egg»" in html
    assert "«brukte 1 egg»" not in html
    assert '<details class="seksjon doeme-seksjon">' in html  # lukka: ingen open-attributt
    assert "Angre" in html


def test_3_4_delmal_siste_forbruk_kan_inkluderast(klient_a, okt):
    from minmat.web.felles import malar

    lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    send(klient_a, "brukte 2 egg")
    html = malar.get_template("_siste_forbruk.html").render(siste_forbruk=forbruk.siste(okt, brukar_id(okt, "a@test.no")))
    assert "Egg" in html and "−2 stk" in html
    assert "Ingen forbruk enno." in malar.get_template("_siste_forbruk.html").render(siste_forbruk=[])


def test_s4_brukartekst_blir_escapa(klient_a, okt):
    lag_vare(okt, "a@test.no", "Egg", "stk", 6000)
    svar = send(klient_a, "<script>x</script>")
    assert "<script>x</script>" not in svar.text and "&lt;script&gt;" in svar.text
