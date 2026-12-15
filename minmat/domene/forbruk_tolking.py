"""Regelbasert tolking av forbruksmeldingar (story 3.1–3.3). Rein, utan IO.

`tolk_med_reglar` les strukturen i meldinga («brukte 2 egg», «drakk opp mjølka»,
«brukte litt ost») og returnerer eit `ForbrukForslag` der `varenamn` er namnet slik
det står i meldinga. Koplinga mot brukaren sine varer skjer i `finn_kandidatar`,
og omrekning av einingar i `til_basiseining`.
"""
from __future__ import annotations

import re
import unicodedata

from minmat.domene.feil import DomeneFeil
from minmat.domene.mengd import MILLI, les_mengd
from minmat.porter import ForbrukForslag

MAKS_TEKST = 500  # B13
VAG_SIKKERHEIT = 0.5

_VERB = r"(?:eg\s+|jeg\s+)?(?:brukte|brukt|bruka|åt|et|spiste|spist|drakk|drikk|tok|laga|laget|kokte|bakte)"  # 6.6: bokmål
_EINING = r"(?:g|gram|kg|kilo|ml|cl|dl|l|liter|stk|stykk|pk|pakke|pakkar|pakker)"
_TAL = r"\d+(?:[.,]\d{1,3})?"
_TALORD = {
    "ein": 1, "ei": 1, "eitt": 1, "eit": 1, "en": 1, "et": 1,
    "to": 2, "tre": 3, "fire": 4, "fem": 5, "seks": 6, "sju": 7, "åtte": 8, "ni": 9, "ti": 10,
}
_VAGE = (
    "litt", "noko", "nokre", "noen", "ein del", "mykje", "masse", "ein bit", "eit stykke",
    "ei skive", "ein skvett", "ein klatt",
    # 6.6: bokmål
    "noe", "en del", "mye", "en bit", "et stykke", "en skive", "en skvett", "en klatt",
)

# K1: måleord gjer mengda vag («ein bit ost» er ikkje 1 kg ost)
_MAALEORD = (
    "bit", "bitar", "bitane", "skive", "skiver", "skiva", "klype", "klyper", "dæsj", "dash", "neve", "nevar",
    "porsjon", "porsjonar", "porsjoner", "slurk", "slurkar", "slurker", "skvett", "klatt", "stykke", "stykkje",
    "glas", "glass", "kopp", "koppar", "kopper", "skei", "skeie", "skje", "spiseskei", "teskei",
)


def _maaleord_vag(vare: str) -> str | None:
    """Gir varenamnet utan måleordet når teksten byrjar med eit måleord, t.d. «bit ost» -> «ost»."""
    ord_ = vare.split(maxsplit=1)
    if len(ord_) == 2 and ord_[0] in _MAALEORD:
        return ord_[1].removeprefix("med ").removeprefix("av ")
    return None


_MED_TAL = re.compile(rf"^{_VERB}\s+(?P<tal>{_TAL}|-\s*{_TAL})\s*(?:(?P<eining>{_EINING})\.?\s+)?\s*(?P<vare>.+)$")
_MED_TALORD = re.compile(rf"^{_VERB}\s+(?P<tal>{'|'.join(_TALORD)})\s+(?:(?P<eining>{_EINING})\.?\s+)?(?P<vare>.+)$")
_VAG = re.compile(rf"^{_VERB}\s+(?P<vag>{'|'.join(_VAGE)})\s+(?P<vare>.+)$")
_UTAN_MENGD = re.compile(rf"^{_VERB}\s+(?P<vare>[^\d-].*)$")
_NULL = (
    re.compile(rf"^{_VERB}\s+opp\s+(?P<vare>.+)$"),
    re.compile(r"^(?P<vare>.+?)\s+er\s+(?:tom|tomt|tome|ferdig|oppbrukt|oppbrukte|slutt|brukt\s+opp)$"),
    re.compile(r"^(?:eg\s+er\s+)?ferdig\s+med\s+(?P<vare>.+)$"),
    re.compile(r"^(?:eg\s+er\s+)?tom\s+for\s+(?P<vare>.+)$"),
    re.compile(r"^(?P<vare>.+?)\s+(?:er\s+)?(?:brukt\s+opp|gjekk\s+tom|tok\s+slutt)$"),
    # 6.6: bokmål («jeg er ferdig med melka», «jeg er tom for egg», «melka gikk tom»)
    re.compile(r"^jeg\s+er\s+ferdig\s+med\s+(?P<vare>.+)$"),
    re.compile(r"^jeg\s+er\s+tom\s+for\s+(?P<vare>.+)$"),
    re.compile(r"^(?P<vare>.+?)\s+gikk\s+tom$"),
)

# Omrekning til basiseininga i milli: (basiseining, deling). 200 g = 200000 / 1000 = 200 milli-kg.
_EINING_TIL_BASIS = {
    "g": ("kg", 1000), "gram": ("kg", 1000), "kg": ("kg", 1), "kilo": ("kg", 1),
    "ml": ("l", 1000), "cl": ("l", 100), "dl": ("l", 10), "l": ("l", 1), "liter": ("l", 1),
    "stk": ("stk", 1), "stykk": ("stk", 1),
    "pk": ("pakke", 1), "pakke": ("pakke", 1), "pakkar": ("pakke", 1), "pakker": ("pakke", 1),
}

# Ord som er like i nynorsk og bokmål etter normalisering.
_SYNONYM = {"mjølk": "melk"}
_ENDINGAR = ("ane", "ene", "ar", "er", "a", "en", "et", "i", "e")
_FYLLORD = {"av", "med", "den", "det", "dei", "de", "min", "mi", "mitt", "mine", "på", "all", "alt", "heile", "hele"}


def normaliser(tekst: str) -> str:
    """Små bokstavar, NFC, éin mellomrom og utan teikn på slutten."""
    tekst = unicodedata.normalize("NFC", tekst or "").lower().strip()
    tekst = re.sub(r"[«»\"'!?;:]", " ", tekst)
    tekst = re.sub(r"[.,]+$", "", tekst.strip())
    return re.sub(r"\s+", " ", tekst).strip()


def _stamme(ord_: str) -> str:
    """Grov stamme: bokmål/nynorsk-synonym og bøyingsendingar fjerna («mjølka» -> «melk»)."""
    for nyn, bm in _SYNONYM.items():
        ord_ = ord_.replace(nyn, bm)
    for _ in range(2):  # «pastaen» -> «pasta» -> «past», same som «pasta»
        for ending in _ENDINGAR:
            if ord_.endswith(ending) and len(ord_) - len(ending) >= 3:
                ord_ = ord_[: -len(ending)]
                break
    for nyn, bm in _SYNONYM.items():  # «melka» -> «melk» etter at endinga er borte
        ord_ = ord_.replace(nyn, bm)
    return ord_


def _ord(tekst: str) -> list[str]:
    return [o for o in re.findall(r"[a-zæøåéüö]+", normaliser(tekst)) if o not in _FYLLORD]


def _rens_varenamn(vare: str) -> str:
    return " ".join(_ord(vare))


def tolk_med_reglar(tekst: str, varer: list[str]) -> ForbrukForslag | None:
    """Tolk ei forbruksmelding med faste reglar. None betyr at meldinga ikkje kunne tolkast.

    `mengd_milli` er i eininga som står i meldinga (`eining`), eller i vara si eining når
    `eining` er None. Vag mengd gir `mengd_milli=None` og låg sikkerheit (FR-17).
    """
    t = normaliser(tekst)
    if not t or len(t) > MAKS_TEKST:
        return None

    for mønster in _NULL:
        treff = mønster.match(t)
        if treff and (namn := _rens_varenamn(treff["vare"])):
            return ForbrukForslag(varenamn=namn, sett_til_null=True)

    if treff := _MED_TAL.match(t):
        if not treff["eining"] and (rest := _maaleord_vag(treff["vare"])):  # K1: «2 skiver brød» er vag
            namn = _rens_varenamn(rest)
            return ForbrukForslag(varenamn=namn, mengd_milli=None, sikkerheit=VAG_SIKKERHEIT) if namn else None
        tal = treff["tal"]
        if tal.lstrip().startswith("-"):
            return None  # B3: negative tal endrar ingenting
        try:
            milli = les_mengd(tal)
        except DomeneFeil:
            return None
        namn = _rens_varenamn(treff["vare"])
        if not namn:
            return None
        return ForbrukForslag(varenamn=namn, mengd_milli=milli, eining=_eining(treff["eining"]))

    if treff := _VAG.match(t):  # K1: før talord, så «ein bit ost» er vag
        namn = _rens_varenamn(_maaleord_vag(treff["vare"]) or treff["vare"])
        if namn:
            return ForbrukForslag(varenamn=namn, mengd_milli=None, sikkerheit=VAG_SIKKERHEIT)

    if treff := _MED_TALORD.match(t):
        if not treff["eining"] and (rest := _maaleord_vag(treff["vare"])):  # K1
            namn = _rens_varenamn(rest)
            return ForbrukForslag(varenamn=namn, mengd_milli=None, sikkerheit=VAG_SIKKERHEIT) if namn else None
        namn = _rens_varenamn(treff["vare"])
        if namn:
            return ForbrukForslag(
                varenamn=namn, mengd_milli=_TALORD[treff["tal"]] * MILLI, eining=_eining(treff["eining"])
            )

    if (treff := _UTAN_MENGD.match(t)) and not re.search(r"\d", t):
        namn = _rens_varenamn(treff["vare"])
        if namn:
            return ForbrukForslag(varenamn=namn, mengd_milli=None, sikkerheit=VAG_SIKKERHEIT)
    return None


def _eining(eining: str | None) -> str | None:
    return eining or None


def til_basiseining(mengd_milli: int, eining: str | None, vare_eining: str) -> int | None:
    """Rekn om til basiseininga til vara (B6). None når eininga ikkje passar (t.d. l for egg)."""
    if eining is None:
        return mengd_milli
    basis, deling = _EINING_TIL_BASIS.get(eining, (None, 1))
    if basis != vare_eining:
        return None
    return round(mengd_milli / deling)


def vag_mengd(vare_eining: str) -> int:
    """Forslag til mengd for «litt» (FR-17): 0,1 kg/l, elles 1."""
    return MILLI // 10 if vare_eining in ("kg", "l") else MILLI


def finn_kandidatar(varenamn: str, varer: list[tuple[int, list[str]]]) -> list[int]:
    """Kople namnet i meldinga mot brukaren sine varer. Returnerer ID-ane som passar.

    `varer` er (vare_id, [namn, alias …]). Heile varenamnet (første element) vinn over
    delord og alias, slik at «lettmjølk» berre gir lettmjølk, medan «mjølka» gir alle
    mjølkevarer (FR-15, FR-17).
    """
    søk = [_stamme(o) for o in _ord(varenamn)]
    if not søk:
        return []
    søk_heil = " ".join(søk)
    eksakte: list[int] = []
    delvise: list[int] = []
    for vare_id, namna in varer:
        stammar_per_namn = [[_stamme(o) for o in _ord(n)] for n in namna if n]
        if stammar_per_namn and " ".join(stammar_per_namn[0]) == søk_heil:
            eksakte.append(vare_id)
            continue
        alle_ord = {o for s in stammar_per_namn for o in s}
        siste = søk[-1]
        if all(any(o == s or (len(s) >= 3 and o.endswith(s)) for o in alle_ord) for s in søk) or (
            len(søk) > 1 and len(siste) >= 3 and any(o == siste or o.endswith(siste) for o in alle_ord)
        ):
            delvise.append(vare_id)
    return eksakte or delvise
