"""Ruter for skanning og godkjenning av kvitteringar (story 5.3–5.5). Ingen forretningsreglar her (AD-1)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.adapterar.mock_kvittering import UkjendKvittering, eksempelbilete
from minmat.avhengigheiter import hent_ki, hent_okt, hent_sendar, hent_settings, krev_brukar
from minmat.config import Settings
from minmat.data.modellar import Brukar
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.domene.reglar import KVITTERING_GODKJEND
from minmat.porter import EpostSendar, KiTolkar
from minmat.tenester import kvittering
from minmat.web.felles import flash, side, vidare

ruter = APIRouter()
VENTANDE = "ventande_kvittering"


def _eksempel(settings: Settings) -> list[str]:
    if settings.ai_mode != "mock":
        return []
    return [p.parent.name for p in eksempelbilete(settings.testdata_dir)]


def _skann_side(request: Request, brukar: Brukar, okt: Session, settings: Settings, status_code: int = 200, **ekstra):
    ekstra.setdefault("feil", None)
    ekstra.setdefault("ingen_linjer", False)
    ekstra.setdefault("berre_eksempel", False)
    ekstra.setdefault("dobbel", False)
    return side(
        request,
        "skann.html",
        status_code=status_code,
        brukar=brukar,
        aktiv="skann",
        eksempel=_eksempel(settings),
        ventande=kvittering.list_ventande(okt, brukar.id),
        **ekstra,
    )


@ruter.get("/skann")
def skann_side(
    request: Request,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    settings: Settings = Depends(hent_settings),
):
    dobbel = request.session.get(VENTANDE) is not None
    return _skann_side(request, brukar, okt, settings, dobbel=dobbel)


def _les_og_vis(request, brukar, okt, settings, ki, opplasting: kvittering.Opplasting):
    try:
        kv = kvittering.les_og_opprett(okt, brukar.id, ki, settings.uploads_dir, opplasting)
    except UkjendKvittering:
        return _skann_side(request, brukar, okt, settings, status_code=400, berre_eksempel=True)
    except DomeneFeil as e:
        return _skann_side(request, brukar, okt, settings, status_code=400, feil=e.melding)
    if kv is None:
        return _skann_side(request, brukar, okt, settings, ingen_linjer=True)
    return vidare(f"/kvittering/{kv.id}")


@ruter.post("/skann")
def last_opp(
    request: Request,
    fil: UploadFile | None = File(None),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    settings: Settings = Depends(hent_settings),
    ki: KiTolkar = Depends(hent_ki),
):
    try:
        if fil is None:
            raise DomeneFeil(tekstar.KV_VEL_FIL)
        kvittering.sjekk_filnamn(fil.filename)
        opplasting = kvittering.lagre_opplasting(fil.file.read, settings.uploads_dir)
    except DomeneFeil as e:
        return _skann_side(request, brukar, okt, settings, status_code=400, feil=e.melding)
    gammal = request.session.pop(VENTANDE, None)
    if gammal:
        kvittering.slett_bilde(settings.uploads_dir, gammal)
    if kvittering.er_lasta_opp_før(okt, brukar.id, opplasting.sha256):
        request.session[VENTANDE] = opplasting.filnamn  # B8: brukaren vel å halde fram eller avbryte
        return vidare("/skann")
    return _les_og_vis(request, brukar, okt, settings, ki, opplasting)


@ruter.post("/skann/hald-fram")
def hald_fram(
    request: Request,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    settings: Settings = Depends(hent_settings),
    ki: KiTolkar = Depends(hent_ki),
):
    filnamn = request.session.pop(VENTANDE, None)
    try:
        opplasting = kvittering.ventande_opplasting(settings.uploads_dir, filnamn)
    except DomeneFeil as e:
        flash(request, e.melding)
        return vidare("/skann")
    return _les_og_vis(request, brukar, okt, settings, ki, opplasting)


@ruter.post("/skann/avbryt")
def avbryt(request: Request, brukar: Brukar = Depends(krev_brukar), settings: Settings = Depends(hent_settings)):
    filnamn = request.session.pop(VENTANDE, None)
    if filnamn:
        kvittering.slett_bilde(settings.uploads_dir, filnamn)
    flash(request, tekstar.KV_AVBROTEN)
    return vidare("/skann")


@ruter.get("/skann/eksempel/{namn}")
def eksempelfil(namn: str, brukar: Brukar = Depends(krev_brukar), settings: Settings = Depends(hent_settings)):
    """Last ned ei eksempelkvittering. Berre namn frå lista blir godtekne (ingen stiteikn)."""
    if settings.ai_mode != "mock":
        raise IkkjeFunne()
    for sti in eksempelbilete(settings.testdata_dir):
        if sti.parent.name == namn:
            return FileResponse(sti, filename=f"kvittering-{namn}{sti.suffix.lower()}")
    raise IkkjeFunne()


@ruter.get("/kvittering/{kvittering_id}")
def kvittering_side(
    request: Request, kvittering_id: int, brukar: Brukar = Depends(krev_brukar), okt: Session = Depends(hent_okt)
):
    kv = kvittering.hent(okt, brukar.id, kvittering_id)
    return side(
        request,
        "kvittering.html",
        brukar=brukar,
        aktiv="skann",
        kv=kv,
        o=kvittering.oversikt(okt, brukar.id, kv),
        katalog=kvittering.katalog_gruppert(okt),
        godkjend=kv.status == KVITTERING_GODKJEND,
    )


def _linje_handling(request: Request, okt: Session, kvittering_id: int, handling, melding: str):
    try:
        handling()
        flash(request, melding)
    except IkkjeFunne:
        raise
    except DomeneFeil as e:
        okt.rollback()
        flash(request, e.melding)
    return vidare(f"/kvittering/{kvittering_id}")


@ruter.post("/kvittering/{kvittering_id}/linje/{linje_id}/rett")
def rett_linje(
    request: Request,
    kvittering_id: int,
    linje_id: int,
    katalogvare_id: str = Form(""),
    mengd: str = Form(""),
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
):
    return _linje_handling(
        request,
        okt,
        kvittering_id,
        lambda: kvittering.rett_linje(okt, brukar.id, kvittering_id, linje_id, katalogvare_id, mengd),
        tekstar.KV_LINJE_RETTA,
    )


@ruter.post("/kvittering/{kvittering_id}/linje/{linje_id}/godkjenn")
def godkjenn_linje(
    request: Request,
    kvittering_id: int,
    linje_id: int,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
):
    return _linje_handling(
        request,
        okt,
        kvittering_id,
        lambda: kvittering.godkjenn_linje(okt, brukar.id, kvittering_id, linje_id),
        tekstar.KV_LINJE_GODKJEND,
    )


@ruter.post("/kvittering/{kvittering_id}/linje/{linje_id}/forkast")
def forkast_linje(
    request: Request,
    kvittering_id: int,
    linje_id: int,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
):
    return _linje_handling(
        request,
        okt,
        kvittering_id,
        lambda: kvittering.forkast_linje(okt, brukar.id, kvittering_id, linje_id),
        tekstar.KV_LINJE_FORKASTA,
    )


@ruter.post("/kvittering/{kvittering_id}/godkjenn")
def godkjenn(
    request: Request,
    kvittering_id: int,
    brukar: Brukar = Depends(krev_brukar),
    okt: Session = Depends(hent_okt),
    settings: Settings = Depends(hent_settings),
    sendar: EpostSendar = Depends(hent_sendar),
):
    try:
        antal = kvittering.godkjenn(okt, brukar.id, kvittering_id, settings.uploads_dir, sendar=sendar)
    except IkkjeFunne:
        raise
    except DomeneFeil as e:
        okt.rollback()
        flash(request, e.melding)
        return vidare(f"/kvittering/{kvittering_id}")
    flash(request, tekstar.KV_LAGT_TIL.format(n=antal))
    return vidare("/lager")
