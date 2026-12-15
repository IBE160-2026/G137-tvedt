"""Kvitteringar: opplasting, kopling, retting og godkjenning (story 5.3–5.5).

All endring av lageret går via `lager.finn_eller_opprett` og `lager.juster` (AD-2).
Alle oppslag er avgrensa til brukaren (AD-5). Brukaren kjem alltid frå sesjonen (P2).
"""
from __future__ import annotations

import hashlib
import logging
import re
import secrets
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from minmat import klokke, tekstar
from minmat.data.modellar import Katalogvare, Kvittering, Kvitteringslinje, LaertAlias, Vare
from minmat.domene import kopling
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.domene.mengd import les_mengd
from minmat.domene.reglar import (
    KVITTERING_GODKJEND,
    KVITTERING_TIL_GODKJENNING,
    LINJE_FORESLATT,
    LINJE_FORKASTA,
    LINJE_GODKJEND,
    LINJE_USIKKER,
)
from minmat.porter import EpostSendar, KiTolkar, RaaLinje
from minmat.tenester import lager

logger = logging.getLogger(__name__)

MAKS_BYTE = 10 * 1024 * 1024
BIT = 64 * 1024
_MAGI = {b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png"}
FILNAMN = re.compile(r"^[0-9a-f]{32}\.(jpg|png)$")


@dataclass(frozen=True)
class Opplasting:
    filnamn: str  # tilfeldig namn i uploads_dir
    sha256: str


# --- Opplasting (5.3) -------------------------------------------------------


def sjekk_filnamn(filnamn: str | None) -> None:
    """Avvis filnamn med stiteikn (`../`, `/`, `\\`). Namnet blir aldri brukt til lagring."""
    namn = filnamn or ""
    if not namn.strip():
        raise DomeneFeil(tekstar.KV_VEL_FIL)
    if "/" in namn or "\\" in namn or ".." in namn or "\x00" in namn:
        raise DomeneFeil(tekstar.KV_UGYLDIG_FILNAMN)


def lagre_opplasting(les_bit: Callable[[int], bytes], uploads_dir: Path) -> Opplasting:
    """Les fila i bitar, sjekk dei første bytane (S5) og stopp ved 10 MB.

    Fila blir lagra med eit tilfeldig namn i `uploads_dir`. Ved feil blir ho sletta.
    """
    uploads_dir.mkdir(parents=True, exist_ok=True)
    første = les_bit(BIT)
    if not første:
        raise DomeneFeil(tekstar.KV_VEL_FIL)
    while len(første) < 4:
        meir = les_bit(BIT)
        if not meir:
            break
        første += meir
    ending = next((e for m, e in _MAGI.items() if første.startswith(m)), None)
    if ending is None:
        raise DomeneFeil(tekstar.KV_FEIL_FILTYPE)
    filnamn = secrets.token_hex(16) + ending
    sti = uploads_dir / filnamn
    h = hashlib.sha256()
    storleik = 0
    try:
        with sti.open("xb") as f:
            bit = første
            while bit:
                storleik += len(bit)
                if storleik > MAKS_BYTE:
                    raise DomeneFeil(tekstar.KV_FOR_STOR)
                h.update(bit)
                f.write(bit)
                bit = les_bit(BIT)
    except BaseException:
        sti.unlink(missing_ok=True)
        raise
    return Opplasting(filnamn, h.hexdigest())


def bildesti(uploads_dir: Path, filnamn: str) -> Path:
    """Trygg sti til eit opplasta bilde. Berre namn vi sjølv har laga, blir godtekne."""
    if not FILNAMN.match(filnamn or ""):
        raise DomeneFeil(tekstar.KV_INGEN_VENTANDE)
    return uploads_dir / filnamn


def ventande_opplasting(uploads_dir: Path, filnamn: str | None) -> Opplasting:
    """Opplasting som venta på val etter åtvaring om dobbel opplasting (B8)."""
    sti = bildesti(uploads_dir, filnamn or "")
    if not sti.is_file():
        raise DomeneFeil(tekstar.KV_INGEN_VENTANDE)
    return Opplasting(sti.name, hashlib.sha256(sti.read_bytes()).hexdigest())


def slett_bilde(uploads_dir: Path, filnamn: str | None) -> bool:
    """Slett bildet. Feil blir logga, ikkje kasta (M8). Gir True når fila er borte."""
    if not filnamn:
        return True
    try:
        bildesti(uploads_dir, filnamn).unlink(missing_ok=True)
        return True
    except (OSError, DomeneFeil) as e:
        logger.error("Klarte ikkje å slette kvitteringsbildet %s: %s", filnamn, e)
        return False


def er_lasta_opp_før(okt: Session, brukar_id: int, sha256: str) -> bool:
    """B8: same bilde er lasta opp før av same brukar."""
    return (
        okt.scalar(select(Kvittering.id).where(Kvittering.brukar_id == brukar_id, Kvittering.sha256 == sha256))
        is not None
    )


def katalog(okt: Session) -> list[kopling.KatalogInnslag]:
    return [
        kopling.KatalogInnslag(
            id=k.id,
            namn=k.namn,
            kategori=k.kategori,
            eining=k.eining,
            pakning_milli=k.pakning_milli,
            alias=tuple(a for a in (k.alias or "").split("|") if a.strip()),
        )
        for k in okt.scalars(select(Katalogvare).order_by(Katalogvare.id))
    ]


def laerte_alias(okt: Session, brukar_id: int) -> dict[str, str]:
    rader = okt.scalars(select(LaertAlias).where(LaertAlias.brukar_id == brukar_id))
    return {r.tekst: r.katalogvare_id for r in rader}


def les_og_opprett(
    okt: Session, brukar_id: int, ki: KiTolkar, uploads_dir: Path, opplasting: Opplasting
) -> Kvittering | None:
    """Les bildet med KI-tolkaren og lag kvitteringa. Gir None når ingen linjer blir funne.

    Ved feil eller ingen linjer blir bildet sletta. Unntak frå KI-en blir sende vidare.
    """
    sti = bildesti(uploads_dir, opplasting.filnamn)
    try:
        raa = ki.les_kvittering(sti.read_bytes())
    except BaseException:
        slett_bilde(uploads_dir, opplasting.filnamn)
        raise
    if not raa:
        slett_bilde(uploads_dir, opplasting.filnamn)
        return None
    return opprett(okt, brukar_id, opplasting, raa)


def opprett(okt: Session, brukar_id: int, opplasting: Opplasting, raa: list[RaaLinje]) -> Kvittering:
    kat = katalog(okt)
    alias = laerte_alias(okt, brukar_id)
    kv = Kvittering(
        brukar_id=brukar_id,
        status=KVITTERING_TIL_GODKJENNING,
        bilde_sti=opplasting.filnamn,
        sha256=opplasting.sha256,
    )
    for nr, linje in enumerate(raa, start=1):
        k = kopling.kople_linje(linje.tekst, linje.antal, kat, alias, ki_sikkerheit=linje.sikkerheit)
        kv.linjer.append(
            Kvitteringslinje(
                linjenr=nr,
                tekst=(linje.tekst or "")[:200],
                antal=linje.antal,
                katalogvare_id=k.katalogvare_id,
                mengd_milli=k.mengd_milli,
                eining=k.eining,
                sikkerheit=k.sikkerheit,
                status=k.status,
            )
        )
    okt.add(kv)
    okt.commit()
    return kv


# --- Oppslag (5.4) ----------------------------------------------------------


def hent(okt: Session, brukar_id: int, kvittering_id: int) -> Kvittering:
    kv = okt.scalar(select(Kvittering).where(Kvittering.id == kvittering_id, Kvittering.brukar_id == brukar_id))
    if kv is None:
        raise IkkjeFunne()
    return kv


def list_ventande(okt: Session, brukar_id: int) -> list[Kvittering]:
    return list(
        okt.scalars(
            select(Kvittering)
            .where(Kvittering.brukar_id == brukar_id, Kvittering.status == KVITTERING_TIL_GODKJENNING)
            .order_by(Kvittering.oppretta.desc())
        )
    )


def katalog_gruppert(okt: Session) -> dict[str, list[Katalogvare]]:
    """Katalogvarer per kategori, til vareveljaren."""
    grupper: dict[str, list[Katalogvare]] = defaultdict(list)
    for k in okt.scalars(select(Katalogvare).order_by(Katalogvare.kategori, Katalogvare.namn)):
        grupper[k.kategori].append(k)
    return dict(grupper)


@dataclass(frozen=True)
class Oversikt:
    treng_svar: list[Kvitteringslinje]
    klare: list[Kvitteringslinje]
    forkasta: list[Kvitteringslinje]
    nye_varer: int
    aukar: int
    namn: dict[str, str]  # katalog-id -> namn


def oversikt(okt: Session, brukar_id: int, kv: Kvittering) -> Oversikt:
    treng = [l for l in kv.linjer if l.status == LINJE_USIKKER]
    klare = [l for l in kv.linjer if l.status in (LINJE_FORESLATT, LINJE_GODKJEND)]
    forkasta = [l for l in kv.linjer if l.status == LINJE_FORKASTA]
    ids = {l.katalogvare_id for l in klare if l.katalogvare_id}
    finst = set(
        okt.scalars(select(Vare.katalogvare_id).where(Vare.brukar_id == brukar_id, Vare.katalogvare_id.in_(ids)))
    )
    alle_ids = {l.katalogvare_id for l in kv.linjer if l.katalogvare_id}
    namn = {k.id: k.namn for k in okt.scalars(select(Katalogvare).where(Katalogvare.id.in_(alle_ids)))}
    return Oversikt(treng, klare, forkasta, len(ids - finst), len(ids & finst), namn)


# --- Retting av linjer (5.4) ------------------------------------------------


def _hent_open_linje(okt: Session, brukar_id: int, kvittering_id: int, linje_id: int) -> Kvitteringslinje:
    kv = hent(okt, brukar_id, kvittering_id)
    linje = next((l for l in kv.linjer if l.id == linje_id), None)
    if linje is None:
        raise IkkjeFunne()
    if kv.status != KVITTERING_TIL_GODKJENNING:
        raise DomeneFeil(tekstar.KV_ALT_GODKJEND)
    return linje


def rett_linje(
    okt: Session, brukar_id: int, kvittering_id: int, linje_id: int, katalogvare_id: str, mengd: str
) -> None:
    """Endring av vare eller mengd gjer linja godkjend (UX: kvitteringslinje)."""
    linje = _hent_open_linje(okt, brukar_id, kvittering_id, linje_id)
    vare = okt.get(Katalogvare, katalogvare_id or "")
    if vare is None:
        raise DomeneFeil(tekstar.KV_VEL_VARE)
    linje.katalogvare_id = vare.id
    linje.eining = vare.eining
    linje.mengd_milli = les_mengd(mengd, tillat_null=False)
    linje.status = LINJE_GODKJEND
    okt.commit()


def godkjenn_linje(okt: Session, brukar_id: int, kvittering_id: int, linje_id: int) -> None:
    linje = _hent_open_linje(okt, brukar_id, kvittering_id, linje_id)
    if not linje.katalogvare_id or not linje.mengd_milli:
        raise DomeneFeil(tekstar.KV_VEL_VARE)
    linje.status = LINJE_GODKJEND
    okt.commit()


def forkast_linje(okt: Session, brukar_id: int, kvittering_id: int, linje_id: int) -> None:
    linje = _hent_open_linje(okt, brukar_id, kvittering_id, linje_id)
    linje.status = LINJE_FORKASTA
    okt.commit()


# --- Godkjenning (5.5) ------------------------------------------------------


def _laer_alias(okt: Session, brukar_id: int, linje: Kvitteringslinje, kat, alias: dict[str, str]) -> None:
    """FR-5: lagre retta linjer som lærte alias for brukaren."""
    forslag = kopling.kople_linje(linje.tekst, max(linje.antal, 1), kat, alias)
    if forslag.katalogvare_id == linje.katalogvare_id or not forslag.kjerne:
        return
    tekst = forslag.kjerne[:200]
    eksisterande = okt.scalar(select(LaertAlias).where(LaertAlias.brukar_id == brukar_id, LaertAlias.tekst == tekst))
    if eksisterande is None:
        okt.add(LaertAlias(brukar_id=brukar_id, tekst=tekst, katalogvare_id=linje.katalogvare_id))
    else:
        eksisterande.katalogvare_id = linje.katalogvare_id
    alias[tekst] = linje.katalogvare_id


def godkjenn(
    okt: Session, brukar_id: int, kvittering_id: int, uploads_dir: Path, sendar: EpostSendar | None = None
) -> int:
    """Legg linjene som er klare, til i lageret. Gir talet på linjer som er lagde til (F6, FR14)."""
    kv = hent(okt, brukar_id, kvittering_id)
    if kv.status != KVITTERING_TIL_GODKJENNING:
        raise DomeneFeil(tekstar.KV_ALT_GODKJEND)
    open_ = sum(1 for l in kv.linjer if l.status == LINJE_USIKKER)
    if open_:
        raise DomeneFeil(tekstar.KV_TRENG_SVAR.format(n=open_))
    # Berre éi godkjenning, også ved to samtidige førespurnader.
    teljar = okt.execute(
        update(Kvittering)
        .where(Kvittering.id == kv.id, Kvittering.status == KVITTERING_TIL_GODKJENNING)
        .values(status=KVITTERING_GODKJEND, godkjend_tid=klokke.no())
        .execution_options(synchronize_session=False)
    )
    if teljar.rowcount != 1:
        okt.rollback()
        raise DomeneFeil(tekstar.KV_ALT_GODKJEND)

    kat = katalog(okt)
    alias = laerte_alias(okt, brukar_id)
    lagt_til = 0
    for linje in kv.linjer:
        if linje.status not in (LINJE_FORESLATT, LINJE_GODKJEND):
            continue
        if not linje.katalogvare_id or not linje.mengd_milli:
            continue
        if linje.status == LINJE_GODKJEND:
            _laer_alias(okt, brukar_id, linje, kat, alias)
        vare = lager.finn_eller_opprett(okt, brukar_id, katalogvare_id=linje.katalogvare_id)
        lager.juster(okt, vare, delta_milli=linje.mengd_milli, sendar=sendar)
        linje.vare_id = vare.id
        linje.status = LINJE_GODKJEND
        lagt_til += 1
    okt.commit()
    okt.refresh(kv)

    if slett_bilde(uploads_dir, kv.bilde_sti):
        kv.bilde_sti = None
        okt.commit()
    return lagt_til


def rydd_gamle_bilete(okt: Session, uploads_dir: Path) -> int:
    """M8: slett bilete som er att etter godkjende kvitteringar. Meint for oppstart (main.py)."""
    sletta = 0
    for kv in okt.scalars(
        select(Kvittering).where(Kvittering.status == KVITTERING_GODKJEND, Kvittering.bilde_sti.is_not(None))
    ):
        if slett_bilde(uploads_dir, kv.bilde_sti):
            kv.bilde_sti = None
            sletta += 1
    # SEC-9: bilete frå kvitteringar som aldri blei godkjende, blir sletta etter 24 timar.
    # Linjene står att, så kvitteringa kan framleis godkjennast.
    grense = klokke.no() - timedelta(hours=24)
    for kv in okt.scalars(
        select(Kvittering).where(Kvittering.status != KVITTERING_GODKJEND, Kvittering.bilde_sti.is_not(None))
    ):
        oppretta = kv.oppretta if kv.oppretta.tzinfo else kv.oppretta.replace(tzinfo=timezone.utc)
        if oppretta < grense and slett_bilde(uploads_dir, kv.bilde_sti):
            kv.bilde_sti = None
            sletta += 1
    okt.commit()
    # K6: filer som ingen kvittering viser til (dobbelopplasting som aldri blei avgjort, krasj)
    i_bruk = set(okt.scalars(select(Kvittering.bilde_sti).where(Kvittering.bilde_sti.is_not(None))))
    if uploads_dir.is_dir():
        for fil in uploads_dir.iterdir():
            if FILNAMN.match(fil.name) and fil.name not in i_bruk:
                endra = datetime.fromtimestamp(fil.stat().st_mtime, tz=timezone.utc)
                if endra < grense and slett_bilde(uploads_dir, fil.name):
                    sletta += 1
    return sletta
