"""Felles hjelparar for ruter: malar, flash-meldingar og redirect (POST-redirect-GET)."""
from __future__ import annotations

from datetime import timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from jinja2 import pass_context

from minmat import omsetjing

from minmat.domene.mengd import formater_mengd, formater_tal

MAL_MAPPE = Path(__file__).resolve().parent / "templates"
malar = Jinja2Templates(directory=str(MAL_MAPPE))
OSLO = ZoneInfo("Europe/Oslo")


def _oslo_tid(tid) -> str:
    """Vis UTC-tid som Oslo-tid. SQLite gir tid utan tidssone tilbake, og ho er lagra som UTC (C1)."""
    if not tid:
        return ""
    if tid.tzinfo is None:
        tid = tid.replace(tzinfo=timezone.utc)
    return tid.astimezone(OSLO).strftime("%d.%m. kl. %H.%M")


malar.env.filters["mengd"] = lambda vare: formater_mengd(vare.beholdning_milli, vare.eining)
malar.env.filters["tal"] = formater_tal
malar.env.filters["oslotid"] = _oslo_tid


def malform(request: Request) -> str:
    """Målforma i sesjonen (story 6.6). Standard er nynorsk."""
    verdi = request.session.get("malform")
    return verdi if verdi in omsetjing.MALFORMER else omsetjing.NYNORSK


@pass_context
def _t(kontekst, tekst, **verdiar) -> str:
    """`{{ t("Nynorsk tekst") }}` i malane. Flash- og feilmeldingar frå tekstar.py går òg gjennom her."""
    request = kontekst.get("request")
    return omsetjing.t(tekst, malform(request) if request is not None else omsetjing.NYNORSK, **verdiar)


malar.env.globals["t"] = _t
malar.env.globals["malform"] = malform


def flash(request: Request, tekst: str) -> None:
    request.session.setdefault("flash", [])
    request.session["flash"] = [*request.session["flash"], tekst]


def hent_flash(request: Request) -> list[str]:
    return request.session.pop("flash", [])


malar.env.globals["hent_flash"] = hent_flash


def vidare(url: str) -> RedirectResponse:
    """303 etter POST (POST-redirect-GET, UX-DR13)."""
    return RedirectResponse(url, status_code=303)


def side(request: Request, mal: str, status_code: int = 200, **kontekst):
    kontekst.setdefault("brukar", None)
    return malar.TemplateResponse(request, mal, kontekst, status_code=status_code)


def plasshaldar(request: Request, brukar, aktiv: str):
    """Side for delar som ikkje er bygde enno (validering steg 4). Storyen som byggjer sida, fjernar kallet."""
    from minmat import tekstar

    return side(request, "kjem_snart.html", brukar=brukar, aktiv=aktiv, melding=tekstar.KJEM_SNART)
