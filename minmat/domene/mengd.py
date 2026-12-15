"""Mengder som heiltal i tusendelar av basiseininga (AD-4).

All omrekning mellom tekst og milli-verdiar skjer her.
"""
from __future__ import annotations

import re

from minmat.domene.feil import DomeneFeil

MILLI = 1000
MAKS_MENGD_MILLI = 100_000 * MILLI  # B2
_TAL = re.compile(r"^\s*(\d{1,9})(?:[.,](\d{1,3}))?\s*$")  # SEC-6: maks 9 siffer


def les_mengd(tekst: str | None, *, tillat_null: bool = True) -> int:
    """Les ei mengd som «0,5», «0.5», «2» eller «1,25» og returner milli-verdi.

    Godtek komma og punktum (B1), maks 3 desimalar, aldri negativ, maks 100 000 (B2).
    """
    if tekst is None or not str(tekst).strip():
        raise DomeneFeil("Skriv inn ei mengd.")
    treff = _TAL.match(str(tekst))
    if not treff:
        if re.match(r"^\s*-", str(tekst)):
            raise DomeneFeil("Mengda kan ikkje vere negativ.")
        raise DomeneFeil("Skriv mengda som eit tal, t.d. 0,5 eller 2 (maks 3 desimalar).")
    heil, desimal = treff.group(1), treff.group(2) or ""
    verdi = int(heil) * MILLI + int(desimal.ljust(3, "0") or 0)
    if verdi > MAKS_MENGD_MILLI:
        raise DomeneFeil("Mengda er for stor. Maks er 100 000.")
    if verdi == 0 and not tillat_null:
        raise DomeneFeil("Mengda må vere større enn 0.")
    return verdi


def formater_tal(milli: int) -> str:
    """1500 -> «1,5», 2000 -> «2», 250 -> «0,25»."""
    heil, rest = divmod(abs(milli), MILLI)
    teikn = "-" if milli < 0 else ""
    if rest == 0:
        return f"{teikn}{heil}"
    return f"{teikn}{heil},{str(rest).rjust(3, '0').rstrip('0')}"


def formater_mengd(milli: int, eining: str) -> str:
    """1500, «l» -> «1,5 l»."""
    return f"{formater_tal(milli)} {eining}"
