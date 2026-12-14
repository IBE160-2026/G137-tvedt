"""Datamodellar (spine, ERD). Mengder er heiltal i tusendelar (AD-4).

Avvik frå «tabellar når dei trengst»: alle modellane er definerte i grunnmuren
fordi Epic 2–5 blir bygde parallelt i eigne worktrees og må dele éin kontrakt.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from minmat import klokke
from minmat.data.db import Base


def _no() -> datetime:
    return klokke.no()


class Brukar(Base):
    __tablename__ = "brukar"
    id: Mapped[int] = mapped_column(primary_key=True)
    epost: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    passord_hash: Mapped[str] = mapped_column(String(100))
    oppretta: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_no)


class Katalogvare(Base):
    __tablename__ = "katalogvare"
    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    namn: Mapped[str] = mapped_column(String(120))
    kategori: Mapped[str] = mapped_column(String(60))
    eining: Mapped[str] = mapped_column(String(10))
    pakning_milli: Mapped[int] = mapped_column(Integer)
    alias: Mapped[str] = mapped_column(Text, default="")  # skilde med |


class Vare(Base):
    __tablename__ = "vare"
    id: Mapped[int] = mapped_column(primary_key=True)
    brukar_id: Mapped[int] = mapped_column(ForeignKey("brukar.id", ondelete="CASCADE"), index=True)
    katalogvare_id: Mapped[str | None] = mapped_column(ForeignKey("katalogvare.id"), nullable=True)
    namn: Mapped[str] = mapped_column(String(120))
    kategori: Mapped[str] = mapped_column(String(60), default="Anna")
    eining: Mapped[str] = mapped_column(String(10))
    beholdning_milli: Mapped[int] = mapped_column(Integer, default=0)
    grense_milli: Mapped[int] = mapped_column(Integer, default=0)
    varsel_sendt: Mapped[bool] = mapped_column(Boolean, default=False)  # AD-3

    hendingar: Mapped[list["Forbrukshending"]] = relationship(
        back_populates="vare", cascade="all, delete-orphan", passive_deletes=True
    )


class Forbrukshending(Base):
    __tablename__ = "forbrukshending"
    id: Mapped[int] = mapped_column(primary_key=True)
    brukar_id: Mapped[int] = mapped_column(ForeignKey("brukar.id", ondelete="CASCADE"), index=True)
    vare_id: Mapped[int] = mapped_column(ForeignKey("vare.id", ondelete="CASCADE"), index=True)
    tekst: Mapped[str] = mapped_column(String(500))
    trekt_milli: Mapped[int] = mapped_column(Integer)  # faktisk trekt frå (AD-2)
    tidspunkt: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_no)

    vare: Mapped[Vare] = relationship(back_populates="hendingar")


class Epost(Base):
    __tablename__ = "epost"
    id: Mapped[int] = mapped_column(primary_key=True)
    brukar_id: Mapped[int] = mapped_column(ForeignKey("brukar.id", ondelete="CASCADE"), index=True)
    til: Mapped[str] = mapped_column(String(254))
    emne: Mapped[str] = mapped_column(String(200))
    tekst: Mapped[str] = mapped_column(Text)
    tidspunkt: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_no)


class Kvittering(Base):
    __tablename__ = "kvittering"
    id: Mapped[int] = mapped_column(primary_key=True)
    brukar_id: Mapped[int] = mapped_column(ForeignKey("brukar.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="til_godkjenning")
    bilde_sti: Mapped[str | None] = mapped_column(String(300), nullable=True)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    oppretta: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_no)
    godkjend_tid: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    linjer: Mapped[list["Kvitteringslinje"]] = relationship(
        back_populates="kvittering", cascade="all, delete-orphan", order_by="Kvitteringslinje.linjenr"
    )


class Kvitteringslinje(Base):
    __tablename__ = "kvitteringslinje"
    id: Mapped[int] = mapped_column(primary_key=True)
    kvittering_id: Mapped[int] = mapped_column(ForeignKey("kvittering.id", ondelete="CASCADE"), index=True)
    linjenr: Mapped[int] = mapped_column(Integer)
    tekst: Mapped[str] = mapped_column(String(200))
    antal: Mapped[int] = mapped_column(Integer, default=1)
    katalogvare_id: Mapped[str | None] = mapped_column(ForeignKey("katalogvare.id"), nullable=True)
    mengd_milli: Mapped[int | None] = mapped_column(Integer, nullable=True)
    eining: Mapped[str | None] = mapped_column(String(10), nullable=True)
    sikkerheit: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="foreslatt")
    vare_id: Mapped[int | None] = mapped_column(ForeignKey("vare.id", ondelete="SET NULL"), nullable=True)  # B11

    kvittering: Mapped[Kvittering] = relationship(back_populates="linjer")


class LaertAlias(Base):
    __tablename__ = "laert_alias"
    __table_args__ = (UniqueConstraint("brukar_id", "tekst"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    brukar_id: Mapped[int] = mapped_column(ForeignKey("brukar.id", ondelete="CASCADE"), index=True)
    tekst: Mapped[str] = mapped_column(String(200))  # normalisert
    katalogvare_id: Mapped[str] = mapped_column(ForeignKey("katalogvare.id"))
