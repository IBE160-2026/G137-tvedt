"""Database: SQLAlchemy-motor med WAL og busy_timeout (S9), og framandnøklar på."""
from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def lag_motor(database_url: str) -> Engine:
    motor = create_engine(
        database_url,
        connect_args={"check_same_thread": False, "timeout": 10} if database_url.startswith("sqlite") else {},
    )
    if database_url.startswith("sqlite"):

        @event.listens_for(motor, "connect")
        def _sqlite_pragma(dbapi_conn, _record):  # pragma: no cover - triviell
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA busy_timeout=10000")
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

    return motor


def lag_oktfabrikk(motor: Engine) -> sessionmaker:
    return sessionmaker(bind=motor, autoflush=False, expire_on_commit=False)


def opprett_tabellar(motor: Engine) -> None:
    from minmat.data import modellar  # noqa: F401  (registrerer modellane)

    Base.metadata.create_all(motor)
