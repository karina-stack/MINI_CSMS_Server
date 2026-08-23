from pydantic import BaseModel
from datetime import datetime


class ChargerCreate(BaseModel):
    charger_id: int
    name: str
    location: str


class ChargerResponse(BaseModel):
    charger_id: int
    name: str
    location: str
    status: str

    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    transaction_id: int
    charger_id: int
    start_time: datetime | None
    stop_time: datetime | None
    status: str

    class Config:
        from_attributes = True