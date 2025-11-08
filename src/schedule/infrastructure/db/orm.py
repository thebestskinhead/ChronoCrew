from sqlalchemy import (
    Column, Integer, String, SmallInteger, ForeignKey, BigInteger
)
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

class PersonOrm(Base):
    __tablename__ = "Person"
    id   = Column(BigInteger, primary_key=True)
    name = Column(String(30), unique=True, nullable=False)

class AvailabilityOrm(Base):
    __tablename__ = "Availability"
    person_id  = Column(BigInteger, ForeignKey("Person.id", ondelete="CASCADE"), primary_key=True)
    weekday    = Column(SmallInteger, primary_key=True)
    period     = Column(SmallInteger, primary_key=True)
    free_weeks = Column(Integer, nullable=False, default=0)
    person     = relationship("PersonOrm")

class ShiftCounterOrm(Base):
    __tablename__ = "ShiftCounter"
    person_id = Column(BigInteger, ForeignKey("Person.id", ondelete="CASCADE"), primary_key=True)
    count     = Column(Integer, nullable=False, default=0)

class ShiftRecordOrm(Base):
    __tablename__ = "ShiftRecord"
    id        = Column(BigInteger, primary_key=True, autoincrement=True)
    week      = Column(SmallInteger, nullable=False)
    weekday   = Column(SmallInteger, nullable=False)
    period    = Column(SmallInteger, nullable=False)
    person_id = Column(BigInteger, ForeignKey("Person.id", ondelete="CASCADE"), nullable=False)