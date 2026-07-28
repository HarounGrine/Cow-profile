from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from database.database import Base


# ======================================================
# FARM
# ======================================================

class Farm(Base):
    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    owner: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    farm_code: Mapped[str] = mapped_column(
        String(10),
        unique=True,
        nullable=False
    )

    herds: Mapped[list["Herd"]] = relationship(
        back_populates="farm",
        cascade="all, delete-orphan"
    )


# ======================================================
# HERD
# ======================================================

class Herd(Base):
    __tablename__ = "herds"

    id: Mapped[int] = mapped_column(primary_key=True)

    farm_id: Mapped[int] = mapped_column(
        ForeignKey("farms.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    purpose: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    farm: Mapped["Farm"] = relationship(
        back_populates="herds"
    )

    cows: Mapped[list["Cow"]] = relationship(
        back_populates="herd",
        cascade="all, delete-orphan"
    )


# ======================================================
# COW
# ======================================================

class Cow(Base):
    __tablename__ = "cows"

    id: Mapped[int] = mapped_column(primary_key=True)

    herd_id: Mapped[int] = mapped_column(
        ForeignKey("herds.id"),
        nullable=False
    )

    iso_tag: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    breed: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    sex: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    birth_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    color: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    horn_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    purchase_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    herd: Mapped["Herd"] = relationship(
        back_populates="cows"
    )

    events: Mapped[list["Event"]] = relationship(
        back_populates="cow",
        cascade="all, delete-orphan"
    )


# ======================================================
# EVENT
# ======================================================

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)

    cow_id: Mapped[int] = mapped_column(
        ForeignKey("cows.id"),
        nullable=False
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    event_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    recorded_by: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    cow: Mapped["Cow"] = relationship(
        back_populates="events"
    )