"""Story 2.1: varekatalogen (FR-3, AD-8, M1)."""
from __future__ import annotations

import csv
import re
from pathlib import Path

from minmat.data.katalog import last_katalog
from minmat.data.modellar import Katalogvare
from minmat.domene.reglar import EININGAR

FIL = Path("data/varekatalog.csv")
MERKE = ["tine", "q-", "gilde", "prior", "grandiosa", "coop", "kiwi", "rema", "first price", "eldorado",
         "synnøve", "kavli", "stabburet", "freia", "nora"]


def _rader():
    with FIL.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_fr3_minst_200_varer_med_unike_id():
    rader = _rader()
    assert len(rader) >= 200
    assert len({r["id"] for r in rader}) == len(rader)
    assert all(re.fullmatch(r"[a-z0-9-]+", r["id"]) for r in rader)


def test_fr3_kvar_vare_har_gyldig_eining_pakning_og_alias():
    for r in _rader():
        assert r["eining"] in EININGAR, r
        assert float(r["pakning"]) > 0, r
        assert [a for a in r["alias"].split("|") if a.strip()], r


def test_fr3_ingen_merke_i_namn():
    # «Kiwi» er både frukt og kjede, så frukta er lov som varenamn.
    for r in _rader():
        namn = r["namn"].lower()
        treff = [m for m in MERKE if m != "kiwi" and re.search(rf"{re.escape(m)}", namn)]
        assert not treff, (r["namn"], treff)


def test_fr3_mjolkevariantar_er_eigne_varer():
    namn = {r["namn"].lower() for r in _rader()}
    assert {"lettmjølk", "heilmjølk", "laktosefri mjølk"} <= namn


def test_m1_alias_er_unike_etter_normalisering():
    sett: dict[str, str] = {}
    duplikat = []
    for r in _rader():
        for alias in r["alias"].split("|"):
            n = " ".join(alias.upper().split())
            if n in sett and sett[n] != r["id"]:
                duplikat.append((n, sett[n], r["id"]))
            sett[n] = r["id"]
    assert not duplikat, duplikat


def test_ad8_upsert_utan_duplikat(okt):
    last_katalog(okt, FIL)
    last_katalog(okt, FIL)
    assert okt.query(Katalogvare).count() == len(_rader())
