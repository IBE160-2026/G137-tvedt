"""Regelbasert tolking av forbruksmeldingar (story 3.1–3.3). Rein, utan IO."""
from __future__ import annotations

from minmat.porter import ForbrukForslag


def tolk_med_reglar(tekst: str, varer: list[str]) -> ForbrukForslag | None:
    return None
