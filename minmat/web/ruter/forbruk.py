"""Ruter for /forbruk. Plasshaldar til Epic 3 (story 3.1–3.4) byggjer sida."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from minmat.avhengigheiter import krev_brukar
from minmat.data.modellar import Brukar
from minmat.web.felles import plasshaldar

ruter = APIRouter()


@ruter.get("/forbruk")
def forbruk_side(request: Request, brukar: Brukar = Depends(krev_brukar)):
    return plasshaldar(request, brukar, "forbruk")
