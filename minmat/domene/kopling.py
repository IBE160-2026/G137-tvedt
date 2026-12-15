"""Kopling frå kvitteringstekst til katalogvare, mengd og status (AD-7, story 5.1).

Rein funksjon utan IO. Appen (tenester/kvittering.py) og målingsskriptet
(scripts/mal_kvitteringar.py, story 6.1) kallar same `kople_linje`.

Rekkjefølgje: lærte alias for brukaren → felles alias i katalogen.
Det lengste aliaset som står som heile ord i linja, vinn.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from minmat.domene.mengd import MAKS_MENGD_MILLI, MILLI
from minmat.domene.reglar import LINJE_FORESLATT, LINJE_FORKASTA, LINJE_USIKKER, USIKKER_TERSKEL

# Ord som tyder at linja ikkje er ei matvare (FR-12, B7).
# Linjer som ikkje er varer. Utvida 2026-12-15 etter første måling (6.1) med generelle
# ord frå norske kvitteringar (betalingsmåtar, kampanjar, avrunding), ikkje produktnamn.
FORKAST_ORD = (
    "PANT", "PANTEBONG", "RABATT", "MEDLEMSRABATT", "KAMPANJE", "KUPONG", "SUM", "TOTALT", "TOTAL",
    "BANKKORT", "BANKAXEPT", "VISA", "MASTERCARD", "AMEX", "VIPPS", "KORT", "KONTANT", "TILBAKE",
    "VEKSEL", "BETALT", "MVA", "AVRUNDING", "ØRESAVRUNDING", "GAVEKORT",
)
# Emballasje: berre forkast når linja ikkje òg er ei kjend vare («GULROT POSE 750G» er gulrot).
EMBALLASJE_ORD = ("POSE", "BÆREPOSE", "BÆREPOSAR", "PAPIRPOSE", "PLASTPOSE", "HANDLEPOSE")

# Sikkerheit når vara er kjend, men storleiken manglar eller ikkje passar eininga.
SIKKERHEIT_STORLEIK_USIKKER = 0.5

# Storleik på kvitteringa -> (basiseining, faktor til basiseininga)
_EININGAR: dict[str, tuple[str, Decimal]] = {
    "KG": ("kg", Decimal(1)),
    "G": ("kg", Decimal("0.001")),
    "L": ("l", Decimal(1)),
    "DL": ("l", Decimal("0.1")),
    "CL": ("l", Decimal("0.01")),
    "ML": ("l", Decimal("0.001")),
    "STK": ("stk", Decimal(1)),
    "PK": ("pakke", Decimal(1)),
    "PKN": ("pakke", Decimal(1)),
    "PAKKE": ("pakke", Decimal(1)),
}
_STORLEIK = re.compile(
    r"(?<![\w.,])(\d+(?:[.,]\d+)?)\s?(" + "|".join(sorted(_EININGAR, key=len, reverse=True)) + r")(?!\w)"
)


@dataclass(frozen=True)
class KatalogInnslag:
    """Éi vare i varekatalogen. `pakning_milli` er i basiseininga (AD-4)."""

    id: str
    namn: str
    kategori: str
    eining: str
    pakning_milli: int
    alias: tuple[str, ...] = ()


@dataclass(frozen=True)
class KoplaLinje:
    tekst: str  # normalisert
    antal: int
    katalogvare_id: str | None
    mengd_milli: int | None
    eining: str | None
    sikkerheit: float
    status: str  # LINJE_FORESLATT, LINJE_USIKKER eller LINJE_FORKASTA (forslag)
    kjerne: str  # teksten utan storleik, brukt som lært alias (FR-5)
    kjelde: str | None = None  # «laert», «felles» eller None


def normaliser(tekst: str) -> str:
    """Store bokstavar og samanslåtte mellomrom. Æ, Ø og Å blir bevarte (B14)."""
    return " ".join(str(tekst).upper().split())


def katalog_frå_rader(rader: Iterable[Mapping[str, str]]) -> list[KatalogInnslag]:
    """Lag katalog frå rader i data/varekatalog.csv (for målingsskriptet)."""
    from minmat.domene.mengd import les_mengd

    return [
        KatalogInnslag(
            id=r["id"],
            namn=r["namn"],
            kategori=r["kategori"],
            eining=r["eining"],
            pakning_milli=les_mengd(r["pakning"]),
            alias=tuple(a for a in (r.get("alias") or "").split("|") if a.strip()),
        )
        for r in rader
    ]


def _heilt_ord(alias: str, tekst: str) -> bool:
    if not alias or alias not in tekst:
        return False
    return re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", tekst) is not None


def _beste(kandidatar: Iterable[tuple[str, str]], tekst: str) -> tuple[str, str] | None:
    """Gi (katalog-id, alias) for det lengste aliaset som står som heile ord. Første vinn ved likt."""
    beste: tuple[str, str] | None = None
    for alias, katalogvare_id in kandidatar:
        if (beste is None or len(alias) > len(beste[1])) and _heilt_ord(alias, tekst):
            beste = (katalogvare_id, alias)
    return beste


def _felles_alias(katalog: Iterable[KatalogInnslag]) -> Iterable[tuple[str, str]]:
    for vare in katalog:
        yield normaliser(vare.namn), vare.id
        for alias in vare.alias:
            yield normaliser(alias), vare.id


_FLEIRPAKNING = re.compile(r"(?<![\w.,])(\d+)\s?X\s?(?=\d)")


def les_storleik(tekst: str) -> tuple[int, str] | None:
    """Siste storleik i linja, t.d. «1,5 L» -> (1500, «l»), «500G» -> (500, «kg»).

    Fleirpakning blir multiplisert: «2X150G» -> (300, «kg»).
    """
    norm = re.sub(r"(?<![\w.,])(\d+)\s?X\s?(\d)", r"\1 X \2", normaliser(tekst))  # «2X150G» -> «2 X 150G»
    treff = list(_STORLEIK.finditer(norm))
    if not treff:
        return None
    tal, eining = treff[-1].group(1), treff[-1].group(2)
    alle = list(_FLEIRPAKNING.finditer(norm[: treff[-1].start() + 1]))  # K13: siste NX framfor storleiken
    fleir = alle[-1] if alle else None
    gonger = int(fleir.group(1)) if fleir and fleir.end() == treff[-1].start() else 1
    try:
        verdi = Decimal(tal.replace(",", "."))
    except InvalidOperation:  # pragma: no cover - regex sikrar talet
        return None
    base, faktor = _EININGAR[eining]
    milli = int((verdi * faktor * MILLI).to_integral_value()) * gonger
    return (milli, base) if milli > 0 else None


def kjerne(tekst: str) -> str:
    """Teksten utan storleikar, t.d. «KYLL.FILET 400G» -> «KYLL.FILET»."""
    return normaliser(_STORLEIK.sub(" ", normaliser(tekst)))


def _er_forkast(tekst: str, antal: int, treff_alias: str | None) -> bool:
    """Negativt antal, eller eit forkast-ord som ikkje er del av vare-aliaset (t.d. «PANNEKAKEMIKS POSE»)."""
    if antal <= 0:
        return True
    if any(_heilt_ord(ord_, tekst) and not (treff_alias and _heilt_ord(ord_, treff_alias)) for ord_ in FORKAST_ORD):
        return True
    return treff_alias is None and any(_heilt_ord(ord_, tekst) for ord_ in EMBALLASJE_ORD)


def kople_linje(
    tekst: str,
    antal: int,
    katalog: Iterable[KatalogInnslag],
    alias: Mapping[str, str] | None = None,
    *,
    ki_sikkerheit: float = 1.0,
) -> KoplaLinje:
    """Kople éi kvitteringslinje (AD-7).

    `alias` er brukaren sine lærte alias: normalisert tekst -> katalog-id.
    `ki_sikkerheit` er sikkerheita KI-tolkaren gav linja.
    """
    norm = normaliser(tekst)
    kj = kjerne(norm)
    katalog = list(katalog)
    per_id = {v.id: v for v in katalog}
    laerte = ((normaliser(a), k) for a, k in (alias or {}).items() if k in per_id)
    kjelde = "laert"
    treff = _beste(laerte, norm)
    if treff is None:
        kjelde = "felles"
        treff = _beste(_felles_alias(katalog), norm)
    if _er_forkast(norm, antal, treff[1] if treff else None):
        return KoplaLinje(norm, antal, None, None, None, 1.0, LINJE_FORKASTA, kj)
    if treff is None:
        return KoplaLinje(norm, antal, None, None, None, 0.0, LINJE_USIKKER, kj)

    vare = per_id[treff[0]]
    storleik = les_storleik(norm)
    if vare.eining == "pakke":
        mengd, sikker = antal * MILLI, True  # pakke = antal
    elif storleik is not None and storleik[1] == vare.eining:
        mengd, sikker = storleik[0] * antal, True
    elif storleik is not None and storleik[1] == "pakke" and vare.eining == "stk":
        mengd, sikker = storleik[0] * antal, True  # «HVITLØK 3PK» = 3 stk
    else:
        mengd, sikker = vare.pakning_milli * antal, False
    mengd = min(mengd, MAKS_MENGD_MILLI)

    sikkerheit = min(1.0 if sikker else SIKKERHEIT_STORLEIK_USIKKER, max(0.0, min(ki_sikkerheit, 1.0)))
    status = LINJE_FORESLATT if sikkerheit >= USIKKER_TERSKEL else LINJE_USIKKER
    return KoplaLinje(norm, antal, vare.id, mengd, vare.eining, sikkerheit, status, kj, kjelde)
