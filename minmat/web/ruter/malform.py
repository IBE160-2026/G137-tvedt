"""Byte målform (story 6.6). Valet ligg i sesjonen, ikkje i databasen (godkjent avvik frå epics)."""
from __future__ import annotations

from fastapi import APIRouter, Form, Request

from minmat import omsetjing
from minmat.web.felles import vidare

ruter = APIRouter()


def trygg_neste(neste: str) -> str:
    """Berre interne stiar (byrjar med «/», ikkje «//» eller «/\»), så det ikkje blir ein open redirect."""
    if (
        not neste.startswith("/")
        or neste.startswith(("//", "/\\"))
        or any(teikn in neste for teikn in ("\\", "\r", "\n", "\t"))
    ):
        return "/lager"
    return neste


@ruter.post("/malform")
def byt_malform(request: Request, malform: str = Form(""), neste: str = Form("/lager")):
    if malform in omsetjing.MALFORMER:
        request.session["malform"] = malform
    return vidare(trygg_neste(neste))
