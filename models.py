from sqlalchemy import Column, Integer, String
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