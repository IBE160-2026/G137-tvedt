"""Testinnboksen (story 4.2, FR-23). Viser berre e-postane til den innlogga brukaren (AD-5)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.avhengigheiter import hent_okt, krev_brukar
from minmat.data.modellar import Brukar
from minmat.tenester import varsling
from minmat.web.felles import side

ruter = APIRouter()


@ruter.get("/innboks")
def innboks_side(request: Request, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    epostar = varsling.list_epostar(okt, brukar.id)
    return side(request, "innboks.html", brukar=brukar, aktiv="innboks", epostar=epostar, tom_tekst=tekstar.INNBOKS_TOM)


@ruter.get("/innboks/{epost_id}")
def epost_side(
    request: Request, epost_id: int, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)
):
    epost = varsling.hent_epost(okt, brukar.id, epost_id)
    return side(request, "innboks_epost.html", brukar=brukar, aktiv="innboks", epost=epost)
