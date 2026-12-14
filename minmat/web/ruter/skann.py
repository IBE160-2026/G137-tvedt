"""Ruter for /skann. Plasshaldar til Epic 5 (story 5.3–5.5) byggjer sida."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from minmat.avhengigheiter import krev_brukar
from minmat.data.modellar import Brukar
from minmat.web.felles import plasshaldar

ruter = APIRouter()


@ruter.get("/skann")
def skann_side(request: Request, brukar: Brukar = Depends(krev_brukar)):
    return plasshaldar(request, brukar, "skann")
