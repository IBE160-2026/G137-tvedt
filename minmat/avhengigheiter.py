"""FastAPI-avhengigheiter: db-økt, innlogga brukar og val av adapterar (AD-6, AD-9).

Adapterar blir valde BERRE her.
"""
from __future__ import annotations

from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from minmat.config import Settings
from minmat.data.modellar import Brukar
from minmat.porter import EpostSendar, KiTolkar


class IkkjeInnlogga(Exception):
    """Fanga i main.py og gjort om til redirect til /logg-inn."""


def hent_settings(request: Request) -> Settings:
    return request.app.state.settings


def hent_okt(request: Request) -> Iterator[Session]:
    okt = request.app.state.oktfabrikk()
    try:
        yield okt
    finally:
        okt.close()


def krev_brukar(request: Request, okt: Session = Depends(hent_okt)) -> Brukar:
    brukar_id = request.session.get("brukar_id")
    brukar = okt.get(Brukar, brukar_id) if isinstance(brukar_id, int) else None
    if brukar is None:
        raise IkkjeInnlogga()
    return brukar


def hent_ki(request: Request) -> KiTolkar:
    settings: Settings = request.app.state.settings
    if settings.ai_mode == "live":
        from minmat.adapterar.ki_gemini import GeminiKiTolkar

        return GeminiKiTolkar(settings.gemini_api_key or "", settings.gemini_model)
    from minmat.adapterar.ki_mock import MockKiTolkar

    return MockKiTolkar(settings.testdata_dir)


def hent_sendar(request: Request, okt: Session = Depends(hent_okt)) -> EpostSendar:
    settings: Settings = request.app.state.settings
    if settings.email_mode == "smtp":
        from minmat.adapterar.epost_smtp import SmtpEpostSendar

        return SmtpEpostSendar(settings)
    from minmat.adapterar.epost_log import LoggEpostSendar

    sendar = LoggEpostSendar(okt)
    sendar.base_url = settings.base_url  # lenkja i varselet følgjer BASE_URL
    return sendar
