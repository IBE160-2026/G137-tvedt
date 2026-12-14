"""Story 5.1: kopling frå kvitteringstekst til vare og mengd (AD-7). Reine einingstestar utan IO."""
from __future__ import annotations

import pytest

from minmat.domene import kopling
from minmat.domene.kopling import KatalogInnslag, katalog_frå_rader, kople_linje, normaliser
from minmat.domene.reglar import LINJE_FORESLATT, LINJE_FORKASTA, LINJE_USIKKER, USIKKER_TERSKEL

KATALOG = [
    KatalogInnslag("lettmjolk", "Lettmjølk", "Meieri", "l", 1000, ("LETTMELK", "LETT MELK", "LETTMJØLK", "MELK")),
    KatalogInnslag("heilmjolk", "Heilmjølk", "Meieri", "l", 1000, ("HELMELK", "HEILMJØLK")),
    KatalogInnslag("mjolk", "Mjølk", "Meieri", "l", 1000, ("MJØLK",)),
    KatalogInnslag("kyllingfilet", "Kyllingfilet", "Kjøt og fisk", "kg", 700, ("KYLLINGFILET", "KYLL.FILET")),
    KatalogInnslag("ris", "Ris", "Tørrvarer", "kg", 1000, ("RIS", "JASMINRIS")),
    KatalogInnslag("egg", "Egg", "Meieri", "stk", 12000, ("EGG",)),
    KatalogInnslag("smoreost", "Smøreost", "Meieri", "pakke", 1000, ("SMØREOST",)),
    KatalogInnslag("pannekakemiks", "Pannekakemiks", "Tørrvarer", "pakke", 1000, ("PANNEKAKEMIKS POSE",)),
    KatalogInnslag("juice", "Appelsinjuice", "Drikke", "l", 1000, ("APPELSINJUICE",)),
]


def test_f6_fr4_tine_lettmelk_1l_gange_2():
    k = kople_linje("TINE LETTMELK 1L", 2, KATALOG, {})
    assert (k.katalogvare_id, k.mengd_milli, k.eining, k.sikkerheit) == ("lettmjolk", 2000, "l", 1.0)
    assert k.status == LINJE_FORESLATT


def test_5_1_lengste_alias_vinn():
    # «LETTMELK» er lengre enn «MELK»
    assert kople_linje("TINE LETTMELK 1L", 1, KATALOG, {}).katalogvare_id == "lettmjolk"


def test_5_1_berre_heile_ord():
    # «RIS» skal ikkje treffe inni «PRIS» eller «RISKREM»
    assert kople_linje("PRISLAPP", 1, KATALOG, {}).katalogvare_id is None
    assert kople_linje("RISKREM", 1, KATALOG, {}).status == LINJE_USIKKER


@pytest.mark.parametrize(
    "tekst, antal, venta_milli, eining",
    [
        ("TINE LETTMELK 1L", 1, 1000, "l"),
        ("TINE LETTMELK 1,5 L", 1, 1500, "l"),
        ("APPELSINJUICE 500ML", 2, 1000, "l"),
        ("APPELSINJUICE 25CL", 1, 250, "l"),
        ("APPELSINJUICE 3DL", 1, 300, "l"),
        ("JASMINRIS 500G", 1, 500, "kg"),
        ("JASMINRIS 0,5KG", 2, 1000, "kg"),
        ("EGG 12STK", 1, 12000, "stk"),
        ("SMØREOST 6 PK", 2, 2000, "pakke"),
    ],
)
def test_5_1_storleikar_blir_rekna_om_til_basiseining(tekst, antal, venta_milli, eining):
    k = kople_linje(tekst, antal, KATALOG, {})
    assert (k.mengd_milli, k.eining, k.status) == (venta_milli, eining, LINJE_FORESLATT)


def test_5_1_pakke_er_antal():
    k = kople_linje("SMØREOST", 3, KATALOG, {})
    assert (k.mengd_milli, k.eining, k.status) == (3000, "pakke", LINJE_FORESLATT)


def test_5_1_manglar_storleik_gir_pakningsstorleik_og_usikker():
    k = kople_linje("KYLLINGFILET", 2, KATALOG, {})
    assert k.katalogvare_id == "kyllingfilet" and k.mengd_milli == 1400
    assert k.status == LINJE_USIKKER and k.sikkerheit < USIKKER_TERSKEL


def test_5_1_storleik_med_feil_eining_gir_usikker():
    k = kople_linje("TINE LETTMELK 500G", 1, KATALOG, {})
    assert k.mengd_milli == 1000 and k.status == LINJE_USIKKER


def test_5_1_ukjend_linje_er_usikker():
    k = kople_linje("GRANDIOSA ORIG", 1, KATALOG, {})
    assert k.katalogvare_id is None and k.status == LINJE_USIKKER and k.sikkerheit == 0.0


def test_5_1_ki_sikkerheit_under_terskel_gir_usikker():
    k = kople_linje("TINE LETTMELK 1L", 1, KATALOG, {}, ki_sikkerheit=USIKKER_TERSKEL - 0.01)
    assert k.katalogvare_id == "lettmjolk" and k.status == LINJE_USIKKER
    assert kople_linje("TINE LETTMELK 1L", 1, KATALOG, {}, ki_sikkerheit=USIKKER_TERSKEL).status == LINJE_FORESLATT


def test_5_1_terskelen_er_definert_berre_i_reglar():
    import inspect

    assert USIKKER_TERSKEL == 0.8
    assert "0.8" not in inspect.getsource(kopling)


@pytest.mark.parametrize(
    "tekst", ["PANT", "PANT 2,00", "BÆREPOSE", "POSE", "RABATT", "SUM", "BANKKORT", "KORT", "BETALT", "Bærepose"]
)
def test_fr12_ikkje_matvarer_blir_foreslatt_forkasta(tekst):
    k = kople_linje(tekst, 1, KATALOG, {})
    assert k.status == LINJE_FORKASTA and k.katalogvare_id is None


def test_fr12_forkastord_inni_vare_alias_blir_ikkje_forkasta():
    assert kople_linje("PANNEKAKEMIKS POSE", 1, KATALOG, {}).katalogvare_id == "pannekakemiks"


def test_b7_vektlinje_med_desimalkomma():
    k = kople_linje("KYLLINGFILET 0,632 KG", 1, KATALOG, {})
    assert (k.katalogvare_id, k.mengd_milli, k.eining, k.status) == ("kyllingfilet", 632, "kg", LINJE_FORESLATT)


def test_b7_negativt_antal_gir_forkasting():
    assert kople_linje("TINE LETTMELK 1L", -1, KATALOG, {}).status == LINJE_FORKASTA


@pytest.mark.parametrize("tekst", ["MJØLK", "mjølk", "Mjølk", "  mjølk  "])
def test_b14_store_og_sma_bokstavar_blir_kopla_likt(tekst):
    k = kople_linje(tekst, 1, KATALOG, {})
    assert k.katalogvare_id == "mjolk" and k.tekst == "MJØLK"


def test_b14_normalisering_bevarer_aeoa():
    assert normaliser("  blåbær   smør  ærfugl ") == "BLÅBÆR SMØR ÆRFUGL"


def test_fr5_laerte_alias_kjem_for_felles_alias():
    # Felles alias gir lettmjølk, men brukaren har lært at linja er heilmjølk.
    k = kople_linje("TINE LETTMELK 1L", 1, KATALOG, {"TINE LETTMELK": "heilmjolk"})
    assert k.katalogvare_id == "heilmjolk" and k.kjelde == "laert"


def test_fr5_laert_alias_gjer_ukjend_linje_kjend():
    k = kople_linje("GRANDIOSA ORIG", 1, [*KATALOG, KatalogInnslag("pizza", "Pizza", "Frys", "stk", 1000)], {"grandiosa orig": "pizza"})
    assert k.katalogvare_id == "pizza"


def test_fr5_kjerne_utan_storleik():
    assert kople_linje("KYLL.FILET 400G", 1, KATALOG, {}).kjerne == "KYLL.FILET"


def test_ad7_katalog_frå_csv_rader():
    rader = [{"id": "lettmjolk", "namn": "Lettmjølk", "kategori": "Meieri", "eining": "l", "pakning": "1", "alias": "LETTMELK|MELK"}]
    kat = katalog_frå_rader(rader)
    assert kat[0].pakning_milli == 1000 and kat[0].alias == ("LETTMELK", "MELK")
    assert kople_linje("TINE LETTMELK 1L", 1, kat, {}).katalogvare_id == "lettmjolk"


def test_ad7_kopling_gjer_ingen_io():
    import inspect

    kjelde = inspect.getsource(kopling)
    for forbode in ("open(", "Session", "sqlalchemy", "requests", "pathlib"):
        assert forbode not in kjelde


# --- Rettingar etter første måling (6.1), godkjende av Magnus 2026-12-15 -------------

def _kat():
    from minmat.domene.kopling import KatalogInnslag
    return [
        KatalogInnslag("bacon", "Bacon", "Kjøt og fisk", "kg", 150, ("BACON",)),
        KatalogInnslag("kvitlauk", "Kvitlauk", "Frukt og grønt", "stk", 1000, ("HVITLØK", "KVITLAUK")),
        KatalogInnslag("gulrot", "Gulrot", "Frukt og grønt", "kg", 1000, ("GULROT", "GULRØTTER")),
    ]


def test_6_1_fleirpakning_blir_multiplisert():
    from minmat.domene.kopling import kople_linje
    k = kople_linje("REMA BACON SKIVET 2X150G", 1, _kat())
    assert (k.katalogvare_id, k.mengd_milli) == ("bacon", 300)


def test_6_1_npk_for_vare_i_stk():
    from minmat.domene.kopling import kople_linje
    k = kople_linje("HVITLØK 3PK", 1, _kat())
    assert (k.katalogvare_id, k.mengd_milli, k.eining) == ("kvitlauk", 3000, "stk")


def test_6_1_pose_forkastar_ikkje_kjend_vare():
    from minmat.domene.kopling import kople_linje
    from minmat.domene.reglar import LINJE_FORKASTA
    assert kople_linje("GULROT POSE 750G", 1, _kat()).katalogvare_id == "gulrot"
    assert kople_linje("PAPIRPOSE MENY", 1, _kat()).status == LINJE_FORKASTA


def test_6_1_betaling_og_kampanje_blir_forkasta():
    from minmat.domene.kopling import kople_linje
    from minmat.domene.reglar import LINJE_FORKASTA
    for tekst in ("BANKAXEPT", "VISA", "VIPPS", "KONTANT", "TILBAKE", "PANTEBONG", "KAMPANJE 4 FOR 2"):
        assert kople_linje(tekst, 1, _kat()).status == LINJE_FORKASTA, tekst
