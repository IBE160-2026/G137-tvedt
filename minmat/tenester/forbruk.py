"""Forbruk med vanlege ord (FR-15 til FR-18, story 3.1–3.4).

Tolking går via porten `KiTolkar` (AD-6), kopling og omrekning via `domene.forbruk_tolking`,
og all endring av beholdning via `lager.juster` (AD-2). Alle oppslag tek `brukar_id` (AD-5).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.data.modellar import Forbrukshending, Katalogvare, Vare
from minmat.domene import forbruk_tolking
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.domene.mengd import formater_mengd, formater_tal, les_mengd
from minmat.domene.reglar import USIKKER_TERSKEL, er_lita
from minmat.porter import EpostSendar, KiTolkar
from minmat.tenester import lager

ANTAL_SISTE = 5


@dataclass
class Resultat:
    """Forbruket er registrert (eller vara var alt 0). `meldingar` blir viste som statuslinjer."""

    meldingar: list[str]
    hending_id: int | None = None


@dataclass
class Stadfesting:
    """Lageret er ikkje endra. Brukaren må velje vare og/eller stadfeste mengda (FR-17)."""

    tekst: str
    grunn: str
    kandidatar: list[Vare]
    vare_id: int | None = None
    mengd: str = ""  # førehandsutfylt mengd i vara si eining, t.d. «0,1»
    sett_til_null: bool = False
    alle_varer: list[Vare] = field(default_factory=list)


def _sjekk_tekst(tekst: str) -> str:
    tekst = (tekst or "").strip()
    if not tekst:
        raise DomeneFeil(tekstar.FORBRUK_TOM)
    if len(tekst) > forbruk_tolking.MAKS_TEKST:  # B13
        raise DomeneFeil(tekstar.FORBRUK_FOR_LANG)
    return tekst


def _namn_og_alias(okt: Session, varer: list[Vare]) -> list[tuple[int, list[str]]]:
    ut = []
    for vare in varer:
        namna = [vare.namn]
        if vare.katalogvare_id:
            katalogvare = okt.get(Katalogvare, vare.katalogvare_id)
            if katalogvare and katalogvare.alias:
                namna += [a for a in katalogvare.alias.split("|") if a.strip()]
        ut.append((vare.id, namna))
    return ut


def registrer(okt: Session, brukar_id: int, tekst: str, ki: KiTolkar, sendar: EpostSendar | None) -> Resultat | Stadfesting:
    """Tolk meldinga og trekk frå, eller returner eit stadfestingskort utan å endre noko."""
    tekst = _sjekk_tekst(tekst)
    varer = lager.list_varer(okt, brukar_id)
    if not varer:  # K2: før KI-kallet, så ingenting blir sendt ut for eit tomt lager
        raise DomeneFeil(tekstar.FORBRUK_TOMT_LAGER)
    namn = [v.namn for v in varer]
    # K2 / FR-15: regelmønster utan KI først. KI-tolkaren blir berre spurd når reglane ikkje forstår.
    forslag = forbruk_tolking.tolk_med_reglar(tekst, namn) or ki.tolk_forbruk(tekst, namn)
    if forslag is None:
        raise DomeneFeil(tekstar.FORBRUK_IKKJE_FORSTATT)
    if forslag.mengd_milli is not None and forslag.mengd_milli <= 0 and not forslag.sett_til_null:
        raise DomeneFeil(tekstar.FORBRUK_NULL)  # B3

    ider = forbruk_tolking.finn_kandidatar(forslag.varenamn, _namn_og_alias(okt, varer))
    kandidatar = [v for v in varer if v.id in ider]

    def kort(grunn: str, vare: Vare | None, mengd_milli: int | None) -> Stadfesting:
        return Stadfesting(
            tekst=tekst,
            grunn=grunn,
            kandidatar=kandidatar or varer,
            vare_id=vare.id if vare else None,
            mengd="" if mengd_milli is None else formater_tal(mengd_milli),
            sett_til_null=forslag.sett_til_null,
            alle_varer=varer,
        )

    if len(kandidatar) != 1:
        grunn = tekstar.STADFEST_FLEIRE if kandidatar else tekstar.STADFEST_INGI.format(namn=forslag.varenamn)
        mengd = None
        einingar = {v.eining for v in kandidatar}
        if forslag.mengd_milli is not None and len(einingar) == 1:
            mengd = forbruk_tolking.til_basiseining(forslag.mengd_milli, forslag.eining, einingar.pop())
        elif forslag.mengd_milli is not None and forslag.eining is None:
            mengd = forslag.mengd_milli
        return kort(grunn, None, mengd)

    vare = kandidatar[0]
    if forslag.sett_til_null:
        return _trekk(okt, vare, tekst, None, sendar)
    if forslag.mengd_milli is None or forslag.sikkerheit < USIKKER_TERSKEL:
        if forslag.mengd_milli is not None:  # K3: vis forslaget i eininga til vara (200 g -> 0,2 kg)
            mengd = forbruk_tolking.til_basiseining(forslag.mengd_milli, forslag.eining, vare.eining)
        else:
            mengd = forbruk_tolking.vag_mengd(vare.eining)
        return kort(tekstar.STADFEST_VAG, vare, mengd)
    if forslag.eining is None and vare.eining == "kg" and vare.katalogvare_id:
        # Einingsregelen: «åt 1 banan» på ei kg-vare er stykk, ikkje kg.
        # Foreslå stykk × vekt per stykk, og spør alltid (aldri stille trekk).
        katalogvare = okt.get(Katalogvare, vare.katalogvare_id)
        if katalogvare is not None:
            return kort(tekstar.STADFEST_STYKK, vare, forslag.mengd_milli * katalogvare.pakning_milli // 1000)
    mengd_milli = forbruk_tolking.til_basiseining(forslag.mengd_milli, forslag.eining, vare.eining)
    if mengd_milli is None:  # B6: eininga passar ikkje
        return kort(tekstar.STADFEST_EINING.format(eining=vare.eining), vare, None)
    if mengd_milli <= 0:
        raise DomeneFeil(tekstar.FORBRUK_NULL)
    return _trekk(okt, vare, tekst, mengd_milli, sendar)


def stadfest(
    okt: Session,
    brukar_id: int,
    tekst: str,
    vare_id: int,
    mengd: str | None,
    sett_til_null: bool,
    sendar: EpostSendar | None,
) -> Resultat:
    """Brukaren har valt vare og mengd på stadfestingskortet (FR-17)."""
    tekst = _sjekk_tekst(tekst)
    vare = lager.hent_vare(okt, brukar_id, vare_id)  # AD-5: feil eigar gir 404
    if sett_til_null:
        return _trekk(okt, vare, tekst, None, sendar)
    mengd_milli = les_mengd(mengd, tillat_null=False)
    return _trekk(okt, vare, tekst, mengd_milli, sendar)


def _trekk(okt: Session, vare: Vare, tekst: str, mengd_milli: int | None, sendar: EpostSendar | None) -> Resultat:
    """Trekk `mengd_milli` frå (None = set til 0) og lagre hendinga med faktisk trekt mengd (AD-2)."""
    namn, eining = vare.namn, vare.eining
    for_ = vare.beholdning_milli
    if for_ == 0:  # B4: ingenting å trekkje, ingen hending og ingen ny e-post
        return Resultat([tekstar.FORBRUK_ALT_NULL.format(namn=namn, eining=eining)])
    varsla_for = vare.varsel_sendt
    if mengd_milli is None:
        endring = lager.juster(okt, vare, sett_til_milli=0, sendar=sendar)
    else:
        endring = lager.juster(okt, vare, delta_milli=-mengd_milli, sendar=sendar)
    trekt = -endring
    hending = Forbrukshending(brukar_id=vare.brukar_id, vare_id=vare.id, tekst=tekst[:500], trekt_milli=trekt)
    okt.add(hending)
    okt.commit()

    meldingar = [
        tekstar.FORBRUK_ENDRING.format(
            namn=namn, for_=formater_tal(for_), etter=formater_mengd(vare.beholdning_milli, eining)
        )
    ]
    if mengd_milli is not None and trekt < mengd_milli:  # F3
        hadde = f"{formater_tal(for_)} {namn.lower()}" if eining == "stk" else f"{formater_mengd(for_, eining)} {namn.lower()}"
        meldingar.append(tekstar.FORBRUK_AVVIK.format(hadde=hadde, namn=namn))
    if er_lita(vare.beholdning_milli, vare.grense_milli):
        mal = tekstar.FORBRUK_LITA_SENDT if vare.varsel_sendt and not varsla_for else tekstar.FORBRUK_LITA
        meldingar.append(mal.format(namn=namn, mengd=formater_mengd(vare.beholdning_milli, eining)))
    return Resultat(meldingar, hending.id)


def siste(okt: Session, brukar_id: int, antal: int = ANTAL_SISTE) -> list[Forbrukshending]:
    """Dei siste forbrukshendingane til brukaren, nyaste først (story 3.4)."""
    return list(
        okt.scalars(
            select(Forbrukshending)
            .where(Forbrukshending.brukar_id == brukar_id)
            .order_by(Forbrukshending.id.desc())
            .limit(antal)
        )
    )


def angre(okt: Session, brukar_id: int, hending_id: int, sendar: EpostSendar | None) -> str:
    """Angre den siste hendinga: legg tilbake akkurat det som blei trekt (FR-18, AD-2, B10)."""
    hending = okt.scalar(
        select(Forbrukshending).where(Forbrukshending.id == hending_id, Forbrukshending.brukar_id == brukar_id)
    )
    if hending is None:
        raise IkkjeFunne(tekstar.ANGRE_FINST_IKKJE)
    nyaste = siste(okt, brukar_id, 1)
    if not nyaste or nyaste[0].id != hending.id:
        raise DomeneFeil(tekstar.ANGRE_BERRE_SISTE)
    vare = lager.hent_vare(okt, brukar_id, hending.vare_id)
    lager.juster(okt, vare, delta_milli=hending.trekt_milli, sendar=sendar)
    okt.delete(hending)
    okt.commit()
    return tekstar.ANGRA.format(namn=vare.namn, mengd=formater_mengd(vare.beholdning_milli, vare.eining))
