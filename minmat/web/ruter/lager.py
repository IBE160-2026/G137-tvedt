"""Lagersida (story 1.3). Story 2.2–2.4 byggjer ut."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from minmat.avhengigheiter import hent_okt, krev_brukar
from minmat.data.modellar import Brukar
from minmat.tenester import lager
from minmat.web.felles import side, vidare

ruter = APIRouter()


@ruter.get("/")
def framside():
    return vidare("/lager")


@ruter.get("/lager")
def lager_side(request: Request, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)):
    varer = lager.list_varer(okt, brukar.id)
    return side(request, "lager.html", brukar=brukar, varer=varer, aktiv="lager")


@ruter.get("/lager/ny")
def ny_vare_side(request: Request, brukar: Brukar = Depends(krev_brukar)):
    """Plasshaldar til story 2.2."""
    from minmat.web.felles import plasshaldar

    return plasshaldar(request, brukar, "lager")
