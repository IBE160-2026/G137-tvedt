"""Mock-lesing av kvitteringar (story 5.3): kjenner att eksempelkvitteringar på sha256 (AD-12).

Bildet blir samanlikna med `testdata_dir/kvitteringar/*/bilde.*`. Ved treff blir
linjene lesne frå `ki-svar.json` i same mappe: `{"linjer":[{"tekst","antal","sikkerheit"}]}`.
"""
from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

from minmat import tekstar
from minmat.domene.feil import DomeneFeil
from minmat.porter import RaaLinje

logger = logging.getLogger(__name__)


class UkjendKvittering(DomeneFeil):
    """Bildet er ikkje ei av eksempelkvitteringane. `eksempel` er namna UI-et kan liste."""

    def __init__(self, eksempel: list[str]):
        super().__init__(tekstar.KV_BERRE_EKSEMPEL)
        self.eksempel = eksempel


def eksempelbilete(testdata_dir: Path) -> list[Path]:
    """Alle eksempelbilete, sorterte på mappenamn."""
    mappe = Path(testdata_dir) / "kvitteringar"
    if not mappe.is_dir():
        return []
    return sorted(
        (p for p in mappe.glob("*/bilde.*") if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")),
        key=lambda p: p.parent.name,
    )


def _sha256(sti: Path) -> str:
    h = hashlib.sha256()
    with sti.open("rb") as f:
        for bit in iter(lambda: f.read(65536), b""):
            h.update(bit)
    return h.hexdigest()


def _les_svar(sti: Path) -> list[RaaLinje]:
    data = json.loads(sti.read_text(encoding="utf-8"))
    linjer = []
    for rad in data.get("linjer", []):
        linjer.append(
            RaaLinje(
                tekst=str(rad.get("tekst", ""))[:200],
                antal=int(rad.get("antal", 1)),
                sikkerheit=float(rad.get("sikkerheit", 1.0)),
            )
        )
    return linjer


def les(testdata_dir: Path, bilde: bytes) -> list[RaaLinje]:
    sha = hashlib.sha256(bilde).hexdigest()
    bilete = eksempelbilete(testdata_dir)
    for sti in bilete:
        if _sha256(sti) == sha:
            svar = sti.parent / "ki-svar.json"
            if not svar.is_file():
                logger.warning("Eksempelkvitteringa %s manglar ki-svar.json.", sti.parent.name)
                return []
            return _les_svar(svar)
    raise UkjendKvittering([f"{p.parent.name}/{p.name}" for p in bilete])
