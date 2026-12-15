"""Konto og innlogging (FR-1, AD-9)."""
from __future__ import annotations

import re
from datetime import timedelta

import bcrypt
from sqlalchemy import select
from sqlalchemy.orm import Session

from minmat import klokke, tekstar
from minmat.data.modellar import Brukar
from minmat.domene.feil import DomeneFeil

MIN_PASSORD = 8
MAKS_PASSORD_BYTE = 72  # S8: bcrypt avviser lengre passord
MAKS_FEIL = 5  # S2
SPERRETID = timedelta(minutes=5)
_EPOST = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# S2: feilforsøk per e-post i minnet. Godt nok for lokal køyring.
_feilforsok: dict[str, list] = {}


def normaliser_epost(epost: str) -> str:
    """B12: trim og små bokstavar."""
    return (epost or "").strip().lower()


from pathlib import Path

_VANLEGE = {
    l.strip() for l in (Path(__file__).resolve().parent.parent / "data" / "vanlege_passord.txt").read_text(
        encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")
}


_ORD_OG_AARSTAL = re.compile(r"^[a-zæøå]+[._-]?(19|20)\d{2}[!.]?$")


def er_svakt(passord: str, epost: str = "") -> bool:
    """SEC-1: passordet er svakt når det
    - står på lista over vanlege eller lekte passord,
    - har berre eitt eller to ulike teikn (t.d. «abababab»),
    - er eit ord pluss årstal (t.d. «passord2026», «sommar2025»), eller
    - inneheld namnet framfor @ i e-postadressa (t.d. «ingrid123» for ingrid@…).
    """
    p = (passord or "").lower()
    if p in _VANLEGE or len(set(p)) <= 2 or _ORD_OG_AARSTAL.match(p):
        return True
    namn = (epost or "").split("@")[0].lower()
    return len(namn) >= 3 and namn in p


def _sjekk_passord(passord: str) -> bytes:
    data = (passord or "").encode("utf-8")
    if len(data) > MAKS_PASSORD_BYTE:
        raise DomeneFeil(tekstar.PASSORD_LANGT)
    return data


def registrer(okt: Session, epost: str, passord: str) -> Brukar:
    epost = normaliser_epost(epost)
    if not _EPOST.match(epost) or len(epost) > 254:
        raise DomeneFeil(tekstar.EPOST_UGYLDIG)
    if len(passord or "") < MIN_PASSORD:
        raise DomeneFeil(tekstar.PASSORD_KORT)
    data = _sjekk_passord(passord)
    if er_svakt(passord, epost):
        raise DomeneFeil(tekstar.PASSORD_SVAKT)
    if okt.scalar(select(Brukar).where(Brukar.epost == epost)):
        raise DomeneFeil(tekstar.EPOST_FINST)
    brukar = Brukar(epost=epost, passord_hash=bcrypt.hashpw(data, bcrypt.gensalt()).decode())
    okt.add(brukar)
    okt.commit()
    return brukar


def _er_sperra(epost: str) -> bool:
    grense = klokke.no() - SPERRETID
    forsok = [t for t in _feilforsok.get(epost, []) if t > grense]
    _feilforsok[epost] = forsok
    return len(forsok) >= MAKS_FEIL


def logg_inn(okt: Session, epost: str, passord: str) -> Brukar:
    epost = normaliser_epost(epost)
    if _er_sperra(epost):
        raise DomeneFeil(tekstar.FOR_MANGE_FORSOK)
    data = _sjekk_passord(passord)
    brukar = okt.scalar(select(Brukar).where(Brukar.epost == epost))
    if brukar is None or not bcrypt.checkpw(data, brukar.passord_hash.encode()):
        _feilforsok.setdefault(epost, []).append(klokke.no())
        raise DomeneFeil(tekstar.FEIL_INNLOGGING)
    _feilforsok.pop(epost, None)
    return brukar


def nullstill_sperrer() -> None:
    """Berre for testar."""
    _feilforsok.clear()
