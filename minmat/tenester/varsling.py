"""Varsling når ei vare blir lita (FR-19 til FR-21, AD-3), og testinnboksen (FR-23).

`vurder` blir kalla av `lager.juster` og `lager.set_grense` etter kvar endring (AD-2).
"""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.config import Settings
from minmat.data.modellar import Brukar, Epost, Vare
from minmat.domene.feil import IkkjeFunne
from minmat.domene.mengd import formater_mengd
from minmat.domene.reglar import er_lita
from minmat.porter import EpostSendar

logger = logging.getLogger(__name__)


def rens_linje(tekst: str) -> str:
    """S7: ingen CR/LF (eller andre kontrollteikn) i e-posthovud."""
    return " ".join("".join(t if t.isprintable() else " " for t in tekst).split())


def _lenkje(sendar: EpostSendar) -> str:
    base_url = getattr(sendar, "base_url", None) or Settings.base_url
    return f"{base_url.rstrip('/')}/lager"


def lag_varsel(vare: Vare, lenkje: str) -> tuple[str, str]:
    """Emne og tekst for varselet. Emnet har aldri linjeskift (S7)."""
    namn = rens_linje(vare.namn)
    mengd = formater_mengd(vare.beholdning_milli, vare.eining)
    emne = rens_linje(tekstar.VARSEL_EMNE.format(namn=namn))
    tekst = tekstar.VARSEL_TEKST.format(namn=namn, mengd=mengd, lenkje=lenkje)
    return emne, tekst


def vurder(okt: Session, vare: Vare, sendar: EpostSendar | None) -> None:
    """AD-3: send éin e-post når vara blir lita, og nullstill når ho ikkje er lita lenger.

    `varsel_sendt` blir true berre når sendinga lukkast. Feil blir logga og stoppar
    ikkje endringa av lageret (FR-21).
    """
    if not er_lita(vare.beholdning_milli, vare.grense_milli):
        vare.varsel_sendt = False
        return
    if vare.varsel_sendt:
        return  # F5: alt varsla
    if sendar is None:
        logger.warning("Vare %s er lita, men ingen e-postsendar er gitt. Varsel blir ikkje sendt.", vare.id)
        return
    brukar = okt.get(Brukar, vare.brukar_id)
    if brukar is None:
        return
    emne, tekst = lag_varsel(vare, _lenkje(sendar))
    try:
        sendar.send(brukar.epost, emne, tekst)
    except Exception:  # noqa: BLE001  FR-21: kva som helst frå adapteren
        logger.exception("Klarte ikkje å sende varsel om vare %s. Lageret er oppdatert likevel.", vare.id)
        return
    vare.varsel_sendt = True


def list_epostar(okt: Session, brukar_id: int) -> list[Epost]:
    """Testinnboksen: berre e-postane til brukaren, nyaste først (FR-23, AD-5)."""
    return list(
        okt.scalars(select(Epost).where(Epost.brukar_id == brukar_id).order_by(Epost.tidspunkt.desc(), Epost.id.desc()))
    )


def hent_epost(okt: Session, brukar_id: int, epost_id: int) -> Epost:
    epost = okt.scalar(select(Epost).where(Epost.id == epost_id, Epost.brukar_id == brukar_id))
    if epost is None:
        raise IkkjeFunne(tekstar.EPOST_FINST_IKKJE)
    return epost
