"""UJ-5 frå start til slutt med ekte varekatalog og ekte testdata (C3), og C1/C2."""
from __future__ import annotations

import re
from dataclasses import replace
from datetime import datetime
from pathlib import Path

from minmat.data.modellar import Brukar, Epost, Kvittering, Vare
from minmat.main import lag_app
from minmat.web.felles import _oslo_tid
from tests.conftest import lag_innlogga_klient

ROT = Path(__file__).resolve().parent.parent


def test_c1_tid_utan_tidssone_blir_lese_som_utc():
    # 23:30 UTC 14.12. = 00:30 Oslo-tid 15.12.
    assert _oslo_tid(datetime(2026, 12, 14, 23, 30)) == "15.12. kl. 00.30"


def test_uj5_heile_flyten_med_eksempelkvittering(settings):
    app = lag_app(replace(settings, katalog_fil=ROT / "data" / "varekatalog.csv", testdata_dir=ROT / "testdata"))
    k = lag_innlogga_klient(app, "sensor@test.no")
    bilde = (ROT / "testdata" / "kvitteringar" / "01" / "bilde.jpg").read_bytes()

    svar = k.post("/skann", files={"fil": ("kvittering.jpg", bilde, "image/jpeg")}, follow_redirects=False)
    assert svar.status_code == 303, svar.text
    kvittering_url = svar.headers["location"]
    assert re.fullmatch(r"/kvittering/\d+", kvittering_url)
    with app.state.oktfabrikk() as okt:
        kv = okt.query(Kvittering).one()
        usikre = [l for l in kv.linjer if l.status == "usikker"]
    for linje in usikre:  # forkast det som er usikkert, slik at kvitteringa kan godkjennast
        k.post(f"{kvittering_url}/linje/{linje.id}/forkast")
    svar = k.post(f"{kvittering_url}/godkjenn", follow_redirects=False)
    assert svar.status_code == 303

    with app.state.oktfabrikk() as okt:
        kv = okt.query(Kvittering).one()
        assert kv.status == "godkjend" and kv.bilde_sti is None or not Path(kv.bilde_sti or "x").exists()
        varer = okt.query(Vare).all()
        assert varer, "godkjenninga la ingen varer i lageret"
        vare = max(varer, key=lambda v: v.beholdning_milli)
        namn, eining = vare.namn, vare.eining
    lager = k.get("/lager").text
    assert namn in lager

    # Forbruk som gjer vara lita, og éin e-post i innboksen
    with app.state.oktfabrikk() as okt:
        v = okt.get(Vare, vare.id)
        v.grense_milli = v.beholdning_milli  # grensa = beholdninga, neste forbruk gjer ho lita
        okt.commit()
    k.post(f"/vare/{vare.id}", data={"beholdning": "0", "grense": "1"})
    with app.state.oktfabrikk() as okt:
        assert okt.query(Epost).count() == 1
    assert namn in k.get("/innboks").text


def test_c2_gamle_bilete_blir_rydda_ved_oppstart(settings):
    app = lag_app(settings)
    rest = settings.uploads_dir / ("ab" * 16 + ".jpg")  # same format som appen lagar
    rest.write_bytes(b"\xff\xd8\xff")
    with app.state.oktfabrikk() as okt:
        b = Brukar(epost="x@test.no", passord_hash="x")
        okt.add(b)
        okt.flush()
        okt.add(Kvittering(brukar_id=b.id, status="godkjend", bilde_sti=rest.name, sha256="0" * 64))
        okt.commit()
    lag_app(settings)  # ny oppstart
    assert not rest.exists()
