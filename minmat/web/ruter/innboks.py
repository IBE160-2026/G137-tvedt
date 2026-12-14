"""Ruter for /innboks. Plasshaldar til Epic 4 (story 4.2) byggjer sida."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from minmat.avhengigheiter import krev_brukar
from minmat.data.modellar import Brukar
from minmat.web.felles import plasshaldar

ruter = APIRouter()


@ruter.get("/innboks")
def innboks_side(request: Request, brukar: Brukar = Depends(krev_brukar)):
    return plasshaldar(request, brukar, "innboks")
