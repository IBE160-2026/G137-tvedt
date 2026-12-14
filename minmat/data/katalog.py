"""Innlasting av varekatalogen frå data/varekatalog.csv med upsert på id (AD-8)."""
from __future__ import annotations

import csv
import logging
from pathlib import Path

from sqlalchemy.orm import Session

from minmat.data.modellar import Katalogvare
from minmat.domene.mengd import les_mengd

logger = logging.getLogger(__name__)


def les_katalogfil(sti: Path) -> list[dict]:
    if not sti.exists():
        logger.warning("Fann ikkje varekatalogen %s. Katalogen er tom.", sti)
        return []
    with sti.open(encoding="utf-8", newline="") as f:  # M1
        return list(csv.DictReader(f))


def last_katalog(okt: Session, sti: Path) -> int:
    rader = les_katalogfil(sti)
    for rad in rader:
        vare = okt.get(Katalogvare, rad["id"]) or Katalogvare(id=rad["id"])
        vare.namn = rad["namn"]
        vare.kategori = rad["kategori"]
        vare.eining = rad["eining"]
        vare.pakning_milli = les_mengd(rad["pakning"])
        vare.alias = rad.get("alias", "") or ""
        okt.add(vare)
    okt.commit()
    return len(rader)
