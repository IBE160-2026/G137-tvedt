"""Story 5.3–5.5: opplasting, godkjenningsskjerm og godkjenning av kvitteringar.

Testane lagar sin eigen vesle katalog og sine eigne eksempelkvitteringar i tmp_path.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path

import pytest
from sqlalchemy import select

from minmat.adapterar import mock_kvittering
from minmat.config import Settings
from minmat.data.modellar import Brukar, Kvittering, Kvitteringslinje, LaertAlias, Vare
from minmat.domene.feil import DomeneFeil
from minmat.domene.reglar import LINJE_FORKASTA, LINJE_GODKJEND, LINJE_USIKKER
from minmat.tenester import kvittering, lager
from tests.conftest import forvent_isolert

KATALOG_CSV = """id,namn,kategori,eining,pakning,alias
lettmjolk,Lettmjølk,Meieri,l,1,LETTMELK|LETT MELK|MELK
heilmjolk,Heilmjølk,Meieri,l,1,HELMELK
kyllingfilet,Kyllingfilet,Kjøt og fisk,kg,0.7,KYLLINGFILET
ris,Ris,Tørrvarer,kg,1,RIS|JASMINRIS
egg,Egg,Meieri,stk,12,EGG
"""


def _png(innhald: bytes) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + innhald


# Eksempelkvitteringar: mappe -> (bilde, linjer)
EKSEMPEL = {
    "01": (
        _png(b"kvittering-01"),
        [
            {"tekst": "TINE LETTMELK 1L", "antal": 2, "sikkerheit": 0.95},
            {"tekst": "KYLL FIL 400G", "antal": 1, "sikkerheit": 0.9},
            {"tekst": "PANT", "antal": 1, "sikkerheit": 0.99},
            {"tekst": "<script>alert(1)</script> RIS 1KG", "antal": 1, "sikkerheit": 0.9},
        ],
    ),
    "02": (_png(b"kvittering-02-tom"), []),
    "03": (
        b"\xff\xd8\xff\xe0" + b"kvittering-03",
        [{"tekst": "JASMINRIS 1KG", "antal": 1, "sikkerheit": 0.99}, {"tekst": "EGG 12STK", "antal": 1, "sikkerheit": 0.99}],
    ),
    "04": (_png(b"kvittering-04"), [{"tekst": "KYLL FIL 0,5 KG", "antal": 1, "sikkerheit": 0.99}]),
}


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    katalog = tmp_path / "varekatalog.csv"
    katalog.write_text(KATALOG_CSV, encoding="utf-8")
    testdata = tmp_path / "testdata"
    for mappe, (bilde, linjer) in EKSEMPEL.items():
        d = testdata / "kvitteringar" / mappe
        d.mkdir(parents=True)
        (d / ("bilde.jpg" if bilde.startswith(b"\xff\xd8") else "bilde.png")).write_bytes(bilde)
        (d / "ki-svar.json").write_text(json.dumps({"linjer": linjer}), encoding="utf-8")
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        secret_key="test-nokkel-som-berre-finst-i-testane",
        secret_key_generert=False,
        uploads_dir=tmp_path / "uploads",
        testdata_dir=testdata,
        katalog_fil=katalog,
    )


def last_opp(klient, innhald: bytes, filnamn: str = "kvittering.png", type_: str = "image/png", **data):
    return klient.post("/skann", files={"fil": (filnamn, innhald, type_)}, data=data, follow_redirects=False)


def opprett_kvittering(klient, mappe: str = "01") -> int:
    svar = last_opp(klient, EKSEMPEL[mappe][0])
    assert svar.status_code == 303, svar.text
    return int(svar.headers["location"].rsplit("/", 1)[1])


def brukar_id(okt, epost: str) -> int:
    return okt.scalar(select(Brukar.id).where(Brukar.epost == epost))


def linjer(okt, kv_id: int) -> list[Kvitteringslinje]:
    okt.expire_all()
    return list(okt.scalars(select(Kvitteringslinje).where(Kvitteringslinje.kvittering_id == kv_id).order_by(Kvitteringslinje.linjenr)))


def filer(mappe: Path) -> list[Path]:
    return [p for p in mappe.iterdir()] if mappe.exists() else []


def løys_usikre(klient, okt, kv_id: int) -> None:
    """Rett «KYLL FIL 400G» til kyllingfilet og godkjenn resten av dei usikre linjene."""
    for l in linjer(okt, kv_id):
        if l.status == LINJE_USIKKER and l.tekst.startswith("KYLL"):
            klient.post(f"/kvittering/{kv_id}/linje/{l.id}/rett", data={"katalogvare_id": "kyllingfilet", "mengd": "0,4"})
        elif l.status == LINJE_USIKKER:
            klient.post(f"/kvittering/{kv_id}/linje/{l.id}/godkjenn")


# --- Story 5.3: opplasting ----------------------------------------------------


def test_fr10_opplasting_lagrar_fil_med_tilfeldig_namn_og_lagar_kvittering(klient_a, okt, settings):
    kv_id = opprett_kvittering(klient_a)
    kv = okt.get(Kvittering, kv_id)
    assert kv.status == "til_godkjenning"
    assert re.fullmatch(r"[0-9a-f]{32}\.png", kv.bilde_sti)
    assert [p.name for p in filer(settings.uploads_dir)] == [kv.bilde_sti]
    assert kv.sha256 == hashlib.sha256(EKSEMPEL["01"][0]).hexdigest()
    ls = linjer(okt, kv_id)
    assert [l.tekst for l in ls][0] == "TINE LETTMELK 1L"
    assert (ls[0].katalogvare_id, ls[0].mengd_milli) == ("lettmjolk", 2000)  # kopla via kople_linje


def test_fr22_mock_kjenner_att_eksempel_pa_sha256(settings):
    raa = mock_kvittering.les(settings.testdata_dir, EKSEMPEL["03"][0])
    assert [(r.tekst, r.antal) for r in raa] == [("JASMINRIS 1KG", 1), ("EGG 12STK", 1)]


def test_ux_dr11_ukjend_kvittering_i_testmodus(klient_a, settings):
    svar = last_opp(klient_a, _png(b"ukjend bilde"))
    assert "I testmodus kan berre eksempelkvitteringane lesast." in svar.text
    for mappe in EKSEMPEL:
        assert f"/skann/eksempel/{mappe}" in svar.text
    assert filer(settings.uploads_dir) == []


def test_fr22_ukjend_kvittering_gir_eige_unntak(settings):
    with pytest.raises(mock_kvittering.UkjendKvittering) as e:
        mock_kvittering.les(settings.testdata_dir, _png(b"anna"))
    assert "01/bilde.png" in e.value.eksempel


def test_5_3_eksempelfil_kan_lastast_ned_utan_stiteikn(klient_a, settings):
    svar = klient_a.get("/skann/eksempel/03")
    assert svar.status_code == 200 and svar.content == EKSEMPEL["03"][0]
    assert klient_a.get("/skann/eksempel/99").status_code == 404
    for namn in ("..", "..%2F..%2Fvarekatalog.csv", "%2e%2e", "01%2Fki-svar.json", "..%5C..%5Cvarekatalog.csv"):
        svar = klient_a.get(f"/skann/eksempel/{namn}")
        assert svar.status_code == 404 or "text/html" in svar.headers["content-type"]
        assert "id,namn" not in svar.text and '"linjer"' not in svar.text


def test_s5_feil_byte_blir_avvist_sjolv_med_rett_ending_og_type(klient_a, settings):
    svar = last_opp(klient_a, b"GIF89a ikkje eit jpeg", filnamn="kvittering.jpg", type_="image/jpeg")
    assert svar.status_code == 400 and "JPEG- eller PNG-bilde" in svar.text
    assert filer(settings.uploads_dir) == []


def test_5_3_annan_filtype_blir_avvist(klient_a, settings):
    svar = last_opp(klient_a, b"%PDF-1.4", filnamn="kvittering.pdf", type_="application/pdf")
    assert svar.status_code == 400 and filer(settings.uploads_dir) == []


@pytest.mark.parametrize("filnamn", ["../kvittering.png", "..\\..\\kvittering.png", "a/b.png"])
def test_5_3_filnamn_med_stiteikn_blir_avvist(klient_a, settings, tmp_path, filnamn):
    svar = last_opp(klient_a, EKSEMPEL["01"][0], filnamn=filnamn)
    assert svar.status_code == 400 and "Filnamnet er ugyldig" in svar.text
    assert filer(settings.uploads_dir) == []
    assert not (tmp_path / "kvittering.png").exists()


def test_5_3_fil_over_10_mb_blir_avvist(klient_a, settings):
    stor = _png(b"\0" * (10 * 1024 * 1024 + 1))
    svar = last_opp(klient_a, stor)
    assert svar.status_code == 400 and "Maks er 10 MB" in svar.text
    assert filer(settings.uploads_dir) == []


def test_s5_opplasting_blir_lesen_i_bitar_og_stoppa_ved_10_mb(tmp_path):
    kall = []

    def uendeleg(n: int) -> bytes:
        kall.append(n)
        return (b"\x89PNG" if len(kall) == 1 else b"") + b"\0" * (n - (4 if len(kall) == 1 else 0))

    with pytest.raises(DomeneFeil):
        kvittering.lagre_opplasting(uendeleg, tmp_path / "up")
    assert all(n <= kvittering.BIT for n in kall)
    assert len(kall) * kvittering.BIT <= kvittering.MAKS_BYTE + 2 * kvittering.BIT
    assert filer(tmp_path / "up") == []


def test_p2_brukaren_kjem_fra_sesjonen(klient_a, klient_b, okt):
    b_id = brukar_id(okt, "b@test.no")
    kv_id = opprett_kvittering_med_ekstra(klient_a, brukar_id=str(b_id))
    assert okt.get(Kvittering, kv_id).brukar_id == brukar_id(okt, "a@test.no")


def opprett_kvittering_med_ekstra(klient, **data) -> int:
    svar = last_opp(klient, EKSEMPEL["01"][0], filnamn=f"{data.get('brukar_id', 'x')}.png", **data)
    assert svar.status_code == 303
    return int(svar.headers["location"].rsplit("/", 1)[1])


def test_b8_dobbel_opplasting_gir_atvaring_og_kan_halde_fram(klient_a, okt, settings):
    opprett_kvittering(klient_a)
    svar = last_opp(klient_a, EKSEMPEL["01"][0])
    assert svar.status_code == 303 and svar.headers["location"] == "/skann"
    side = klient_a.get("/skann").text
    assert "Denne kvitteringa er lasta opp før." in side and "/skann/hald-fram" in side
    svar = klient_a.post("/skann/hald-fram", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"].startswith("/kvittering/")
    assert len(list(okt.scalars(select(Kvittering)))) == 2


def test_b8_dobbel_opplasting_kan_avbrytast(klient_a, okt, settings):
    opprett_kvittering(klient_a)
    last_opp(klient_a, EKSEMPEL["01"][0])
    assert len(filer(settings.uploads_dir)) == 2
    klient_a.post("/skann/avbryt")
    assert len(filer(settings.uploads_dir)) == 1
    assert len(list(okt.scalars(select(Kvittering)))) == 1
    assert "Denne kvitteringa er lasta opp før." not in klient_a.get("/skann").text


def test_b8_berre_eigne_kvitteringar_gir_atvaring(klient_a, klient_b):
    opprett_kvittering(klient_a)
    svar = last_opp(klient_b, EKSEMPEL["01"][0])
    assert svar.headers["location"].startswith("/kvittering/")


def test_5_3_ingen_linjer_gir_melding_og_lenkje_til_manuell(klient_a, settings):
    svar = last_opp(klient_a, EKSEMPEL["02"][0])
    assert "Fann ingen varer på bildet." in svar.text and 'href="/lager/ny"' in svar.text
    assert filer(settings.uploads_dir) == []


def test_5_3_knappen_blir_inaktiv_med_js_og_skjemaet_verkar_utan(klient_a):
    side = klient_a.get("/skann").text
    assert 'enctype="multipart/form-data"' in side and "data-skann" in side and "/static/js/skann.js" in side
    js = Path("minmat/web/static/js/skann.js").read_text(encoding="utf-8")
    assert "Les kvitteringa …" in js and "disabled = true" in js
    assert len(js.strip().splitlines()) == 3
    assert klient_a.get("/static/js/skann.js").status_code == 200


def test_5_3_skann_krev_innlogging(klient):
    assert klient.get("/skann", follow_redirects=False).headers["location"] == "/logg-inn"
    assert last_opp(klient, EKSEMPEL["01"][0]).headers["location"] == "/logg-inn"


# --- Story 5.4: godkjenningsskjerm -------------------------------------------


def test_fr13_godkjenningsskjerm_har_tal_og_tre_seksjonar(klient_a):
    kv_id = opprett_kvittering(klient_a)
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert "4 linjer · 1 usikre" in side
    assert re.search(r'<details class="seksjon kv-treng" open>\s*<summary>Treng svar \(1\)', side)
    assert "Klare til lageret (2)" in side and "Blir forkasta (1)" in side


def test_f7_godkjenn_er_inaktiv_med_usikre_linjer(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert re.search(r'type="submit" disabled[^>]*>\d+ linjer? treng svar', side)  # K17 / UX-DR9
    assert "1 linje treng svar" in side  # K17: eintal
    svar = klient_a.post(f"/kvittering/{kv_id}/godkjenn", follow_redirects=False)
    assert svar.headers["location"] == f"/kvittering/{kv_id}"
    assert lager.list_varer(okt, brukar_id(okt, "a@test.no")) == []
    assert okt.get(Kvittering, kv_id).status == "til_godkjenning"


def test_fr11_usikker_linje_kjem_ikkje_i_lageret_for_ho_er_handsama(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    usikker = next(l for l in linjer(okt, kv_id) if l.status == LINJE_USIKKER)
    klient_a.post(f"/kvittering/{kv_id}/linje/{usikker.id}/forkast")
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    namn = {v.katalogvare_id for v in lager.list_varer(okt, brukar_id(okt, "a@test.no"))}
    assert "kyllingfilet" not in namn and "lettmjolk" in namn


def test_5_4_retting_gjer_linja_godkjend_og_flyttar_henne(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    usikker = next(l for l in linjer(okt, kv_id) if l.status == LINJE_USIKKER)
    svar = klient_a.post(
        f"/kvittering/{kv_id}/linje/{usikker.id}/rett", data={"katalogvare_id": "kyllingfilet", "mengd": "0,4"}, follow_redirects=False
    )
    assert svar.status_code == 303
    l = next(l for l in linjer(okt, kv_id) if l.id == usikker.id)
    assert (l.status, l.katalogvare_id, l.mengd_milli, l.eining) == (LINJE_GODKJEND, "kyllingfilet", 400, "kg")
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert "Treng svar" not in side and "Klare til lageret (3)" in side
    assert re.search(r'type="submit">Godkjenn kvitteringa', side)


def test_5_4_retting_med_ugyldig_vare_eller_mengd_gir_melding(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    usikker = next(l for l in linjer(okt, kv_id) if l.status == LINJE_USIKKER)
    klient_a.post(f"/kvittering/{kv_id}/linje/{usikker.id}/rett", data={"katalogvare_id": "finst-ikkje", "mengd": "1"})
    klient_a.post(f"/kvittering/{kv_id}/linje/{usikker.id}/rett", data={"katalogvare_id": "ris", "mengd": "-2"})
    assert next(l for l in linjer(okt, kv_id) if l.id == usikker.id).status == LINJE_USIKKER


def test_5_4_godkjenn_usikker_linje_utan_vare_gir_melding(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    usikker = next(l for l in linjer(okt, kv_id) if l.status == LINJE_USIKKER)
    side = klient_a.post(f"/kvittering/{kv_id}/linje/{usikker.id}/godkjenn").text
    assert "Vel ei vare før du godkjenner linja." in side


def test_fr12_forkasta_linje_kan_rettast_tilbake(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    pant = next(l for l in linjer(okt, kv_id) if l.status == LINJE_FORKASTA)
    klient_a.post(f"/kvittering/{kv_id}/linje/{pant.id}/rett", data={"katalogvare_id": "egg", "mengd": "6"})
    assert next(l for l in linjer(okt, kv_id) if l.id == pant.id).status == LINJE_GODKJEND


def test_s4_html_fra_ki_svaret_blir_escapa(klient_a):
    kv_id = opprett_kvittering(klient_a)
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert "<script>alert(1)</script>" not in side
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in side


def test_ux_dr9_tabell_og_samanstilling_pa_pc(klient_a):
    kv_id = opprett_kvittering(klient_a)
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert 'class="kv-tabell"' in side and "<th>Kvitteringstekst</th>" in side
    assert 'class="to-kolonner"' in side and "Samanstilling" in side
    assert "2 nye varer" in side and "0 eksisterande varer aukar" in side
    css = Path("minmat/web/static/css/app.css").read_text(encoding="utf-8")
    assert "@media (max-width: 899px)" in css


def test_5_4_vareveljar_er_gruppert_per_kategori(klient_a):
    kv_id = opprett_kvittering(klient_a)
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert '<optgroup label="Meieri">' in side and '<option value="kyllingfilet"' in side


def test_f8_kvitteringa_til_b_er_isolert(klient_a, klient_b, okt):
    kv_b = opprett_kvittering(klient_b)
    linje_b = linjer(okt, kv_b)[1]
    forvent_isolert(klient_a, "GET", f"/kvittering/{kv_b}")
    forvent_isolert(klient_a, "POST", f"/kvittering/{kv_b}/linje/{linje_b.id}/rett", data={"katalogvare_id": "ris", "mengd": "1"})
    forvent_isolert(klient_a, "POST", f"/kvittering/{kv_b}/linje/{linje_b.id}/godkjenn")
    forvent_isolert(klient_a, "POST", f"/kvittering/{kv_b}/linje/{linje_b.id}/forkast")
    forvent_isolert(klient_a, "POST", f"/kvittering/{kv_b}/godkjenn")
    # Linja til B via kvitteringa til A
    kv_a = opprett_kvittering(klient_a)
    forvent_isolert(klient_a, "POST", f"/kvittering/{kv_a}/linje/{linje_b.id}/forkast")
    assert linjer(okt, kv_b)[1].status == LINJE_USIKKER


def test_f8_skann_lista_viser_berre_eigne_kvitteringar(klient_a, klient_b):
    kv_b = opprett_kvittering(klient_b)
    assert f"/kvittering/{kv_b}" not in klient_a.get("/skann").text
    assert f"/kvittering/{kv_b}" in klient_b.get("/skann").text


# --- Story 5.5: godkjenning --------------------------------------------------


def test_f6_godkjenning_aukar_eksisterande_lettmjolk(klient_a, okt, settings):
    a_id = brukar_id(okt, "a@test.no")
    mjolk = lager.finn_eller_opprett(okt, a_id, katalogvare_id="lettmjolk")
    lager.juster(okt, mjolk, delta_milli=500)
    okt.commit()
    kv_id = opprett_kvittering(klient_a)
    løys_usikre(klient_a, okt, kv_id)
    svar = klient_a.post(f"/kvittering/{kv_id}/godkjenn", follow_redirects=False)
    assert svar.status_code == 303 and svar.headers["location"] == "/lager"
    okt.expire_all()
    varer = lager.list_varer(okt, a_id)
    mjolker = [v for v in varer if v.katalogvare_id == "lettmjolk"]
    assert len(mjolker) == 1 and mjolker[0].beholdning_milli == 2500
    assert "3 varer lagde til lageret." in klient_a.get("/lager").text


def test_fr14_nye_varer_blir_oppretta_og_forkasta_hoppa_over(klient_a, okt):
    kv_id = opprett_kvittering(klient_a)
    løys_usikre(klient_a, okt, kv_id)
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    okt.expire_all()
    varer = {v.katalogvare_id: v.beholdning_milli for v in lager.list_varer(okt, brukar_id(okt, "a@test.no"))}
    assert varer == {"lettmjolk": 2000, "kyllingfilet": 400, "ris": 1000}
    ls = linjer(okt, kv_id)
    assert all(l.vare_id for l in ls if l.status == LINJE_GODKJEND)
    assert next(l for l in ls if l.tekst == "PANT").status == LINJE_FORKASTA


def test_fr14_berre_ei_godkjenning_og_lesemodus_etterpa(klient_a, okt):
    from datetime import datetime, timezone

    from minmat import klokke

    klokke.set_tid(datetime(2026, 12, 14, 17, 2, tzinfo=timezone.utc))
    kv_id = opprett_kvittering(klient_a, "03")
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    svar = klient_a.post(f"/kvittering/{kv_id}/godkjenn", follow_redirects=False)
    assert svar.headers["location"] == f"/kvittering/{kv_id}"
    okt.expire_all()
    varer = {v.katalogvare_id: v.beholdning_milli for v in lager.list_varer(okt, brukar_id(okt, "a@test.no"))}
    assert varer == {"ris": 1000, "egg": 12000}
    side = klient_a.get(f"/kvittering/{kv_id}").text
    assert re.search(r"Godkjend 14\.12\. kl\. \d\d\.02", side)  # sjå sluttrapporten om tidssone
    assert "/godkjenn" not in side and "<select" not in side and "/forkast" not in side
    # Linjene kan ikkje endrast etter godkjenning
    linje = linjer(okt, kv_id)[0]
    klient_a.post(f"/kvittering/{kv_id}/linje/{linje.id}/forkast")
    assert linjer(okt, kv_id)[0].status == LINJE_GODKJEND


def test_ad12_bildet_blir_sletta_ved_godkjenning(klient_a, okt, settings):
    kv_id = opprett_kvittering(klient_a, "03")
    assert len(filer(settings.uploads_dir)) == 1
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    assert filer(settings.uploads_dir) == []
    okt.expire_all()
    assert okt.get(Kvittering, kv_id).bilde_sti is None


def test_m8_feil_ved_sletting_blir_logga_og_godkjenninga_fullfort(klient_a, okt, settings, monkeypatch, caplog):
    kv_id = opprett_kvittering(klient_a, "03")

    def låst(self, missing_ok=False):
        raise PermissionError("fila er låst")

    monkeypatch.setattr(Path, "unlink", låst)
    with caplog.at_level(logging.ERROR):
        svar = klient_a.post(f"/kvittering/{kv_id}/godkjenn", follow_redirects=False)
    assert svar.headers["location"] == "/lager"
    assert "Klarte ikkje å slette kvitteringsbildet" in caplog.text
    okt.expire_all()
    kv = okt.get(Kvittering, kv_id)
    assert kv.status == "godkjend" and kv.bilde_sti is not None
    monkeypatch.undo()
    assert kvittering.rydd_gamle_bilete(okt, settings.uploads_dir) == 1
    assert filer(settings.uploads_dir) == []


def test_fr5_retta_linje_blir_laert_alias_berre_for_brukaren(klient_a, klient_b, okt):
    kv_id = opprett_kvittering(klient_a)
    løys_usikre(klient_a, okt, kv_id)
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    a_id, b_id = brukar_id(okt, "a@test.no"), brukar_id(okt, "b@test.no")
    alias = list(okt.scalars(select(LaertAlias)))
    assert [(x.brukar_id, x.tekst, x.katalogvare_id) for x in alias] == [(a_id, "KYLL FIL", "kyllingfilet")]
    # Neste kvittering med same tekst blir kjend for A, men ikkje for B
    kv_a = opprett_kvittering(klient_a, "04")
    kv_b = opprett_kvittering(klient_b, "04")
    la, lb = linjer(okt, kv_a)[0], linjer(okt, kv_b)[0]
    assert (la.katalogvare_id, la.mengd_milli, la.status) == ("kyllingfilet", 500, "foreslatt")
    assert lb.katalogvare_id is None and lb.status == LINJE_USIKKER
    assert b_id != a_id


def test_fr20_godkjenning_gar_via_juster_med_sendar(klient_a, okt, monkeypatch):
    from minmat.tenester import varsling

    kall = []
    monkeypatch.setattr(varsling, "vurder", lambda okt_, vare, sendar: kall.append((vare.katalogvare_id, sendar)))
    kv_id = opprett_kvittering(klient_a, "03")
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    assert {k for k, _ in kall} == {"ris", "egg"}
    assert all(s is not None for _, s in kall)


def test_s3_godkjenning_er_post_og_get_endrar_ingenting(klient_a, okt):
    kv_id = opprett_kvittering(klient_a, "03")
    assert klient_a.get(f"/kvittering/{kv_id}/godkjenn").status_code == 405
    okt.expire_all()
    assert okt.get(Kvittering, kv_id).status == "til_godkjenning"


def test_ad2_godkjenning_brukar_finn_eller_opprett_og_juster(okt, klient_a, settings, monkeypatch):
    kall = []
    ekte_finn, ekte_juster = lager.finn_eller_opprett, lager.juster
    monkeypatch.setattr(lager, "finn_eller_opprett", lambda *a, **k: kall.append("finn") or ekte_finn(*a, **k))
    monkeypatch.setattr(lager, "juster", lambda *a, **k: kall.append("juster") or ekte_juster(*a, **k))
    kv_id = opprett_kvittering(klient_a, "03")
    klient_a.post(f"/kvittering/{kv_id}/godkjenn")
    assert kall == ["finn", "juster", "finn", "juster"]
    assert okt.scalar(select(Vare.id).where(Vare.katalogvare_id == "egg")) is not None
