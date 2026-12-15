"""MinMat: lagar FastAPI-appen."""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from minmat.avhengigheiter import IkkjeInnlogga
from minmat.config import Settings, hent_settings
from minmat.data.db import lag_motor, lag_oktfabrikk, opprett_tabellar
from minmat.data.katalog import last_katalog
from minmat.domene.feil import IkkjeFunne
from minmat.web.felles import MAL_MAPPE, side, vidare
from minmat.web import ikon as _ikon  # noqa: E402

from minmat.web.felles import malar as _malar  # noqa: E402

_malar.env.filters["ikon"] = _ikon.ikon  # design: ikon per vare
_malar.env.filters["kategori_ikon"] = _ikon.kategori_ikon
_malar.env.filters["kategori_klasse"] = _ikon.kategori_klasse

logger = logging.getLogger("minmat")


MAKS_OPPLASTING_BYTE = 10 * 1024 * 1024 + 64 * 1024  # 10 MB + plass til skjemafelt (SEC-11)

TRYGGLEIKSHOVUD = {  # SEC-7
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
        "form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
}


def _same_opphav(request: Request, url: str) -> bool:
    from urllib.parse import urlsplit

    del_ = urlsplit(url)
    return f"{del_.scheme}://{del_.netloc}".lower() == f"{request.url.scheme}://{request.url.netloc}".lower()


def _med_hovud(svar):
    """SEC-7: tryggleikshovud på alle svar, også 403/413 frå mellomvaren."""
    for namn, verdi in TRYGGLEIKSHOVUD.items():
        svar.headers.setdefault(namn, verdi)
    return svar


def leggtil_sikkerheit(app: FastAPI) -> None:
    @app.middleware("http")
    async def sikkerheit(request: Request, call_next):
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            # SEC-3: avvis skjema sende frå andre nettstader (Origin, elles Referer).
            opphav = request.headers.get("origin") or request.headers.get("referer")
            if opphav and not _same_opphav(request, opphav):
                logger.warning("Avviste %s %s frå framandt opphav %s", request.method, request.url.path, opphav)
                return _med_hovud(HTMLResponse("Førespurnaden kom frå ei anna nettside og blei avvist.", status_code=403))
            lengd = request.headers.get("content-length", "")
            if lengd.isdigit() and int(lengd) > MAKS_OPPLASTING_BYTE:  # SEC-11
                return _med_hovud(HTMLResponse("Fila er for stor. Maks er 10 MB.", status_code=413))
        return _med_hovud(await call_next(request))


def lag_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or hent_settings()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    if settings.secret_key_generert:
        logger.warning("SECRET_KEY er ikkje sett. Brukar ein tilfeldig nøkkel; alle blir logga ut ved omstart.")

    app = FastAPI(title="MinMat", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings
    motor = lag_motor(settings.database_url)
    opprett_tabellar(motor)
    app.state.motor = motor
    app.state.oktfabrikk = lag_oktfabrikk(motor)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)  # M7
    with app.state.oktfabrikk() as okt:
        antal = last_katalog(okt, settings.katalog_fil)
        from minmat.tenester.kvittering import rydd_gamle_bilete

        rydd_gamle_bilete(okt, settings.uploads_dir)  # M8 / C2
    logger.info("MinMat startar: AI_MODE=%s, EMAIL_MODE=%s, %d katalogvarer.", settings.ai_mode, settings.email_mode, antal)

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        session_cookie="minmat_sesjon",
        same_site="lax",
        https_only=settings.https_only,  # SEC-2
        max_age=60 * 60 * 24 * 14,
    )
    leggtil_sikkerheit(app)
    app.mount("/static", StaticFiles(directory=str(MAL_MAPPE.parent / "static")), name="static")

    from minmat.web.ruter import forbruk, innboks, konto, lager, malform, skann

    for modul in (konto, lager, forbruk, innboks, skann, malform):
        app.include_router(modul.ruter)

    @app.exception_handler(IkkjeInnlogga)
    def _ikkje_innlogga(request: Request, _exc: IkkjeInnlogga):
        return vidare("/logg-inn")

    @app.exception_handler(OverflowError)
    def _for_stort_tal(request: Request, exc: OverflowError):  # SEC-6
        logger.warning("OverflowError på %s: %s", request.url.path, exc)  # K11: ikkje gøym feil
        return side(request, "feil.html", status_code=404, melding="Fann ikkje det du leita etter.")

    @app.exception_handler(IkkjeFunne)
    def _ikkje_funne(request: Request, exc: IkkjeFunne):
        return side(request, "feil.html", status_code=404, melding=exc.melding)

    return app


def __getattr__(namn: str):
    """`uvicorn minmat.main:app` lagar appen ved første oppslag."""
    if namn == "app":
        global app
        app = lag_app()
        return app
    raise AttributeError(namn)
