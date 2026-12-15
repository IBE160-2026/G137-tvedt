"""Ruter for /forbruk (story 3.1–3.4). Ingen forretningsreglar her (AD-1)."""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.avhengigheiter import hent_ki, hent_okt, hent_sendar, krev_brukar
from minmat.data.modellar import Brukar
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.porter import EpostSendar, KiTolkar
from minmat.tenester import forbruk, lager
from minmat.web.felles import flash, side, vidare

ruter = APIRouter()


def _forbruk_side(request: Request, okt: Session, brukar: Brukar, *, status_code: int = 200, **kontekst):
    kontekst.setdefault("tekst", "")
    kontekst.setdefault("feil", None)
    kontekst.setdefault("stadfesting", None)
    return side(
        request,
        "forbruk.html",
        status_code=status_code,
        brukar=brukar,
        aktiv="forbruk",
        siste_forbruk=forbruk.siste(okt, brukar.id),
        **kontekst,
    )


@ruter.get("/forbruk")
def forbruk_side(request: Request, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    return _forbruk_side(request, okt, brukar)


@ruter.post("/forbruk")
def registrer(
    request: Request,
    tekst: str = Form(""),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    ki: KiTolkar = Depends(hent_ki),
    sendar: EpostSendar = Depends(hent_sendar),
):
    try:
        svar = forbruk.registrer(okt, brukar.id, tekst, ki, sendar)
    except DomeneFeil as e:
        return _forbruk_side(request, okt, brukar, status_code=400, tekst=tekst, feil=e.melding)
    if isinstance(svar, forbruk.Stadfesting):
        return _forbruk_side(request, okt, brukar, tekst=tekst, stadfesting=svar)
    for melding in svar.meldingar:
        flash(request, melding)
    return vidare("/forbruk")


@ruter.post("/forbruk/stadfest")
def stadfest(
    request: Request,
    tekst: str = Form(""),
    vare_id: str = Form(""),
    mengd: str = Form(""),
    sett_til_null: bool = Form(False),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    sendar: EpostSendar = Depends(hent_sendar),
):
    if not re.fullmatch(r"[0-9]{1,9}", vare_id):  # K9 + HTTPS-1: berre vanlege siffer, aldri 500
        kort = forbruk.Stadfesting(
            tekst=tekst, grunn=tekstar.VEL_VARE, kandidatar=lager.list_varer(okt, brukar.id), vare_id=None,
            mengd=mengd, sett_til_null=sett_til_null,
        )
        return _forbruk_side(request, okt, brukar, status_code=400, tekst=tekst, stadfesting=kort)
    try:
        svar = forbruk.stadfest(okt, brukar.id, tekst, int(vare_id), mengd, sett_til_null, sendar)
    except IkkjeFunne:
        raise  # F8: vare til ein annan brukar gir 404
    except DomeneFeil as e:
        kort = forbruk.Stadfesting(
            tekst=tekst, grunn=e.melding, kandidatar=lager.list_varer(okt, brukar.id), vare_id=int(vare_id),
            mengd=mengd, sett_til_null=sett_til_null,
        )
        return _forbruk_side(request, okt, brukar, status_code=400, tekst=tekst, stadfesting=kort)
    for melding in svar.meldingar:
        flash(request, melding)
    return vidare("/forbruk")


@ruter.post("/forbruk/angre/{hending_id}")
def angre(
    request: Request,
    hending_id: int,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    sendar: EpostSendar = Depends(hent_sendar),
):
    try:
        flash(request, forbruk.angre(okt, brukar.id, hending_id, sendar))
    except IkkjeFunne:
        raise  # F8 og B10: finst ikkje, alt angra eller ein annan brukar sin: 404
    except DomeneFeil as e:
        flash(request, e.melding)
    return vidare("/forbruk")
