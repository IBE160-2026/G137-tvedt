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

logger = logging.getLogger("minmat")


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
        https_only=False,
        max_age=60 * 60 * 24 * 14,
    )
    app.mount("/static", StaticFiles(directory=str(MAL_MAPPE.parent / "static")), name="static")

    from minmat.web.ruter import forbruk, innboks, konto, lager, skann

    for modul in (konto, lager, forbruk, innboks, skann):
        app.include_router(modul.ruter)

    @app.exception_handler(IkkjeInnlogga)
    def _ikkje_innlogga(request: Request, _exc: IkkjeInnlogga):
        return vidare("/logg-inn")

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
