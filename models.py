from sqlalchemy import Column, Integer, String, DateTime
from database import Base


class Charger(Base):
    __tablename__ = "chargers"

    charger_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    location = Column(String)
    status = Column(String, default="Available")


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)
    charger_id = Column(Integer)
    status = Column(String, default="Active")
    start_time = Column(DateTime)
    stop_time = Column(DateTime)


class MeterValue(Base):
    __tablename__ = "meter_values"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer)
    timestamp = Column(DateTime)
    energy_wh = Column(Integer)