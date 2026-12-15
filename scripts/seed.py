"""Demobrukar for sensor (story 2.5, FR-24): `python -m scripts.seed`.

Lagar `demo@minmat.no` med passordet `Kjokken-Lager-2026` og eit kjent lager. Ei ny køyring set
demolageret attende til same tilstand og rører ikkje andre brukarar (B15).
Kontoen finst berre i lokale demodata.
"""
from __future__ import annotations

import bcrypt
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from minmat.config import Settings, hent_settings
from minmat.data.db import lag_motor, lag_oktfabrikk, opprett_tabellar
from minmat.data.katalog import last_katalog
from minmat.data.modellar import (
    Brukar,
    Epost,
    Forbrukshending,
    Katalogvare,
    Kvittering,
    LaertAlias,
    Vare,
)
from minmat.domene.mengd import les_mengd
from minmat.tenester import lager

DEMO_EPOST = "demo@minmat.no"
DEMO_PASSORD = "Kjokken-Lager-2026"  # SEC-1: ikkje på lister over lekte passord

# (katalog-id, reservenamn, kategori, eining, beholdning, grense).
# Reservenamnet blir brukt når katalogvara ikkje finst.
DEMOVARER: list[tuple[str, str, str, str, str, str]] = [
    ("lettmjolk", "Lettmjølk", "Meieri", "l", "1,5", "1"),  # like over grensa
    ("heilmjolk", "Heilmjølk", "Meieri", "l", "0", "0,5"),  # lita
    ("egg", "Egg", "Meieri", "stk", "3", "4"),  # lita
    ("smor", "Smør", "Meieri", "kg", "0,5", "0,25"),
    ("kvitost", "Ost", "Meieri", "kg", "0,8", "0,3"),
    ("kjottdeig", "Kjøttdeig", "Kjøt og fisk", "kg", "0,8", "0,4"),
    ("kyllingfilet", "Kyllingfilet", "Kjøt og fisk", "kg", "0,7", "0"),
    ("ris", "Ris", "Tørrvarer", "kg", "0,2", "0,5"),  # lita
    ("pasta", "Pasta", "Tørrvarer", "kg", "1", "0,5"),
    ("havregryn", "Havregryn", "Tørrvarer", "kg", "0,8", "0,5"),
    ("banan", "Banan", "Frukt og grønt", "stk", "6", "2"),
    ("tomat", "Tomat", "Frukt og grønt", "kg", "0,5", "0"),
]


def _nullstill_data(okt: Session, brukar_id: int) -> None:
    """Fjern alt demobrukaren har laga, slik at lageret blir som nytt (B15)."""
    okt.execute(delete(Forbrukshending).where(Forbrukshending.brukar_id == brukar_id))
    for kvittering in okt.scalars(select(Kvittering).where(Kvittering.brukar_id == brukar_id)):
        okt.delete(kvittering)  # linjene går med (cascade)
    okt.execute(delete(Epost).where(Epost.brukar_id == brukar_id))
    okt.execute(delete(LaertAlias).where(LaertAlias.brukar_id == brukar_id))
    okt.flush()
    okt.execute(delete(Vare).where(Vare.brukar_id == brukar_id))
    okt.flush()


def seed(okt: Session) -> Brukar:
    """Opprett eller nullstill demobrukaren og lageret hans. Committar."""
    passord_hash = bcrypt.hashpw(DEMO_PASSORD.encode(), bcrypt.gensalt()).decode()
    brukar = okt.scalar(select(Brukar).where(Brukar.epost == DEMO_EPOST))
    if brukar is None:
        brukar = Brukar(epost=DEMO_EPOST, passord_hash=passord_hash)
        okt.add(brukar)
        okt.flush()
    else:
        brukar.passord_hash = passord_hash
        _nullstill_data(okt, brukar.id)

    for katalog_id, namn, kategori, eining, beholdning, grense in DEMOVARER:
        if okt.get(Katalogvare, katalog_id) is not None:
            vare = lager.finn_eller_opprett(okt, brukar.id, katalogvare_id=katalog_id)
        else:
            vare = lager.finn_eller_opprett(okt, brukar.id, namn=namn, eining=eining)
            vare.kategori = kategori
        # Demolageret skal ikkje sende e-post ved seeding (sendar=None).
        lager.set_grense(okt, vare, les_mengd(grense))
        lager.juster(okt, vare, sett_til_milli=les_mengd(beholdning))
    okt.commit()
    return brukar


def kjoyr(settings: Settings) -> Brukar:
    motor = lag_motor(settings.database_url)
    try:
        opprett_tabellar(motor)
        oktfabrikk = lag_oktfabrikk(motor)
        with oktfabrikk() as okt:
            last_katalog(okt, settings.katalog_fil)
            return seed(okt)
    finally:
        motor.dispose()


def main() -> None:
    settings = hent_settings()
    kjoyr(settings)
    print(f"Demobrukaren er klar: {DEMO_EPOST} / {DEMO_PASSORD} ({len(DEMOVARER)} varer).")
    print("Kontoen finst berre i lokale demodata.")


if __name__ == "__main__":
    main()
