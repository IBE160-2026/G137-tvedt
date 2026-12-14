"""Portar mot eksterne tenester (AD-6). Adapterar i minmat/adapterar implementerer dei."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class RaaLinje:
    """Éi kvitteringslinje slik KI-tolkaren las henne."""

    tekst: str
    antal: int = 1
    sikkerheit: float = 1.0


@dataclass(frozen=True)
class ForbrukForslag:
    """Tolka forbruksmelding. `varenamn` blir kopla mot brukaren sine varer."""

    varenamn: str
    mengd_milli: int | None = None  # None = vag mengd, må stadfestast
    eining: str | None = None
    sett_til_null: bool = False  # «opp», «tom», «ferdig»
    sikkerheit: float = 1.0


class KiTolkar(Protocol):
    def les_kvittering(self, bilde: bytes) -> list[RaaLinje]: ...

    def tolk_forbruk(self, tekst: str, varer: list[str]) -> ForbrukForslag | None: ...


class EpostSendar(Protocol):
    def send(self, til: str, emne: str, tekst: str) -> None:
        """Send e-post. Kastar unntak ved feil (AD-6)."""
        ...
