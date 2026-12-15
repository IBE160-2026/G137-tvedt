"""Den einaste endringsvegen for lageret (AD-2), og oppslag avgrensa til brukaren (AD-5)."""
from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from minmat import tekstar
from minmat.data.modellar import Forbrukshending, Katalogvare, Kvitteringslinje, Vare
from minmat.domene.feil import DomeneFeil, IkkjeFunne
from minmat.domene.mengd import MAKS_MENGD_MILLI, les_mengd
from minmat.domene.reglar import EININGAR, er_lita
from minmat.porter import EpostSendar
from minmat.tenester import varsling


def hent_vare(okt: Session, brukar_id: int, vare_id: int) -> Vare:
    """Feil eigar gir same svar som ein ID som ikkje finst (AD-5)."""
    vare = okt.scalar(select(Vare).where(Vare.id == vare_id, Vare.brukar_id == brukar_id))
    if vare is None:
        raise IkkjeFunne()
    return vare


def list_varer(okt: Session, brukar_id: int) -> list[Vare]:
    return list(okt.scalars(select(Vare).where(Vare.brukar_id == brukar_id).order_by(Vare.namn)))


def finn_eller_opprett(
    okt: Session,
    brukar_id: int,
    *,
    katalogvare_id: str | None = None,
    namn: str | None = None,
    eining: str | None = None,
) -> Vare:
    """Den einaste måten å opprette ei vare på (AD-2). Gir eksisterande vare ved same katalogvare/namn."""
    if katalogvare_id:
        katalogvare = okt.get(Katalogvare, katalogvare_id)
        if katalogvare is None:
            raise DomeneFeil("Ukjend vare i katalogen.")
        vare = okt.scalar(
            select(Vare).where(Vare.brukar_id == brukar_id, Vare.katalogvare_id == katalogvare_id)
        )
        if vare is None:
            vare = Vare(
                brukar_id=brukar_id,
                katalogvare_id=katalogvare.id,
                namn=katalogvare.namn,
                kategori=katalogvare.kategori,
                eining=katalogvare.eining,
            )
            okt.add(vare)
            okt.flush()
        return vare
    namn = (namn or "").strip()
    if not namn or len(namn) > 120:
        raise DomeneFeil("Skriv eit varenamn (maks 120 teikn).")
    if eining not in EININGAR:
        raise DomeneFeil("Vel ei eining: stk, l, kg eller pakke.")
    # K4: samanlikn i Python med casefold, sidan SQLite lower() berre handterer ASCII (Ørret/ørret)
    vare = next(
        (
            v
            for v in okt.scalars(select(Vare).where(Vare.brukar_id == brukar_id, Vare.katalogvare_id.is_(None)))
            if v.namn.casefold() == namn.casefold()
        ),
        None,
    )
    if vare is None:
        vare = Vare(brukar_id=brukar_id, namn=namn, eining=eining)
        okt.add(vare)
        okt.flush()
    return vare


def juster(
    okt: Session,
    vare: Vare,
    *,
    delta_milli: int | None = None,
    sett_til_milli: int | None = None,
    sendar: EpostSendar | None = None,
) -> int:
    """Endre beholdninga. Klemmer til 0 og vurderer varsel (AD-2).

    Returnerer faktisk endring (negativ ved forbruk). Kallaren committar.
    """
    if (delta_milli is None) == (sett_til_milli is None):
        raise ValueError("Gi anten delta_milli eller sett_til_milli.")
    gammal = vare.beholdning_milli
    ny = sett_til_milli if sett_til_milli is not None else gammal + delta_milli
    ny = max(0, min(ny, MAKS_MENGD_MILLI))
    vare.beholdning_milli = ny
    varsling.vurder(okt, vare, sendar)
    okt.flush()
    return ny - gammal


def set_grense(okt: Session, vare: Vare, grense_milli: int, *, sendar: EpostSendar | None = None) -> None:
    """Endre grensa (AD-2). Vurderer varsel."""
    if grense_milli < 0:
        raise DomeneFeil("Grensa kan ikkje vere negativ.")
    vare.grense_milli = min(grense_milli, MAKS_MENGD_MILLI)
    varsling.vurder(okt, vare, sendar)
    okt.flush()


# --- Epic 2: manuell registrering, oversikt, endring og sletting (agent A) ---------------

ANNA_KATEGORI = "Anna"


class FeltFeil(DomeneFeil):
    """Domenefeil som høyrer til eitt bestemt skjemafelt (vist under feltet)."""

    def __init__(self, felt: str, melding: str):
        super().__init__(melding)
        self.felt = felt


@dataclass(frozen=True)
class Endring:
    vare: Vare
    gammal_milli: int
    ny_milli: int


@dataclass
class Lageroversikt:
    har_varer: bool
    sok: str
    lite: list[Vare] = field(default_factory=list)
    kategoriar: list[tuple[str, list[Vare]]] = field(default_factory=list)
    antal_lita_totalt: int = 0

    def er_lita(self, vare: Vare) -> bool:
        return er_lita(vare.beholdning_milli, vare.grense_milli)

    @property
    def antal_treff(self) -> int:
        return sum(len(varer) for _, varer in self.kategoriar)


def _kategorinokkel(kategori: str) -> tuple[bool, str]:
    """Alfabetisk, men «Anna» sist."""
    return (kategori == ANNA_KATEGORI, kategori.casefold())


def katalog_gruppert(okt: Session) -> list[tuple[str, list[Katalogvare]]]:
    """Katalogvarene gruppert per kategori, til vareveljaren (UX-DR7)."""
    grupper: dict[str, list[Katalogvare]] = {}
    for kv in okt.scalars(select(Katalogvare)):
        grupper.setdefault(kv.kategori, []).append(kv)
    return [
        (kategori, sorted(varer, key=lambda kv: kv.namn.casefold()))
        for kategori, varer in sorted(grupper.items(), key=lambda par: _kategorinokkel(par[0]))
    ]


def _les_felt(felt: str, tekst: str | None) -> int:
    try:
        return les_mengd(tekst)
    except DomeneFeil as e:
        raise FeltFeil(felt, e.melding) from None


def legg_til(
    okt: Session,
    brukar_id: int,
    *,
    katalogvare_id: str | None,
    namn: str | None,
    eining: str | None,
    mengd: str | None,
    sendar: EpostSendar | None = None,
) -> Endring:
    """Legg til ei vare for hand (story 2.2, FR-8). Finst vara, aukar beholdninga."""
    katalogvare_id = (katalogvare_id or "").strip() or None
    namn = (namn or "").strip()
    if katalogvare_id is None:
        if not namn:
            raise FeltFeil("vare", tekstar.VEL_VARE)
        if len(namn) > 120:
            raise FeltFeil("namn", tekstar.NAMN_FOR_LANGT)
        if eining not in EININGAR:
            raise FeltFeil("eining", tekstar.VEL_EINING)
    elif okt.get(Katalogvare, katalogvare_id) is None:
        raise FeltFeil("vare", tekstar.UKJEND_KATALOGVARE)
    delta = _les_felt("mengd", mengd)
    if katalogvare_id:
        vare = finn_eller_opprett(okt, brukar_id, katalogvare_id=katalogvare_id)
    else:
        vare = finn_eller_opprett(okt, brukar_id, namn=namn, eining=eining)
    gammal = vare.beholdning_milli or 0
    juster(okt, vare, delta_milli=delta, sendar=sendar)
    okt.commit()
    return Endring(vare, gammal, vare.beholdning_milli)


def oversikt(okt: Session, brukar_id: int, sok: str | None = None) -> Lageroversikt:
    """Lageroversikta (story 2.3): «Lite no» og varer per kategori, filtrert på søk.

    Søket skjer i Python med `casefold`, ikkje med SQL `LIKE`. Då treffer `%` og `_`
    berre seg sjølve (B9), og store og små bokstavar i æ, ø og å blir handsama rett.
    """
    sok = (sok or "").strip()
    alle = list_varer(okt, brukar_id)
    nal = sok.casefold()
    treff = [v for v in alle if nal in v.namn.casefold()] if sok else alle
    grupper: dict[str, list[Vare]] = {}
    for vare in treff:
        grupper.setdefault(vare.kategori or ANNA_KATEGORI, []).append(vare)
    return Lageroversikt(
        har_varer=bool(alle),
        sok=sok,
        lite=[v for v in treff if er_lita(v.beholdning_milli, v.grense_milli)],
        kategoriar=sorted(grupper.items(), key=lambda par: _kategorinokkel(par[0])),
        antal_lita_totalt=sum(1 for v in alle if er_lita(v.beholdning_milli, v.grense_milli)),
    )


def endre(
    okt: Session,
    brukar_id: int,
    vare_id: int,
    *,
    beholdning: str | None,
    grense: str | None,
    sendar: EpostSendar | None = None,
) -> tuple[Endring, int | None]:
    """Endre beholdning og grense frå Vare-sida (story 2.4). Begge felt blir validerte før endring.

    Returnerer endringa i beholdning og ny grense (None viss grensa er uendra).
    """
    vare = hent_vare(okt, brukar_id, vare_id)
    ny_beholdning = _les_felt("beholdning", beholdning)
    ny_grense = _les_felt("grense", grense)
    gammal = vare.beholdning_milli
    endra_grense = None
    if ny_grense != vare.grense_milli:  # K5: grensa først, utan sending
        set_grense(okt, vare, ny_grense, sendar=None)
        endra_grense = vare.grense_milli
    if ny_beholdning != gammal or endra_grense is not None:
        juster(okt, vare, sett_til_milli=ny_beholdning, sendar=sendar)  # vurderer varsel éin gong
    okt.commit()
    return Endring(vare, gammal, vare.beholdning_milli), endra_grense


def slett(okt: Session, brukar_id: int, vare_id: int) -> str:
    """Slett vara (story 2.4). Forbrukshendingane går med (cascade), kvitteringslinjer
    beheld teksten men mistar koplinga (B11). Returnerer namnet."""
    vare = hent_vare(okt, brukar_id, vare_id)
    namn = vare.namn
    okt.execute(update(Kvitteringslinje).where(Kvitteringslinje.vare_id == vare.id).values(vare_id=None))
    okt.execute(delete(Forbrukshending).where(Forbrukshending.vare_id == vare.id))
    okt.delete(vare)
    okt.commit()
    return namn
