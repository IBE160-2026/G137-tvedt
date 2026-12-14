"""Lager, Legg til vare og Vare-sida (story 1.3, 2.2–2.4). Ruter utan forretningsreglar (AD-1)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.avhengigheiter import hent_okt, hent_sendar, krev_brukar
from minmat.data.modellar import Brukar
from minmat.domene.mengd import formater_tal
from minmat.domene.reglar import EININGAR, er_lita
from minmat.porter import EpostSendar
from minmat.tenester import forbruk, lager
from minmat.web.felles import flash, side, vidare

ruter = APIRouter()


@ruter.get("/")
def framside():
    return vidare("/lager")


@ruter.get("/lager")
def lager_side(
    request: Request, q: str = "", brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)
):
    data = lager.oversikt(okt, brukar.id, q)
    return side(
        request, "lager.html", brukar=brukar, oversikt=data, aktiv="lager",
        siste_forbruk=forbruk.siste(okt, brukar.id),  # UX-DR8
    )


def _ny_vare_side(request: Request, brukar: Brukar, okt: Session, *, skjema: dict, feil=None, status_code=200):
    return side(
        request,
        "lager_ny.html",
        status_code=status_code,
        brukar=brukar,
        aktiv="lager",
        katalog=lager.katalog_gruppert(okt),
        einingar=EININGAR,
        skjema=skjema,
        feil=feil,
    )


@ruter.get("/lager/ny")
def ny_vare_side(
    request: Request, namn: str = "", brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)
):
    skjema = {"katalogvare_id": "", "namn": namn[:120], "eining": "", "mengd": ""}
    return _ny_vare_side(request, brukar, okt, skjema=skjema)


@ruter.post("/lager/ny")
def legg_til_vare(
    request: Request,
    katalogvare_id: str = Form(""),
    namn: str = Form(""),
    eining: str = Form(""),
    mengd: str = Form(""),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    sendar: EpostSendar = Depends(hent_sendar),
):
    skjema = {"katalogvare_id": katalogvare_id, "namn": namn, "eining": eining, "mengd": mengd}
    try:
        endring = lager.legg_til(
            okt, brukar.id, katalogvare_id=katalogvare_id, namn=namn, eining=eining, mengd=mengd, sendar=sendar
        )
    except lager.FeltFeil as e:
        okt.rollback()
        return _ny_vare_side(request, brukar, okt, skjema=skjema, feil=e, status_code=400)
    flash(request, _endringstekst(endring))
    return vidare("/lager")


def _endringstekst(endring: lager.Endring) -> str:
    return tekstar.VARE_ENDRA.format(
        namn=endring.vare.namn,
        gammal=formater_tal(endring.gammal_milli),
        ny=formater_tal(endring.ny_milli),
        eining=endring.vare.eining,
    )


def _vare_side(request: Request, brukar: Brukar, vare, *, skjema: dict, feil=None, status_code=200):
    return side(
        request,
        "vare.html",
        status_code=status_code,
        brukar=brukar,
        aktiv="lager",
        vare=vare,
        lita=er_lita(vare.beholdning_milli, vare.grense_milli),
        skjema=skjema,
        feil=feil,
    )


@ruter.get("/vare/{vare_id}")
def vare_side(request: Request, vare_id: int, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    vare = lager.hent_vare(okt, brukar.id, vare_id)
    skjema = {"beholdning": formater_tal(vare.beholdning_milli), "grense": formater_tal(vare.grense_milli)}
    return _vare_side(request, brukar, vare, skjema=skjema)


@ruter.post("/vare/{vare_id}")
def endre_vare(
    request: Request,
    vare_id: int,
    beholdning: str = Form(""),
    grense: str = Form(""),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    sendar: EpostSendar = Depends(hent_sendar),
):
    try:
        endring, ny_grense = lager.endre(okt, brukar.id, vare_id, beholdning=beholdning, grense=grense, sendar=sendar)
    except lager.FeltFeil as e:
        okt.rollback()
        vare = lager.hent_vare(okt, brukar.id, vare_id)
        skjema = {"beholdning": beholdning, "grense": grense}
        return _vare_side(request, brukar, vare, skjema=skjema, feil=e, status_code=400)
    vare = endring.vare
    if endring.gammal_milli != endring.ny_milli:
        flash(request, _endringstekst(endring))
    if ny_grense is not None:
        flash(request, tekstar.GRENSE_ENDRA.format(namn=vare.namn, grense=formater_tal(ny_grense), eining=vare.eining))
    if endring.gammal_milli == endring.ny_milli and ny_grense is None:
        flash(request, tekstar.INGA_ENDRING)
    return vidare("/lager")


@ruter.get("/vare/{vare_id}/slett")
def slett_side(request: Request, vare_id: int, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    """Stadfesting. Endrar ingenting (S3)."""
    vare = lager.hent_vare(okt, brukar.id, vare_id)
    return side(request, "vare_slett.html", brukar=brukar, aktiv="lager", vare=vare)


@ruter.post("/vare/{vare_id}/slett")
def slett_vare(request: Request, vare_id: int, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    namn = lager.slett(okt, brukar.id, vare_id)
    flash(request, tekstar.VARE_SLETTA.format(namn=namn))
    return vidare("/lager")
