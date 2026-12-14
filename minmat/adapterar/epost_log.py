"""E-post i testmodus: logg på INFO og lagre for testinnboksen (FR-23)."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from minmat.data.modellar import Brukar, Epost

logger = logging.getLogger(__name__)


class LoggEpostSendar:
    def __init__(self, okt: Session):
        self.okt = okt

    def send(self, til: str, emne: str, tekst: str) -> None:
        brukar = self.okt.scalar(select(Brukar).where(Brukar.epost == til))
        if brukar is None:
            raise ValueError("Ukjend mottakar.")
        logger.info("[e-post:log] Til %s – %s", til, emne)
        self.okt.add(Epost(brukar_id=brukar.id, til=til, emne=emne, tekst=tekst))
        self.okt.flush()
