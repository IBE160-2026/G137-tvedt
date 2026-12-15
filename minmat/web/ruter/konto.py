"""Registrering, innlogging og utlogging (story 1.2)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.avhengigheiter import hent_okt
from minmat.domene.feil import DomeneFeil
from minmat.tenester import brukarar
from minmat.web.felles import flash, side, vidare

ruter = APIRouter()


def _nullstill_sesjon(request: Request) -> None:
    """Tøm sesjonen (S1/sesjonsfiksering), men behald valt målform (story 6.6)."""
    malform = request.session.get("malform")
    request.session.clear()
    if malform:
        request.session["malform"] = malform


@ruter.get("/logg-inn")
def logg_inn_side(request: Request):
    return side(request, "logg_inn.html", epost="", feil=None)


@ruter.post("/logg-inn")
def logg_inn(request: Request, epost: str = Form(""), passord: str = Form(""), okt: Session = Depends(hent_okt)):
    try:
        brukar = brukarar.logg_inn(okt, epost, passord)
    except DomeneFeil as e:
        return side(request, "logg_inn.html", status_code=400, epost=epost, feil=e.melding)
    _nullstill_sesjon(request)
    request.session["brukar_id"] = brukar.id
    flash(request, tekstar.INNLOGGA)
    return vidare("/lager")


@ruter.get("/registrer")
def registrer_side(request: Request):
    return side(request, "registrer.html", epost="", feil=None)


@ruter.post("/registrer")
def registrer(request: Request, epost: str = Form(""), passord: str = Form(""), okt: Session = Depends(hent_okt)):
    try:
        brukar = brukarar.registrer(okt, epost, passord)
    except DomeneFeil as e:
        return side(request, "registrer.html", status_code=400, epost=epost, feil=e.melding)
    _nullstill_sesjon(request)
    request.session["brukar_id"] = brukar.id
    flash(request, tekstar.REGISTRERT)
    return vidare("/lager")


@ruter.post("/logg-ut")
def logg_ut(request: Request):
    _nullstill_sesjon(request)
    flash(request, tekstar.UTLOGGA)
    return vidare("/logg-inn")
