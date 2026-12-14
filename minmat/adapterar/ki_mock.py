"""Mock-KI for testmodus (FR-22).

Delegerer til to modular, slik at forbruk (Epic 3) og kvittering (Epic 5)
kan byggjast kvar for seg:
- kvittering: minmat.adapterar.mock_kvittering.les(testdata_dir, bilde)
- forbruk:    minmat.domene.forbruk_tolking.tolk_med_reglar(tekst, varer)
"""
from __future__ import annotations

from pathlib import Path

from minmat.porter import ForbrukForslag, RaaLinje


class MockKiTolkar:
    def __init__(self, testdata_dir: Path):
        self.testdata_dir = testdata_dir

    def les_kvittering(self, bilde: bytes) -> list[RaaLinje]:
        from minmat.adapterar import mock_kvittering

        return mock_kvittering.les(self.testdata_dir, bilde)

    def tolk_forbruk(self, tekst: str, varer: list[str]) -> ForbrukForslag | None:
        from minmat.domene import forbruk_tolking

        return forbruk_tolking.tolk_med_reglar(tekst, varer)
