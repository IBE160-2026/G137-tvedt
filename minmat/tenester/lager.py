"""Den einaste endringsvegen for lageret (AD-2), og oppslag avgrensa til brukaren (AD-5)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from minmat.data.modellar import Katalogvare, Vare
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.domene.mengd import MAKS_MENGD_MILLI
from minmat.domene.reglar import EININGAR
from minmat.porter import EpostSendar
from minmat.tenester import varsling


def hent_vare(okt: Session, brukar_id: int, vare_id: int) -> Vare:
    """Feil eigar gir same svar som ein ID som ikkje finst (AD-5)."""
    vare = okt.scalar(select(Vare).where(Vare.id == vare_id, Vare.brukar_id == brukar_id))
    if vare is None:
        raise IkkjeFunne()
    return vare


def list_varer(okt: Session, brukar_id: int) -> list[Vare]:
    return list(okt.scalars(select(Vare).where(Vare.brukar_id == brukar_id).order_by(Vare.namn)))


def finn_eller_opprett(
    okt: Session,
    brukar_id: int,
    *,
    katalogvare_id: str | None = None,
    namn: str | None = None,
    eining: str | None = None,
) -> Vare:
    """Den einaste måten å opprette ei vare på (AD-2). Gir eksisterande vare ved same katalogvare/namn."""
    if katalogvare_id:
        katalogvare = okt.get(Katalogvare, katalogvare_id)
        if katalogvare is None:
            raise DomeneFeil("Ukjend vare i katalogen.")
        vare = okt.scalar(
            select(Vare).where(Vare.brukar_id == brukar_id, Vare.katalogvare_id == katalogvare_id)
        )
        if vare is None:
            vare = Vare(
                brukar_id=brukar_id,
                katalogvare_id=katalogvare.id,
                namn=katalogvare.namn,
                kategori=katalogvare.kategori,
                eining=katalogvare.eining,
            )
            okt.add(vare)
            okt.flush()
        return vare
    namn = (namn or "").strip()
    if not namn or len(namn) > 120:
        raise DomeneFeil("Skriv eit varenamn (maks 120 teikn).")
    if eining not in EININGAR:
        raise DomeneFeil("Vel ei eining: stk, l, kg eller pakke.")
    vare = okt.scalar(
        select(Vare).where(
            Vare.brukar_id == brukar_id, Vare.katalogvare_id.is_(None), Vare.namn.ilike(namn)
        )
    )
    if vare is None:
        vare = Vare(brukar_id=brukar_id, namn=namn, eining=eining)
        okt.add(vare)
        okt.flush()
    return vare


def juster(
    okt: Session,
    vare: Vare,
    *,
    delta_milli: int | None = None,
    sett_til_milli: int | None = None,
    sendar: EpostSendar | None = None,
) -> int:
    """Endre beholdninga. Klemmer til 0 og vurderer varsel (AD-2).

    Returnerer faktisk endring (negativ ved forbruk). Kallaren committar.
    """
    if (delta_milli is None) == (sett_til_milli is None):
        raise ValueError("Gi anten delta_milli eller sett_til_milli.")
    gammal = vare.beholdning_milli
    ny = sett_til_milli if sett_til_milli is not None else gammal + delta_milli
    ny = max(0, min(ny, MAKS_MENGD_MILLI))
    vare.beholdning_milli = ny
    varsling.vurder(okt, vare, sendar)
    okt.flush()
    return ny - gammal


def set_grense(okt: Session, vare: Vare, grense_milli: int, *, sendar: EpostSendar | None = None) -> None:
    """Endre grensa (AD-2). Vurderer varsel."""
    if grense_milli < 0:
        raise DomeneFeil("Grensa kan ikkje vere negativ.")
    vare.grense_milli = min(grense_milli, MAKS_MENGD_MILLI)
    varsling.vurder(okt, vare, sendar)
    okt.flush()
