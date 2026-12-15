"""Story 2.2–2.4: leggje til vare, lageroversikt med søk, Vare-sida og sletting."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from minmat.config import Settings
from minmat.data.modellar import Brukar, Forbrukshending, Kvittering, Kvitteringslinje, Vare
from minmat.domene.feil import DomeneFeil
from minmat.tenester import lager
from tests.conftest import forvent_isolert

KATALOG = """id,namn,kategori,eining,pakning,alias
lettmjolk,Lettmjølk,Meieri,l,1,LETTMELK
egg,Egg,Meieri,stk,12,EGG
ris,Ris,Tørrvarer,kg,1,RIS
pasta,Pasta,Tørrvarer,kg,0.5,PASTA
kjottdeig,Kjøttdeig,Kjøt og fisk,kg,0.4,KJØTTDEIG
"""


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    """Same som i conftest, men med ein liten varekatalog i tmp_path."""
    katalog = tmp_path / "varekatalog.csv"
    katalog.write_text(KATALOG, encoding="utf-8")
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        secret_key="test-nokkel-som-berre-finst-i-testane",
        secret_key_generert=False,
        uploads_dir=tmp_path / "uploads",
        katalog_fil=katalog,
    )


def _brukar(okt, epost: str) -> Brukar:
    return okt.query(Brukar).filter_by(epost=epost).one()


def _vare(okt, epost: str, namn: str, eining: str, beholdning: int, grense: int = 0, **kw) -> Vare:
    v = lager.finn_eller_opprett(okt, _brukar(okt, epost).id, namn=namn, eining=eining, **kw)
    lager.juster(okt, v, sett_til_milli=beholdning)
    lager.set_grense(okt, v, grense)
    okt.commit()
    return v


def _varer(okt, epost: str) -> list[Vare]:
    okt.expire_all()
    return okt.query(Vare).filter_by(brukar_id=_brukar(okt, epost).id).all()


# --- Story 2.2: leggje til vare -------------------------------------------------

def test_2_2_vareveljar_gruppert_per_kategori(klient_a):
    html = klient_a.get("/lager/ny").text
    assert '<select id="katalogvare_id" name="katalogvare_id"' in html  # data-sok kan følgje (søk i vareveljaren)
    for kategori in ("Meieri", "Tørrvarer", "Kjøt og fisk"):
        assert f'<optgroup label="{kategori}">' in html
    meieri = html.split('<optgroup label="Meieri">')[1].split("</optgroup>")[0]
    assert 'value="lettmjolk"' in meieri and 'value="egg"' in meieri and 'value="ris"' not in meieri


def test_ad2_ad4_legg_til_katalogvare(klient_a, okt):
    svar = klient_a.post("/lager/ny", data={"katalogvare_id": "lettmjolk", "mengd": "1,5"}, follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/lager"
    [vare] = _varer(okt, "a@test.no")
    assert (vare.katalogvare_id, vare.namn, vare.kategori, vare.eining) == ("lettmjolk", "Lettmjølk", "Meieri", "l")
    assert vare.beholdning_milli == 1500 and isinstance(vare.beholdning_milli, int)
    assert "Lettmjølk: 0 → 1,5 l" in klient_a.get("/lager").text


def test_fr8_same_katalogvare_aukar_beholdninga(klient_a, okt):
    klient_a.post("/lager/ny", data={"katalogvare_id": "lettmjolk", "mengd": "1"})
    klient_a.post("/lager/ny", data={"katalogvare_id": "lettmjolk", "mengd": "0.5"})
    [vare] = _varer(okt, "a@test.no")
    assert vare.beholdning_milli == 1500


def test_2_2_eige_namn_utan_katalogvare(klient_a, okt):
    svar = klient_a.post("/lager/ny", data={"namn": "Tyttebærsyltetøy", "eining": "pakke", "mengd": "2"},
                         follow_redirects=False)
    assert svar.status_code == 303
    [vare] = _varer(okt, "a@test.no")
    assert vare.katalogvare_id is None and vare.namn == "Tyttebærsyltetøy" and vare.eining == "pakke"
    assert vare.beholdning_milli == 2000 and vare.kategori == "Anna"


def test_2_2_eige_namn_krev_eining(klient_a, okt):
    svar = klient_a.post("/lager/ny", data={"namn": "Tyttebær", "eining": "", "mengd": "2"})
    assert svar.status_code == 400 and "Vel ei eining" in svar.text and 'value="Tyttebær"' in svar.text
    svar = klient_a.post("/lager/ny", data={"mengd": "2"})
    assert svar.status_code == 400 and "Vel ei vare frå lista" in svar.text
    assert _varer(okt, "a@test.no") == []


def test_2_2_ukjend_katalogvare_gir_feiltekst(klient_a):
    svar = klient_a.post("/lager/ny", data={"katalogvare_id": "finst-ikkje", "mengd": "1"})
    assert svar.status_code == 400 and "Fann ikkje vara i katalogen" in svar.text


def test_s4_varenamn_med_html_blir_escapa(klient_a):
    klient_a.post("/lager/ny", data={"namn": "<script>alert(1)</script>", "eining": "stk", "mengd": "1"})
    html = klient_a.get("/lager").text
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_s4_ingen_safe_i_epic2_malar():
    for mal in Path("minmat/web/templates").glob("*.html"):
        if mal.name.startswith(("lager", "vare")):
            assert "|safe" not in mal.read_text(encoding="utf-8").replace(" ", ""), mal.name


@pytest.mark.parametrize("tekst,venta", [("0,5", 500), ("0.5", 500), ("2", 2000), ("1,25", 1250)])
def test_b1_legg_til_godtek_komma_og_punktum(klient_a, okt, tekst, venta):
    svar = klient_a.post("/lager/ny", data={"namn": "Mjøl", "eining": "kg", "mengd": tekst}, follow_redirects=False)
    assert svar.status_code == 303
    [vare] = _varer(okt, "a@test.no")
    assert vare.beholdning_milli == venta


@pytest.mark.parametrize("tekst,feiltekst", [
    ("1,2345", "maks 3 desimalar"),
    ("-1", "kan ikkje vere negativ"),
    ("100000,001", "for stor"),
    ("abc", "Skriv mengda som eit tal"),
])
def test_b1_b2_ugyldig_mengd_gir_feiltekst_under_feltet(klient_a, okt, tekst, feiltekst):
    svar = klient_a.post("/lager/ny", data={"katalogvare_id": "egg", "mengd": tekst})
    assert svar.status_code == 400
    felt = svar.text.split('id="mengd"')[1].split("</div>")[0]
    assert 'class="feltfeil"' in felt and feiltekst in felt
    assert f'value="{tekst}"' in svar.text  # feltet beheld verdien
    assert _varer(okt, "a@test.no") == []


def test_2_2_negativ_mengd_blir_avvist(klient_a, okt):
    svar = klient_a.post("/lager/ny", data={"katalogvare_id": "egg", "mengd": "-2"})
    assert svar.status_code == 400 and "Mengda kan ikkje vere negativ." in svar.text
    assert _varer(okt, "a@test.no") == []


def test_f8_legg_til_endrar_berre_eige_lager(klient_a, klient_b, okt):
    """Skjemaet tek ikkje imot brukar-ID. B kan berre leggje til i sitt eige lager."""
    klient_b.post("/lager/ny", data={"katalogvare_id": "egg", "mengd": "6", "brukar_id": "1"})
    assert _varer(okt, "a@test.no") == []
    assert len(_varer(okt, "b@test.no")) == 1


def test_2_2_ny_vare_krev_innlogging(klient):
    assert klient.get("/lager/ny", follow_redirects=False).headers["location"] == "/logg-inn"
    svar = klient.post("/lager/ny", data={"katalogvare_id": "egg", "mengd": "1"}, follow_redirects=False)
    assert svar.headers["location"] == "/logg-inn"


# --- Story 2.3: lageroversikt ---------------------------------------------------

@pytest.fixture
def lager_a(klient_a, okt):
    _vare(okt, "a@test.no", "Ris", "kg", 200, 500, )
    _vare(okt, "a@test.no", "Pasta", "kg", 1000, 0)
    _vare(okt, "a@test.no", "Lettmjølk", "l", 500, 1000)
    _vare(okt, "a@test.no", "Smør", "kg", 500, 0)
    _vare(okt, "a@test.no", "100% juice", "l", 1000, 0)
    _vare(okt, "a@test.no", "Ost_skiver", "pakke", 1000, 0)
    for v in _varer(okt, "a@test.no"):
        v.kategori = {"Ris": "Tørrvarer", "Pasta": "Tørrvarer"}.get(v.namn, "Meieri")
    okt.commit()
    return klient_a


def _seksjonar(html: str) -> dict[str, str]:
    return {m.group(2): m.group(0) for m in re.finditer(r'<details class="seksjon[^"]*"( open)?>\s*<summary>([^<]*)</summary>.*?</details>', html, re.S)}


def test_ux_dr3_lager_har_sok_legg_til_lite_no_og_lukka_kategoriar(lager_a):
    html = lager_a.get("/lager").text
    assert html.index('type="search"') < html.index("Lite no")
    assert 'href="/lager/ny"' in html
    seksjonar = _seksjonar(html)
    assert "Lite no (2)" in seksjonar and " open>" in seksjonar["Lite no (2)"]
    assert "Meieri (4)" in seksjonar and "Tørrvarer (2)" in seksjonar
    assert " open>" not in seksjonar["Meieri (4)"] and " open>" not in seksjonar["Tørrvarer (2)"]


def test_fr7_lita_merke_og_tabulaere_tal(lager_a):
    html = lager_a.get("/lager").text
    lite = _seksjonar(html)["Lite no (2)"]
    assert "Ris" in lite and "Lettmjølk" in lite and "Pasta" not in lite
    torr = _seksjonar(html)["Tørrvarer (2)"]
    ris = torr.split(">Ris<")[1].split("</a>")[0]
    assert '<span class="mengd">0,2 kg</span>' in ris and "merke--lita" in ris
    pasta = torr.split(">Pasta<")[1].split("</a>")[0]
    assert "merke--lita" not in pasta


def test_fr7_lik_grense_er_lita(klient_a, okt):
    _vare(okt, "a@test.no", "Egg", "stk", 4000, 4000)
    assert "Lite no (1)" in klient_a.get("/lager").text


def test_2_3_varelinje_lenkjer_til_vare_sida(lager_a, okt):
    ris = next(v for v in _varer(okt, "a@test.no") if v.namn == "Ris")
    assert f'<a class="varelinje" href="/vare/{ris.id}">' in lager_a.get("/lager").text


def test_uj3_sok_ris_viser_berre_ris_og_opnar_seksjonen(lager_a):
    html = lager_a.get("/lager", params={"q": "RIS"}).text
    seksjonar = _seksjonar(html)
    assert set(seksjonar) == {"Lite no (1)", "Tørrvarer (1)"}
    assert " open>" in seksjonar["Tørrvarer (1)"]
    assert "Pasta" not in html and "Lettmjølk" not in html
    assert 'value="RIS"' in html


def test_2_3_sok_handsamar_aeoeaa_uavhengig_av_storleik(lager_a):
    html = lager_a.get("/lager", params={"q": "SMØR"}).text
    assert "Meieri (1)" in html and ">Smør<" in html


def test_2_3_ingen_treff(lager_a):
    html = lager_a.get("/lager", params={"q": "ost & <b>"}).text
    assert "Ingen varer heiter «ost &amp; &lt;b&gt;»." in html
    assert 'href="/lager/ny?namn=ost%20%26%20%3Cb%3E"' in html
    assert "Legg til «ost &amp; &lt;b&gt;»" in html


def test_2_3_legg_til_frå_ingen_treff_fyller_namnet(klient_a):
    html = klient_a.get("/lager/ny", params={"namn": "Kardemomme"}).text
    assert 'id="namn" name="namn" type="text" maxlength="120" value="Kardemomme"' in html


@pytest.mark.parametrize("sok,treff", [("%", "100% juice"), ("_", "Ost_skiver")])
def test_b9_prosent_og_understrek_treffer_berre_seg_sjolve(lager_a, sok, treff):
    html = lager_a.get("/lager", params={"q": sok}).text
    namn = re.findall(r'<span class="varelinje__namn">([^<]*)</span>', html)
    assert set(namn) == {treff}


def test_b9_tomt_sok_viser_alle(lager_a):
    html = lager_a.get("/lager", params={"q": "  "}).text
    assert "Meieri (4)" in html and "Tørrvarer (2)" in html


def test_2_3_ingenting_er_lite_no(klient_a, okt):
    _vare(okt, "a@test.no", "Pasta", "kg", 1000, 0)
    assert "Ingenting er lite no." in klient_a.get("/lager").text


def test_ux_dr8_lite_no_i_sidekolonne_paa_pc(lager_a):
    html = lager_a.get("/lager").text
    side = html.split('<aside class="lager-side"')[1].split("</aside>")[0]
    assert "Lite no" in side
    css = Path("minmat/web/static/css/app.css").read_text(encoding="utf-8")
    epic2 = css.split("Epic 2: lager (agent A)")[1].split("/* --- Epic 3")[0]
    pc = epic2.split("@media (min-width: 900px)")[1]
    assert "grid-template-columns" in pc and '"topp side"' in pc and ".lager-side { grid-area: side; }" in pc


def test_nfr1_ingen_vassrett_rulling_paa_360px():
    """Statisk sjekk: ingen faste breidder over 360 px i Epic 2-stilane, og lange namn kan brytast."""
    css = Path("minmat/web/static/css/app.css").read_text(encoding="utf-8")
    epic2 = css.split("Epic 2: lager (agent A)")[1].split("/* --- Epic 3")[0]
    mobil = epic2.split("@media")[0]
    assert not re.search(r"(?<!max-)width:\s*(3[6-9]\d|[4-9]\d\d|\d{4,})px", mobil)
    assert "overflow-wrap: anywhere" in mobil and "min-width: 0" in mobil


def test_2_3_tomt_lager_har_to_knappar(klient_a):
    html = klient_a.get("/lager").text
    assert "Lageret er tomt. Skann ei kvittering eller legg til ei vare." in html
    assert 'href="/skann"' in html and 'href="/lager/ny"' in html


def test_f8_sok_viser_ikkje_andre_sine_varer(klient_a, klient_b, okt):
    _vare(okt, "b@test.no", "Hemmeleg ris", "kg", 100, 500)
    html = klient_a.get("/lager", params={"q": "ris"}).text
    assert "Hemmeleg" not in html


# --- Story 2.4: Vare-sida, endring og sletting ------------------------------------

def test_2_4_vare_sida_har_beholdning_grense_og_slett(klient_a, okt):
    v = _vare(okt, "a@test.no", "Egg", "stk", 6000, 2000)
    html = klient_a.get(f"/vare/{v.id}").text
    assert 'name="beholdning"' in html and 'value="6"' in html
    assert 'name="grense"' in html and 'value="2"' in html
    assert f'href="/vare/{v.id}/slett"' in html


def test_ad2_endre_beholdning_og_grense_gaar_via_juster_og_set_grense(klient_a, okt, monkeypatch):
    v = _vare(okt, "a@test.no", "Egg", "stk", 6000, 0)
    kall = []
    ekte_juster, ekte_grense = lager.juster, lager.set_grense
    monkeypatch.setattr(lager, "juster", lambda *a, **k: kall.append("juster") or ekte_juster(*a, **k))
    monkeypatch.setattr(lager, "set_grense", lambda *a, **k: kall.append("set_grense") or ekte_grense(*a, **k))
    svar = klient_a.post(f"/vare/{v.id}", data={"beholdning": "3", "grense": "4,5"}, follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/lager"
    assert kall == ["set_grense", "juster"]  # K5: grensa først, så varselet blir vurdert mot ny grense
    okt.refresh(v)
    assert (v.beholdning_milli, v.grense_milli) == (3000, 4500)
    html = klient_a.get("/lager").text
    assert "Egg: 6 → 3 stk" in html and "Grensa for Egg er 4,5 stk." in html


@pytest.mark.parametrize("felt", ["beholdning", "grense"])
def test_2_4_negative_verdiar_blir_avviste(klient_a, okt, felt):
    v = _vare(okt, "a@test.no", "Egg", "stk", 6000, 1000)
    data = {"beholdning": "6", "grense": "1", felt: "-1"}
    svar = klient_a.post(f"/vare/{v.id}", data=data)
    assert svar.status_code == 400 and "Mengda kan ikkje vere negativ." in svar.text
    okt.refresh(v)
    assert (v.beholdning_milli, v.grense_milli) == (6000, 1000)


def test_fr9_ny_vare_har_grense_0(klient_a, okt):
    klient_a.post("/lager/ny", data={"katalogvare_id": "ris", "mengd": "1"})
    [vare] = _varer(okt, "a@test.no")
    assert vare.grense_milli == 0


def test_s3_slett_krev_stadfesting_og_post(klient_a, okt):
    v = _vare(okt, "a@test.no", "Egg", "stk", 6000)
    stadfest = klient_a.get(f"/vare/{v.id}/slett")
    assert stadfest.status_code == 200 and "Slett Egg?" in stadfest.text
    assert f'<form method="post" action="/vare/{v.id}/slett"' in stadfest.text
    assert len(_varer(okt, "a@test.no")) == 1  # GET endrar ingenting
    svar = klient_a.post(f"/vare/{v.id}/slett", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/lager"
    assert _varer(okt, "a@test.no") == []
    assert '<p class="statuslinje" role="status">Egg er sletta.</p>' in klient_a.get("/lager").text


def test_b11_sletting_fjernar_forbruk_og_koplinga_fra_kvitteringslinjer(klient_a, okt):
    v = _vare(okt, "a@test.no", "Egg", "stk", 6000)
    a = _brukar(okt, "a@test.no")
    okt.add(Forbrukshending(brukar_id=a.id, vare_id=v.id, tekst="brukte 2 egg", trekt_milli=2000))
    kv = Kvittering(brukar_id=a.id, sha256="x" * 64)
    kv.linjer.append(Kvitteringslinje(linjenr=1, tekst="EGG 12STK", vare_id=v.id))
    okt.add(kv)
    okt.commit()
    vare_id = v.id
    klient_a.post(f"/vare/{vare_id}/slett")
    okt.expire_all()
    assert okt.query(Forbrukshending).count() == 0
    linje = okt.query(Kvitteringslinje).one()
    assert linje.vare_id is None and linje.tekst == "EGG 12STK"


def test_f8_vare_sida_og_alle_post_er_isolerte(klient_a, klient_b, okt):
    v = _vare(okt, "b@test.no", "Hemmeleg ost", "kg", 1000, 200)
    forvent_isolert(klient_a, "GET", f"/vare/{v.id}")
    forvent_isolert(klient_a, "POST", f"/vare/{v.id}", data={"beholdning": "0", "grense": "0"})
    forvent_isolert(klient_a, "GET", f"/vare/{v.id}/slett")
    forvent_isolert(klient_a, "POST", f"/vare/{v.id}/slett")
    forvent_isolert(klient_a, "GET", "/vare/999999")
    okt.expire_all()
    vare = okt.get(Vare, v.id)
    assert vare is not None and (vare.beholdning_milli, vare.grense_milli) == (1000, 200)
    assert klient_b.get(f"/vare/{v.id}").status_code == 200


def test_f8_isolert_sjolv_med_ugyldig_skjema(klient_a, klient_b, okt):
    v = _vare(okt, "b@test.no", "Hemmeleg ost", "kg", 1000)
    forvent_isolert(klient_a, "POST", f"/vare/{v.id}", data={"beholdning": "-1", "grense": "x"})


def test_ad5_tenestene_krev_rett_eigar(klient_a, klient_b, okt):
    v = _vare(okt, "b@test.no", "Hemmeleg ost", "kg", 1000)
    a = _brukar(okt, "a@test.no")
    with pytest.raises(DomeneFeil):
        lager.endre(okt, a.id, v.id, beholdning="0", grense="0")
    with pytest.raises(DomeneFeil):
        lager.slett(okt, a.id, v.id)
