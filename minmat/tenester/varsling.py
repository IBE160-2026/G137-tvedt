"""Varsling når ei vare blir lita (FR-19 til FR-21, AD-3).

Grunnmur: `vurder` blir kalla av lager.juster/set_grense. Logikken kjem i story 4.1.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from minmat.data.modellar import Vare
from minmat.porter import EpostSendar


def vurder(okt: Session, vare: Vare, sendar: EpostSendar | None) -> None:
    """Story 4.1 implementerer AD-3 her."""
    return None
