"""Klokke som testane kan styre (M10). All kode hentar tid herifrå."""
from datetime import datetime, timezone

_overstyrt: datetime | None = None


def no() -> datetime:
    """Gjeldande tid i UTC."""
    return _overstyrt or datetime.now(timezone.utc)


def set_tid(tid: datetime | None) -> None:
    """Berre for testar: lås klokka til `tid`, eller nullstill med None."""
    global _overstyrt
    _overstyrt = tid
