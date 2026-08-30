from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database import Base


class Charger(Base):
    __tablename__ = "chargers"

    charger_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    location = Column(String)

    vendor = Column(String)
    model = Column(String)

    status = Column(String, default="Available")
    last_seen = Column(DateTime)


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)

    charger_id = Column(
        Integer,
        ForeignKey("chargers.charger_id")
    )

    connector_id = Column(Integer)

    id_tag = Column(String)

    status = Column(String, default="Active")

    start_time = Column(DateTime)
    stop_time = Column(DateTime)

    meter_start = Column(Integer)
    meter_stop = Column(Integer)


class MeterValue(Base):
    __tablename__ = "meter_values"

    id = Column(Integer, primary_key=True, index=True)

    transaction_id = Column(
        Integer,
        ForeignKey("transactions.transaction_id")
    )

    timestamp = Column(DateTime)

    energy_wh = Column(Integer)
